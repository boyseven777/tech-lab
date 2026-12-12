#!/bin/sh
set -e
for v in RED:100 BLUE:200; do ip link add "${v%%:*}" type vrf table "${v##*:}"; ip link set "${v%%:*}" up; done
ip link set eth1 mtu 9216 up
ip link add link eth1 name eth1.100 type vlan id 100; ip link set eth1.100 master RED up; ip addr add 10.100.1.1/31 dev eth1.100
ip link add link eth1 name eth1.200 type vlan id 200; ip link set eth1.200 master BLUE up; ip addr add 10.100.2.1/31 dev eth1.200
ip link add inet-red type dummy;  ip link set inet-red master RED up;  ip addr add 198.51.100.1/24 dev inet-red
ip link add inet-blue type dummy; ip link set inet-blue master BLUE up; ip addr add 203.0.113.1/24 dev inet-blue
