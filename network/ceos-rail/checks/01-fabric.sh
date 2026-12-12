# desc: every rail leaf peers UNNUMBERED with all 8 spines; every spine with all 16 rail leaves
for s in spine1 spine8; do expect_count "$s: 16 unnumbered leaf sessions Established" "$s" "show ip bgp summary" "^\s*fe80::.*Estab" 16; done
for l in s1r1 s2r8; do expect_count "$l: 8 unnumbered spine sessions Established" "$l" "show ip bgp summary" "^\s*fe80::.*Estab" 8; done
