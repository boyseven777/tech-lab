# desc: underlay: OSPF point-to-point /31s, PIM sparse-mode everywhere, anycast RP 10.254.254.1 on both spines, jumbo MTU
for s in spine1 spine2; do
  expect_count "$s: 4 OSPF neighbors FULL" "$s" "show ip ospf neighbors" "FULL" 4
  expect_count "$s: 4 PIM neighbors" "$s" "show ip pim neighbor" "Ethernet1/[1-4]" 4
done
expect "leaf3: underlay RP (224.0.0.0/4) is anycast 10.254.254.1" leaf3 "show ip pim rp" "RP: 10\.254\.254\.1"
expect "spine1: anycast-RP set lists both spines" spine1 "show ip pim rp" "^\s*10\.255\.0\.1\*?\s+10\.255\.0\.2"
# Sourced on each spine, so ECMP can't hide a low-MTU spine
for s in spine1 spine2; do
  expect "$s -> leaf3 Lo0, 8972-byte DF ping" "$s" "ping 10.255.1.3 packet-size 8972 df-bit count 2" " 0.00% packet loss"
done
