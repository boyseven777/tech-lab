# symptom: everything still reaches everything, but traffic from group 1 to group 3 got noticeably slower and takes a long detour
# reveal: the only global link between group 1 and group 3 (r13 Ethernet3) is down - minimal routing falls back to a path through group 2 (6 routers)
apply()  { cfg r13 <<<$'interface Ethernet3\n   shutdown'; }
revert() { cfg r13 <<<$'interface Ethernet3\n   no shutdown'; }
