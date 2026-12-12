#!/usr/bin/env bash
# Config-acceptance probe for NVIDIA Cumulus VX (NVUE). Each block is staged with `nv set`
# then discarded (`nv config detach`), except the final RoCE block which is applied for real
# so `nv show qos roce` can be inspected. usage: probe-cvx.sh <container>
H=${1:-clab-probe-cvx2}
cv() { sshpass -p 'Clab123!' ssh -q -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=15 cumulus@"$H" "$@" 2>&1; }
probe() {
  local name=$1 body=$2 out r
  out=$(cv "set -o pipefail; ${body//$'\n'/ && } && nv config diff >/dev/null; rc=\$?; nv config detach >/dev/null 2>&1; exit \$rc")
  if grep -qiE 'not supported|unsupported' <<<"$out"; then r=UNSUPPORTED
  elif grep -qiE 'error|invalid|not found|usage:' <<<"$out"; then r=REJECTED
  else r=ACCEPTED; fi
  printf '%-30s %-12s %s\n' "$name" "$r" "$(grep -iE 'error|invalid|not supported|not found' <<<"$out" | head -1 | cut -c1-110)"
}
cv "nv show system | head -5"
probe "bgp-unnumbered" 'nv set router bgp autonomous-system 65031
nv set router bgp router-id 10.255.0.31
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast enable on'
probe "bfd" 'nv set vrf default router bgp neighbor swp1 bfd enable on'
probe "evpn-l2vni" 'nv set bridge domain br_default vlan 10 vni 10010
nv set nve vxlan source address 10.255.2.31
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on'
probe "evpn-symmetric-l3vni" 'nv set vrf RED evpn vni 50001
nv set vrf RED evpn enable on'
probe "evpn-mh-esi-df" 'nv set interface bond1 bond member swp4
nv set evpn multihoming enable on
nv set interface bond1 evpn multihoming segment local-id 1
nv set interface bond1 evpn multihoming segment mac-address 44:38:39:BE:EF:AA
nv set interface bond1 evpn multihoming segment df-preference 50000'
probe "mlag" 'nv set interface peerlink bond member swp2
nv set mlag mac-address 44:38:39:BE:EF:01
nv set mlag backup 172.20.250.31
nv set mlag peer-ip linklocal'
probe "pim-underlay" 'nv set router pim enable on
nv set interface swp1 router pim
nv set vrf default router pim address-family ipv4 rp 10.255.255.1 group-range 239.1.0.0/16'
probe "vxlan-mcast-flooding" 'nv set nve vxlan flooding enable on
nv set nve vxlan flooding multicast-group 239.1.1.10'
probe "evpn-route-target-leak" 'nv set vrf BLUE evpn vni 50002
nv set vrf BLUE router bgp address-family ipv4-unicast route-import from-vrf list RED'
probe "adaptive-routing" 'nv set router adaptive-routing enable on'
probe "qos-pfc" 'nv set qos pfc default-global switch-priority 3
nv set interface swp1 qos pfc profile default-global'
probe "qos-ecn" 'nv set qos congestion-control default-global traffic-class 3 min-threshold 150000
nv set qos congestion-control default-global traffic-class 3 max-threshold 1500000
nv set qos congestion-control default-global traffic-class 3 probability 100'
probe "pfc-watchdog" 'nv set qos pfc-watchdog polling-interval 100'
probe "ecmp-hash-seed" 'nv set system forwarding hash-seed 50'
probe "acl-edge" 'nv set acl EDGE type ipv4
nv set acl EDGE rule 10 match ip protocol icmp
nv set acl EDGE rule 10 action deny
nv set interface swp4 acl EDGE inbound'
probe "otel-telemetry" 'nv set system telemetry enable on'
probe "gnmi-server" 'nv set system gnmi-server state enabled'
probe "ptp" 'nv set service ptp 1 enable on'
probe "macsec" 'nv set interface swp1 macsec enable on'
echo "--- applying 'nv set qos roce mode lossless' for real"
cv "nv set qos roce mode lossless && nv config apply -y 2>&1 | tail -3; nv show qos roce 2>&1 | head -40"
