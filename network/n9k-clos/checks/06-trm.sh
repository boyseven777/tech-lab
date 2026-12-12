# desc: TRM: tenant multicast routed in VRF RED over MVPN (ngmvpn), distributed anycast RP 10.10.99.1 on every VTEP
# h3 (VLAN 20, leaf3) joins 226.1.1.1 and answers multicast echo; h1 (VLAN 10, vPC pair) sends to the group
cli h3 "sysctl -qw net.ipv4.icmp_echo_ignore_broadcasts=0; ip addr add 226.1.1.1/32 dev eth1 autojoin 2>/dev/null; true" >/dev/null
expect "h1 -> group 226.1.1.1: h3 answers across the fabric" h1 "ping -c4 -W1 -t 8 226.1.1.1" "bytes from 10\.10\.20\.13"
expect "leaf3: (S,G) for 226.1.1.1 forwards out Vlan20 toward h3" leaf3 "show ip mroute 226.1.1.1 vrf RED" "^\s+Vlan20,"
expect "leaf1: (S,G) for 226.1.1.1 built by ngmvpn" leaf1 "show ip mroute 226.1.1.1 vrf RED" "ngmvpn"
