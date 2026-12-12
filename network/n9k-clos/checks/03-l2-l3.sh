# desc: tenant RED: VLAN 10 stretched (h1 on the vPC pair <-> h2 on leaf3), symmetric IRB to VLAN 20 over L3VNI 50001, anycast gateway
ping_ok "h1 -> anycast GW 10.10.10.1" h1 10.10.10.1
ping_ok "h2 -> anycast GW 10.10.10.1 (other leaf, same IP)" h2 10.10.10.1
ping_ok "h1 (vPC) -> h2 (leaf3), VLAN 10 bridged over VNI 10010" h1 10.10.10.13
ping_ok "h1 -> h2 with 8900-byte DF payload" h1 10.10.10.13 "-M do -s 8900"
ping_ok "h1 (VLAN 10) -> h3 (VLAN 20, leaf3) routed in VRF RED" h1 10.10.20.13
expect "leaf3 learned h1's host route from the vPC anycast VTEP" leaf3 "show ip route 10.10.10.11 vrf RED" "via 10\.254\.1\.12%default"
