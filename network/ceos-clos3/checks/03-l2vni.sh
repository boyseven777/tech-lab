# desc: L2VNI 10010 stretches VLAN 10 between the MLAG pair and the ESI pair (type-2 MAC/IP routes)
ping_ok "h1 (MLAG pair) -> h3 (ESI pair), same subnet" h1 10.10.10.13
expect "leaf1 learned h3 MAC via EVPN (remote VTEP)" leaf1 "show vxlan address-table vlan 10" "10\.255\.2\.[34]"
expect "leaf3 holds type-2 MAC-IP route for h1" leaf3 "show bgp evpn route-type mac-ip 10.10.10.11" "10\.10\.10\.11"
ping_ok "h2 (MLAG pair, VLAN 20) -> h5 (leaf3, VLAN 20), bridged over VNI 10020" h2 10.10.20.15
