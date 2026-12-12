# desc: overlay: iBGP EVPN with both spines as route reflectors, multicast (PIM ASM) BUM groups per L2VNI, VTEPs discovered via BGP
for s in spine1 spine2; do
  expect_count "$s: 4 RR clients exchanging EVPN prefixes" "$s" "show bgp l2vpn evpn summary" '^10\.255\.1\.[0-9]+\s+4\s+65000(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+\s*$' 4
done
expect_count "leaf3: VNIs 10010/10020 Up on groups 239.1.1.10/.20" leaf3 "show nve vni" "(10010\s+239\.1\.1\.10|10020\s+239\.1\.1\.20)\s+Up" 2
expect "leaf3: L3VNI 50001 Up with TRM group 225.3.3.3" leaf3 "show nve vni" "50001\s+225\.3\.3\.3\s+Up"
expect "leaf3: sees the vPC anycast VTEP 10.254.1.12" leaf3 "show nve peers" "10\.254\.1\.12\s+Up"
expect "leaf3: sees border1 VTEP 10.254.1.5" leaf3 "show nve peers" "10\.254\.1\.5\s+Up"
