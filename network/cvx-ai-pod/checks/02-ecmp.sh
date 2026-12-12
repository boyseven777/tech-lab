# desc: ECMP at both tiers: rail leaf -> 2 SU spines, SU spine -> 4 super-spines (towards the other SU)
expect_count "s1r1: rail 1 of SU2 (10.1.2.0/24) via both SU spines" s1r1 "sudo vtysh -c 'show ip route 10.1.2.0/24'" "via swp[56]" 2
expect_count "s1sp1: rail 1 of SU2 via all 4 super-spines" s1sp1 "sudo vtysh -c 'show ip route 10.1.2.0/24'" "via swp[5-8]" 4
