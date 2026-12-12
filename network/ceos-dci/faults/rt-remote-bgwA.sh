# symptom: routed traffic between sites works, but the stretched VLAN 10 is broken between hA1 and hB1
# reveal: bgwA's remote-domain route-target for VLAN 10 changed to 10010:10099 - L2 routes no longer import between domains (type-5 still does)
apply()  { cfg bgwA <<<$'router bgp 65013\n   vlan 10\n      no route-target import export evpn domain remote 10010:10010\n      route-target import export evpn domain remote 10010:10099'; }
revert() { cfg bgwA <<<$'router bgp 65013\n   vlan 10\n      no route-target import export evpn domain remote 10010:10099\n      route-target import export evpn domain remote 10010:10010'; }
