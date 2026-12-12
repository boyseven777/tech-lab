# desc: 8-way ECMP: a rail leaf reaches the same rail in the other SU over all 8 spines
expect_count "s1r1: 10.1.2.0/24 (rail 1, SU 2) via 8 spines" s1r1 "show ip route 10.1.2.0/24" "via fe80::" 8
expect_count "s2r1: 10.1.1.0/24 (rail 1, SU 1) via 8 spines" s2r1 "show ip route 10.1.1.0/24" "via fe80::" 8
