# symptom: group 1 <-> group 2 traffic now detours through group 3, the r12-r21 link is up/up and passes pings between its two ends
# reveal: r12 Ethernet3 (global link to r21) made OSPF-passive - no adjacency on the only g1-g2 global link
apply()  { cfg r12 <<<$'router ospf 1\n   passive-interface Ethernet3'; }
revert() { cfg r12 <<<$'router ospf 1\n   no passive-interface Ethernet3'; }
