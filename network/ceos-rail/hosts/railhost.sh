#!/bin/sh
# railhost.sh <su> <server> - GPU-server stand-in: 8 NICs, one per rail.
#   eth<k> = 10.<k>.<su>.<server>/24, traffic for rail k (10.<k>.0.0/16) leaves via NIC k only.
su=$1 sv=$2
for k in 1 2 3 4 5 6 7 8; do
  ip link set eth$k mtu 9000 up
  ip addr add 10.$k.$su.$sv/24 dev eth$k
  ip route add 10.$k.0.0/16 via 10.$k.$su.254 dev eth$k
done
