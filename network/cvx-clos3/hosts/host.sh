#!/bin/sh
# host.sh <mode> <vlan> <ip/len> <gw>  - fixed end-host setup (learners configure switches, not hosts)
#   mode: lacp (802.3ad bond eth1+eth2, untagged) | active-backup (bond eth1+eth2) | single (eth1)
#   Hosts are untagged access ports; the VLAN number is informational (switch side maps it).
mode=$1 vlan=$2 ip=$3 gw=$4
case $mode in
  lacp|active-backup)
    ip link add bond0 type bond mode "$( [ "$mode" = lacp ] && echo 802.3ad || echo active-backup )" miimon 100
    [ "$mode" = lacp ] && ip link set bond0 type bond lacp_rate fast xmit_hash_policy layer3+4
    for i in eth1 eth2; do ip link set "$i" down; ip link set "$i" master bond0; done
    ip link set bond0 up; dev=bond0 ;;
  single) dev=eth1 ;;
esac
ip link set "$dev" mtu 9000 up
ip addr add "$ip" dev "$dev"
ip route replace default via "$gw" dev "$dev" 2>/dev/null || true
# keep the mgmt route (eth0) for clab access only to the mgmt subnet
echo "vlan=$vlan" > /etc/lab-host.info
