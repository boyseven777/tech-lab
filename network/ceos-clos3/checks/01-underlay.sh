# desc: eBGP underlay up on every fabric link, BFD up, loopbacks reachable over 2-way ECMP, jumbo MTU end to end
for s in spine1 spine2; do
  expect_count "$s: 6 underlay eBGP sessions Established" "$s" "show ip bgp summary" "Estab" 6
  expect_count "$s: 6 BFD peers up" "$s" "show bfd peers | json" '"status": "up"' 6
done
expect_count "leaf1: VTEP of leaf3 via 2 ECMP paths" leaf1 "show ip route 10.255.2.3" "via 10\.0\.[12]\." 2
# source from the unique Loopback0 - the anycast VTEP 10.255.2.12 is shared with leaf2, so replies may land there
expect "leaf1 Lo0 -> leaf3 Lo0, 9000-byte DF ping" leaf1 "ping 10.255.1.3 source 10.255.1.1 size 9000 df-bit repeat 2" "2 received"
ping_ok "h1 -> h3 over VXLAN with 8900-byte payload, DF set" h1 10.10.10.13 "-M do -s 8900"
