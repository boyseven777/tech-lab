# symptom: rail 6 inside SU1 works (g11 nic6 <-> g12 nic6), but nothing on rail 6 in SU2 can reach SU1's rail-6 NICs
# reveal: s1r6 stopped advertising 10.6.1.0/24 (network statement removed) - the spines never learn the SU1 rail-6 server subnet
apply()  { cfg s1r6 <<<$'router bgp 65116\n   address-family ipv4\n      no network 10.6.1.0/24'; }
revert() { cfg s1r6 <<<$'router bgp 65116\n   address-family ipv4\n      network 10.6.1.0/24'; }
