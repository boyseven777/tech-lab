# desc: each site: OSPF underlay, iBGP EVPN with the spine as route reflector for the leaf and both BGWs
for s in A B; do
  expect_count "spine$s: 3 OSPF neighbors FULL" "spine$s" "show ip ospf neighbors" "FULL" 3
  expect_count "spine$s: 3 RR clients exchanging EVPN prefixes" "spine$s" "show bgp l2vpn evpn summary" '^10\.255\.[12]0\.[0-9]+\s+4\s+650[12]1(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+\s*$' 3
done
