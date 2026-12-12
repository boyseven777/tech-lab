# symptom: everything pings, but p1l1 now sends all inter-pod traffic through one pod spine
# reveal: p1l1 "maximum-paths 1" - BGP installs a single best path, ECMP across p1s1/p1s2 is gone
apply()  { cfg p1l1 <<<$'router bgp 65101\n   maximum-paths 1'; }
revert() { cfg p1l1 <<<$'router bgp 65101\n   maximum-paths 8 ecmp 8'; }
