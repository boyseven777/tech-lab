# desc: OSPF point-to-point adjacencies: full mesh inside each group, one global adjacency per group pair
for r in r11 r22 r33; do expect_count "$r: 2 local adjacencies FULL (no global link)" "$r" "show ip ospf neighbor" "FULL" 2; done
for r in r12 r13 r21 r23 r31 r32; do expect_count "$r: 2 local + 1 global adjacency FULL" "$r" "show ip ospf neighbor" "FULL" 3; done
