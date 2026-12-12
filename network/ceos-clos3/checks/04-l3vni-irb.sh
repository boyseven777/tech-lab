# desc: symmetric IRB: inter-subnet routing in VRF RED/BLUE over L3VNI 50001/50002, anycast gateway on every leaf
ping_ok "h1 -> anycast GW 10.10.10.1" h1 10.10.10.1
ping_ok "h3 -> anycast GW 10.10.10.1 (other leaf pair, same IP)" h3 10.10.10.1
ping_ok "h1 (VLAN10) -> h5 (VLAN20, leaf3) routed in VRF RED" h1 10.10.20.15
ping_ok "h4 (VLAN30, leaf4) -> h6 (VLAN30, leaf2) in VRF BLUE" h4 10.20.30.16
expect "leaf1 VRF RED has a type-5 / host route for h5 via VXLAN" leaf1 "show ip route vrf RED 10.10.20.15" "VTEP|Vxlan|vtep"
