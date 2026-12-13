# desc: both sites stand on their own: site A (Arista) eBGP underlay + EVPN, site B (Cisco) OSPF + iBGP EVPN route reflector
expect_count "spineA: 2 underlay sessions Established" spineA "show ip bgp summary" "Estab" 2
expect_count "spineA: 2 EVPN sessions (leafA1 + bgwA)" spineA "show bgp evpn summary" "Estab" 2
expect_count "spineB: 2 OSPF neighbors FULL" spineB "show ip ospf neighbors" "FULL" 2
expect_count "spineB: 2 RR clients exchanging EVPN prefixes" spineB "show bgp l2vpn evpn summary" '^10\.255\.20\.[0-9]+\s+4\s+65021(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+\s*$' 2
ping_ok "hA1 -> its anycast gateway 10.10.10.1 (site A)" hA1 10.10.10.1
ping_ok "hB1 -> its anycast gateway 10.10.10.1 (site B)" hB1 10.10.10.1
