# desc: EVPN overlay leaf -> pod spine -> super-spine with next-hop-unchanged at both spine tiers
for s in ss1 ss2; do expect_count "$s: 6 EVPN sessions to pod spines" "$s" "show bgp evpn summary" "Estab" 6; done
expect_count "p2s1: 2 super-spine + 4 leaf EVPN sessions" p2s1 "show bgp evpn summary" "Estab" 6
expect "p1l1 IMET for VNI 10010 from pod3 leaf keeps the ORIGINAL VTEP next hop" p1l1 "show bgp evpn route-type imet next-hop 10.254.3.11" "10\.254\.3\.11"
