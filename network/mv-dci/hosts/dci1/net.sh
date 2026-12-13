#!/bin/sh
set -e
ip link set eth1 mtu 9216 up; ip addr add 10.100.0.1/31 dev eth1
ip link set eth2 mtu 9216 up; ip addr add 10.100.0.3/31 dev eth2
