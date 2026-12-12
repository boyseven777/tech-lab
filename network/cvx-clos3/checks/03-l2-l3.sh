# desc: L2VNI bridging between pairs, symmetric IRB with VRR anycast gateways, VRF isolation RED/BLUE
ping_ok "h1 (MLAG pair) -> h2 (EVPN-MH pair), VLAN 10 bridged" h1 10.10.10.12
ping_ok "h2 -> VRR anycast gateway 10.10.10.1" h2 10.10.10.1
ping_ok "h2 (leaf3/4) -> h3 (leaf1, VLAN 20) routed in VRF RED" h2 10.10.20.13
ping_ok "h4 -> VRR gateway 10.20.30.1 (VRF BLUE)" h4 10.20.30.1
ping_fail "h1 (RED) must NOT reach h4 (BLUE)" h1 10.20.30.14
