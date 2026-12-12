#!/bin/sh
# fw1 - stateful firewall inserted between tenant VRFs RED and BLUE on border1.
#   eth1 10.200.1.1/31 <-> border1 Ethernet4 (VRF RED, 10.200.1.0)
#   eth2 10.200.2.1/31 <-> border1 Ethernet5 (VRF BLUE, 10.200.2.0)
# Policy: RED may open icmp + tcp/5201 (iperf3) + tcp/22 to BLUE; BLUE may only reply.
sysctl -qw net.ipv4.ip_forward=1
ip link set eth1 mtu 9000 up; ip addr add 10.200.1.1/31 dev eth1
ip link set eth2 mtu 9000 up; ip addr add 10.200.2.1/31 dev eth2
ip route add 10.10.0.0/16 via 10.200.1.0
ip route add 10.20.0.0/16 via 10.200.2.0
nft -f - <<'NFT'
table inet fw {
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related accept
    ct state invalid counter drop
    iifname "eth1" oifname "eth2" ip protocol icmp counter accept
    iifname "eth1" oifname "eth2" tcp dport { 22, 5201 } counter accept
    counter log prefix "fw1-drop " drop
  }
}
NFT
