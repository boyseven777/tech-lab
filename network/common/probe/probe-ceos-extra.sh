#!/usr/bin/env bash
# Second-round cEOS probes: corrected syntax + data-plane-relevant knobs.
C=${1:-clab-probe-ceos1}
probe() {
  local name=$1 body=$2 out r
  out=$(docker exec -i "$C" Cli -p 15 2>&1 <<<"configure session probe$RANDOM
$body
show session-config diffs
abort")
  if grep -qE 'Error response from daemon|No such container|is not running' <<<"$out"; then r=ERROR
  elif grep -qiE 'not supported|unavailable command|unsupported|does not support' <<<"$out"; then r=UNSUPPORTED
  elif grep -qE '^% ' <<<"$out"; then r=REJECTED
  else r=ACCEPTED; fi
  printf '%-30s %-12s %s\n' "$name" "$r" "$(grep -E '^% ' <<<"$out" | head -1)"
}
probe "pfc-retry" 'interface Ethernet1
   priority-flow-control on
   priority-flow-control priority 3 no-drop'
probe "macsec-retry" 'mac security
   profile P1
      cipher aes256-gcm-xpn
      key 0a 0 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff
interface Ethernet1
   mac security profile P1'
probe "bfd-retry" 'router bfd
   interval 100 min-rx 100 multiplier 3 default'
probe "oism-evpn-multicast" 'router bgp 65001
   vrf RED
      evpn multicast'
probe "igmp-snooping" 'ip igmp snooping'
probe "qos-profile-ecn" 'qos profile ROCE
   tx-queue 3
      random-detect ecn minimum-threshold 150 kbytes maximum-threshold 1500 kbytes'
probe "qos-rewrite-dscp" 'qos rewrite dscp'
probe "edge-acl-routed" 'ip access-list EDGE
   10 deny icmp any host 10.10.10.1
   20 permit ip any any
interface Ethernet4
   no switchport
   ip access-group EDGE in'
probe "mpls-ip" 'mpls ip'
probe "bgp-labeled-unicast" 'router bgp 65001
   address-family ipv4 labeled-unicast'
probe "vxlan-static-flood" 'interface Vxlan1
   vxlan source-interface Loopback1
   vxlan vlan 10 vni 10010
   vxlan vlan 10 flood vtep 10.255.2.3 10.255.2.4'
probe "mlag" 'vlan 4094
   trunk group MLAGPEER
mlag configuration
   domain-id D1
   local-interface Vlan4094
   peer-address 10.254.0.1
   peer-link Port-Channel10'
probe "sflow" 'sflow sample 1000
sflow destination 172.20.250.41
sflow run'
probe "ptp" 'ptp mode boundary'
