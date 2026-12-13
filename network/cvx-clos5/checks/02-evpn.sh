# desc: EVPN on the same unnumbered sessions through both tiers; VTEPs of the other pod discovered via type-3 routes
for s in ss1 ss2; do
  expect_count "$s: 4 EVPN peers with routes" "$s" "sudo vtysh -c 'show bgp l2vpn evpn summary'" '\(swp[1-5]\)\s+4\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9:]+\s+[0-9]+' 4
done
expect "p1l1: VNI 10010 floods to p2l1's VTEP 10.255.2.1 (IMET across pods)" p1l1 "sudo vtysh -c 'show evpn vni 10010'" "10\.255\.2\.1\b"
expect "p2l3: L3VNI 50001 up in VRF RED" p2l3 "sudo vtysh -c 'show evpn vni'" "^50001\s+L3\s+.*RED"
