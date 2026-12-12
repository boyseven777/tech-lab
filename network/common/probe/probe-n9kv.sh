#!/usr/bin/env bash
# Config-acceptance probe for Cisco N9Kv (applied for real on a throwaway probe node via SSH).
# usage: probe-n9kv.sh <container> ; prints ACCEPTED / REJECTED / UNSUPPORTED per block
H=${1:-clab-probe-n9k2}
nx() { sshpass -p admin ssh -q -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=15 admin@"$H" "$@" 2>&1; }
probe() {
  local name=$1 body=$2 out r
  out=$(nx "configure terminal ; ${body//$'\n'/ ; } ; end")
  if grep -qiE 'not supported|unsupported|not available on this platform|hardware does not' <<<"$out"; then r=UNSUPPORTED
  elif grep -qiE '% Invalid|ERROR|% Incomplete|Syntax error|failed' <<<"$out"; then r=REJECTED
  else r=ACCEPTED; fi
  printf '%-30s %-12s %s\n' "$name" "$r" "$(grep -iE '% |ERROR|not supported|failed' <<<"$out" | head -1 | cut -c1-110)"
}
nx "show version" | grep -E 'NXOS: version|cisco Nexus' | head -2
probe "features-core" 'feature bgp
feature ospf
feature isis
feature pim
feature bfd
feature lacp
feature vpc
feature interface-vlan
feature vn-segment-vlan-based
feature nv overlay
nv overlay evpn
feature fabric forwarding'
probe "feature-ngmvpn-trm" 'feature ngmvpn'
probe "feature-grpc-gnmi" 'feature grpc
feature netconf
feature nxapi'
probe "feature-ngoam" 'feature ngoam'
probe "feature-macsec" 'feature macsec'
probe "feature-telemetry" 'feature telemetry'
probe "feature-poap" 'boot poap enable'
probe "pim-sm-anycast-rp" 'ip pim rp-address 10.255.255.1 group-list 239.1.0.0/16
ip pim anycast-rp 10.255.255.1 10.255.0.1'
probe "pim-bidir" 'ip pim rp-address 10.255.255.2 group-list 239.2.0.0/16 bidir'
probe "vxlan-mcast-underlay" 'vlan 10
vn-segment 10010
interface loopback1
ip address 10.255.2.21/32
interface nve1
no shutdown
host-reachability protocol bgp
source-interface loopback1
member vni 10010
mcast-group 239.1.1.10'
probe "vxlan-ingress-repl" 'vlan 20
vn-segment 10020
interface nve1
member vni 10020
ingress-replication protocol bgp'
probe "trm-l3vni-mcast" 'vrf context RED
vni 50001
address-family ipv4 unicast
route-target both auto
route-target both auto mvpn
interface nve1
member vni 50001 associate-vrf
mcast-group 225.3.3.3'
probe "evpn-esi-multihoming" 'evpn esi multihoming
interface port-channel11
ethernet-segment 11
system-mac 0000.0000.1111'
probe "evpn-multisite-bgw" 'evpn multisite border-gateway 100
interface loopback100
ip address 10.255.100.1/32
interface nve1
multisite border-gateway interface loopback100
member vni 10010
multisite ingress-replication'
probe "multisite-tracking" 'interface Ethernet1/1
evpn multisite fabric-tracking
interface Ethernet1/2
evpn multisite dci-tracking'
probe "bgp-unnumbered-rfc5549" 'router bgp 65021
neighbor Ethernet1/1 remote-as 65022
address-family ipv4 unicast'
probe "bgp-pic-addpath-backup" 'router bgp 65021
address-family ipv4 unicast
additional-paths install backup'
probe "qos-dscp-classify" 'class-map type qos match-any ROCE
match dscp 26
class-map type qos match-any CNP
match dscp 48
policy-map type qos QOS-IN
class ROCE
set qos-group 3
class CNP
set qos-group 7
interface Ethernet1/1
service-policy type qos input QOS-IN'
probe "network-qos-pfc-mtu" 'policy-map type network-qos NQ-ROCE
class type network-qos c-8q-nq3
pause pfc-cos 3
mtu 9216
system qos
service-policy type network-qos NQ-ROCE'
probe "pfc-interface" 'interface Ethernet1/1
priority-flow-control mode on'
probe "queuing-ecn-wred" 'policy-map type queuing Q-OUT
class type queuing c-out-8q-q3
bandwidth remaining percent 50
random-detect minimum-threshold 150 kbytes maximum-threshold 3000 kbytes drop-probability 7 weight 0 ecn
class type queuing c-out-8q-q7
priority level 1
system qos
service-policy type queuing output Q-OUT'
probe "pfc-watchdog" 'priority-flow-control watch-dog-interval on'
probe "copp-profile" 'copp profile strict'
probe "macsec-keychain" 'key chain KC1 macsec
key 01
key-octet-string 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff cryptographic-algorithm AES_256_CMAC'
probe "ecmp-hash" 'ip load-sharing address source-destination port source-destination rotate 13'
probe "vrf-route-leak" 'vrf context BLUE
address-family ipv4 unicast
route-target import 65000:50001'
