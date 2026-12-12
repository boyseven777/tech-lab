# desc: EVPN multihop eBGP from every VTEP to both spines (loopback to loopback)
for s in spine1 spine2; do
  expect_count "$s: 6 EVPN sessions Established" "$s" "show bgp evpn summary" "Estab" 6
done
expect_count "leaf3: IMET (type-3) routes from remote VTEPs" leaf3 "show bgp evpn route-type imet" "RD: 10\.255\.1\.[1-4]:100[123]0" 3
