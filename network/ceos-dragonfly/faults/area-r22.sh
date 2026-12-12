# symptom: r22 still forwards, but one of its two links carries no routing and some paths through group 2 changed
# reveal: r22 Ethernet1 moved to OSPF area 0.0.0.1 - area mismatch with r21, the adjacency never forms
apply()  { cfg r22 <<<$'interface Ethernet1\n   ip ospf area 0.0.0.1'; }
revert() { cfg r22 <<<$'interface Ethernet1\n   ip ospf area 0.0.0.0'; }
