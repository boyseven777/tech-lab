# desc: Multi-Site: anycast BGW pair per site (shared VIP), eBGP EVPN between the sites' BGWs, remote site seen only as its VIP
for b in bgwA1 bgwA2 bgwB1 bgwB2; do
  expect "$b: NVE uses the site's Multi-Site VIP" "$b" "show nve interface nve1 detail" "[Mm]ulti-?[Ss]ite.*loopback100"
  expect_count "$b: EVPN to both remote BGWs" "$b" "show bgp l2vpn evpn summary" '^10\.255\.[12]0\.2[12]\s+4\s+650[12]1(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+\s*$' 2
done
expect "bgwA1 sees site B as its VIP 10.254.20.100" bgwA1 "show nve peers" "10\.254\.20\.100\s+Up"
for b in bgwA1 bgwA2 bgwB1 bgwB2; do
  x=$([[ $b == bgwA* ]] && echo 10 || echo 20)
  expect "$b: loopback100 is the shared site VIP 10.254.$x.100" "$b" "show ip interface loopback100" "IP address: 10\.254\.$x\.100,"
done
