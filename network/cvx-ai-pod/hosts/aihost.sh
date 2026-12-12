#!/bin/sh
# aihost.sh <su> <server> - GPU-server stand-in: 4 rail NICs (eth1-4) + 1 front-end NIC (eth5)
su=$1 sv=$2
for k in 1 2 3 4; do
  ip link set eth$k mtu 9000 up; ip addr add 10.$k.$su.$sv/24 dev eth$k
  ip route add 10.$k.0.0/16 via 10.$k.$su.254 dev eth$k
done
ip link set eth5 mtu 9000 up; ip addr add 172.31.$su.$sv/24 dev eth5
ip route add 172.31.0.0/16 via 172.31.$su.254 dev eth5
