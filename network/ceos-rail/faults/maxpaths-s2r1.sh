# symptom: everything pings, but all traffic from SU2 rail 1 to SU1 piles onto a single spine
# reveal: s2r1 "maximum-paths 1" - BGP installs only one best path; ECMP entropy is useless without multipath
apply()  { cfg s2r1 <<<$'router bgp 65121\n   maximum-paths 1'; }
revert() { cfg s2r1 <<<$'router bgp 65121\n   maximum-paths 8 ecmp 8'; }
