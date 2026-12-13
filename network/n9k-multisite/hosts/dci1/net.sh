#!/bin/sh
set -e
ip link set eth1 mtu 9216 up; ip addr add 10.100.0.1/31 dev eth1
ip link set eth2 mtu 9216 up; ip addr add 10.100.0.3/31 dev eth2
ip link set eth3 mtu 9216 up; ip addr add 10.100.0.5/31 dev eth3
ip link set eth4 mtu 9216 up; ip addr add 10.100.0.7/31 dev eth4
