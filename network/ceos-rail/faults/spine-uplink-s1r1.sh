# symptom: rail 1 still works between SUs, but throughput tests from SU1 rail 1 are noticeably lower / uneven
# reveal: s1r1 Ethernet9-12 (to spine1-4) shut - the leaf lost half of its spine uplinks, so ECMP is 4-way instead of 8-way (1:2 oversubscribed)
apply()  { cfg s1r1 <<<$'interface Ethernet9-12\n   shutdown'; }
revert() { cfg s1r1 <<<$'interface Ethernet9-12\n   no shutdown'; }
