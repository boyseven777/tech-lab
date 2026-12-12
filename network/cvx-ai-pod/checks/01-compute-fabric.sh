# desc: 3-tier compute fabric, BGP unnumbered: super-spines see 4 SU spines, SU spines 4 rail leaves + 4 super-spines, leaves 2 SU spines
UP='\(swp[0-9]+\)\s+4\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9:]+\s+[0-9]+'
for n in ss1 ss4; do expect_count "$n: 4 SU-spine sessions up" "$n" "sudo vtysh -c 'show bgp ipv4 unicast summary'" "$UP" 4; done
for n in s1sp1 s2sp2; do expect_count "$n: 8 sessions up (4 rail leaves + 4 super-spines)" "$n" "sudo vtysh -c 'show bgp ipv4 unicast summary'" "$UP" 8; done
for n in s1r1 s2r4; do expect_count "$n: 2 SU-spine sessions up" "$n" "sudo vtysh -c 'show bgp ipv4 unicast summary'" "$UP" 2; done
