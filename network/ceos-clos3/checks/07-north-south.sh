# desc: border VRF-lite handoff: each tenant reaches only its own "internet" prefix; default route learned from WAN
ping_ok "h1 (RED) -> 198.51.100.1 via border/WAN" h1 198.51.100.1
ping_ok "h4 (BLUE) -> 203.0.113.1 via border/WAN" h4 203.0.113.1
ping_fail "h1 (RED) must NOT reach BLUE internet 203.0.113.1" h1 203.0.113.1
expect "leaf1 VRF RED has default route learned via EVPN" leaf1 "show ip route vrf RED 0.0.0.0/0" "0\.0\.0\.0/0"
