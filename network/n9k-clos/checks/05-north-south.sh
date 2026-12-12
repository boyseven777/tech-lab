# desc: border1 VRF-lite to wan1: eBGP per VRF on dot1q 100/200, default route redistributed into EVPN as type-5, VRFs stay isolated
expect "border1: eBGP to wan1 in VRF RED established with prefixes" border1 "show ip bgp summary vrf RED" '^10\.100\.1\.1\s+4\s+65500(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+\s*$'
expect "border1: eBGP to wan1 in VRF BLUE established with prefixes" border1 "show ip bgp summary vrf BLUE" '^10\.100\.2\.1\s+4\s+65500(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+\s*$'
expect "leaf3: default route in VRF RED via border1's VTEP" leaf3 "show ip route 0.0.0.0/0 vrf RED" "via 10\.254\.1\.5%default"
ping_ok "h1 (RED) -> 198.51.100.1 (RED internet behind wan1)" h1 198.51.100.1
ping_fail "h1 (RED) must NOT reach 203.0.113.1 (BLUE)" h1 203.0.113.1
