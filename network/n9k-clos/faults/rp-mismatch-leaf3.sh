# symptom: h2 on leaf3 can't reach h1 in the same VLAN, but routed traffic to h3 and all BGP sessions look fine
# reveal: leaf3 points 224.0.0.0/4 at RP 10.254.254.9, which doesn't exist - leaf3 can't join the BUM groups' shared trees, so ARP for VLAN 10 never reaches the other VTEPs
apply()  { cfg leaf3 <<<$'no ip pim rp-address 10.254.254.1 group-list 224.0.0.0/4\nip pim rp-address 10.254.254.9 group-list 224.0.0.0/4'; }
revert() { cfg leaf3 <<<$'no ip pim rp-address 10.254.254.9 group-list 224.0.0.0/4\nip pim rp-address 10.254.254.1 group-list 224.0.0.0/4'; }
