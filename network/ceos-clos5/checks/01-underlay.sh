# desc: 5-stage underlay: super-spines see all 6 pod spines; pod spines peer UNNUMBERED (IPv6 LL, RFC 5549) with 4 leaves; inter-pod ECMP
for s in ss1 ss2; do expect_count "$s: 6 spine sessions Established" "$s" "show ip bgp summary" "Estab" 6; done
for s in p1s1 p1s2 p2s1 p2s2 p3s1 p3s2; do
  expect_count "$s: 2 super-spine + 4 unnumbered leaf sessions Established" "$s" "show ip bgp summary" "Estab" 6
  expect_count "$s: leaf sessions are IPv6 link-local (unnumbered)" "$s" "show ip bgp summary" "^\s*fe80::.*Estab" 4
done
expect_count "p1l1: VTEP of p3l4 reachable over both pod spines (RFC 5549 next hops)" p1l1 "show ip route 10.254.3.14" "via fe80::" 2
expect "p1l1 Lo0 -> p3l4 Lo0, 9000-byte DF ping across 5 stages" p1l1 "ping 10.255.3.14 source 10.255.1.11 size 9000 df-bit repeat 2" "2 received"
ping_ok "h11 (pod1) -> h31 (pod3) over VXLAN, 8900-byte payload, DF set" h11 10.10.10.31 "-M do -s 8900"
