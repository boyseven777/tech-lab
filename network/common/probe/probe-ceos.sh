#!/usr/bin/env bash
# Config-acceptance probe for Arista cEOS: each block is applied in a throwaway
# config session (aborted afterwards). Prints ACCEPTED / REJECTED / UNSUPPORTED.
# usage: probe-ceos.sh <container>
C=${1:-clab-probe-ceos1}
probe() {
  local name=$1 body=$2 out
  out=$(docker exec -i "$C" Cli -p 15 2>&1 <<<"configure session probe$RANDOM
$body
show session-config diffs
abort")
  if grep -qE 'Error response from daemon|No such container|is not running' <<<"$out"; then r=ERROR
  elif grep -qiE 'not supported|unavailable command|unsupported' <<<"$out"; then r=UNSUPPORTED
  elif grep -qE '^% ' <<<"$out"; then r=REJECTED
  else r=ACCEPTED; fi
  printf '%-34s %-12s %s\n' "$name" "$r" "$(grep -E '^% ' <<<"$out" | head -1)"
}
probe "bgp-unnumbered-rfc5549" 'ip routing ipv6 interfaces
interface Ethernet1
   ipv6 enable
router bgp 65001
   neighbor UNDER peer group
   neighbor interface Ethernet1 peer-group UNDER remote-as 65000
   address-family ipv4
      neighbor UNDER activate
      neighbor UNDER next-hop address-family ipv6 originate'
probe "bgp-pic-additional-paths" 'router bgp 65001
   address-family ipv4
      bgp additional-paths install'
probe "pim-sm-anycast-rp" 'router multicast
   ipv4
      routing
router pim sparse-mode
   ipv4
      rp address 10.255.255.1
      anycast-rp 10.255.255.1 10.255.0.1
interface Ethernet1
   pim ipv4 sparse-mode'
probe "pim-bidir" 'router multicast
   ipv4
      routing
router pim bidirectional
   ipv4
      rp address 10.255.255.2 239.2.0.0/16'
probe "vxlan-underlay-multicast" 'interface Vxlan1
   vxlan source-interface Loopback1
   vxlan vlan 10 vni 10010
   vxlan vlan 10 multicast group 239.1.1.10'
probe "evpn-oism-rt6-8" 'router bgp 65001
   vlan 10
      rd auto
      route-target both 10:10010
      redistribute igmp
   vrf RED
      evpn multicast
   address-family evpn
      route-type ip-prefix ipv4
router igmp
   ip igmp snooping'
probe "evpn-esi-df-preference" 'interface Port-Channel1
   evpn ethernet-segment
      identifier 0000:0000:0000:0000:0001
      route-target import 00:00:00:00:00:01
      designated-forwarder election algorithm preference 200'
probe "evpn-esi-df-modulo" 'interface Port-Channel1
   evpn ethernet-segment
      identifier 0000:0000:0000:0000:0001
      designated-forwarder election algorithm modulo'
probe "evpn-esi-df-hrw" 'interface Port-Channel1
   evpn ethernet-segment
      identifier 0000:0000:0000:0000:0001
      designated-forwarder election algorithm hrw'
probe "evpn-gateway-rfc9014-domain" 'router bgp 65001
   address-family evpn
      domain identifier 65001:1
      domain identifier 65002:2 remote
      neighbor 10.0.0.1 domain remote
      neighbor default next-hop-self received-evpn-routes route-type ip-prefix inter-domain'
probe "qos-dscp-tc-map-trust" 'qos map dscp 26 to traffic-class 3
qos map dscp 48 to traffic-class 6
interface Ethernet1
   qos trust dscp'
probe "pfc-no-drop-prio3" 'interface Ethernet1
   priority-flow-control on
   priority-flow-control priority 3 no-drop'
probe "pfc-watchdog" 'priority-flow-control pause watchdog default timeout 0.2
priority-flow-control pause watchdog action drop'
probe "ecn-wred-queue3" 'interface Ethernet1
   tx-queue 3
      random-detect ecn minimum-threshold 150 kbytes maximum-threshold 1500 kbytes max-mark-probability 20'
probe "ets-bandwidth-guarantee" 'interface Ethernet1
   tx-queue 3
      bandwidth guaranteed percent 50
   tx-queue 6
      priority strict'
probe "vxlan-outer-dscp-copy" 'interface Vxlan1
   vxlan qos dscp propagation encapsulation'
probe "copp" 'policy-map type copp copp-system-policy
   class copp-system-bgp
      shape kbps 2000'
probe "macsec" 'mac security
   profile P1
      cipher aes256-gcm-xpn
      key 01 7 0011223344556677
interface Ethernet1
   mac security profile P1'
probe "gbp-segment-security" 'router segment-security
   address-family ipv4
      vrf RED
         segment WEB
            definition
               match prefix-ipv4 10.10.10.0/24
            policy
               from APP policy PERMIT-ALL'
probe "ecmp-hash-seed" 'load-balance policies
   load-balance sand profile default
      fields ip
ip load-sharing sand seed 7'
probe "dlb" 'load-balance policies
   load-balance dlb profile P1'
probe "gnmi" 'management api gnmi
   transport grpc default'
probe "isis-underlay" 'router isis UNDERLAY
   net 49.0001.0102.5500.0001.00
   address-family ipv4 unicast
interface Ethernet1
   isis enable UNDERLAY
   isis network point-to-point'
probe "bfd" 'router bfd
   interval 100 min-rx 100 multiplier 3
router bgp 65001
   neighbor UNDER peer group
   neighbor UNDER bfd'
probe "vrf-route-leak" 'vrf instance RED
vrf instance BLUE
router general
   vrf RED
      leak routes source-vrf BLUE subscribe-policy RM-LEAK
route-map RM-LEAK permit 10'
probe "ztp-cmd" 'zerotouch cancel'
