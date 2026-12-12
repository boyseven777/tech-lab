# symptom: new hosts in VLAN 10 on leaf3 can't resolve ARP for hosts behind other leaves; EVPN routes and NVE peers all look normal
# reveal: leaf3 maps VNI 10010 to multicast group 239.1.1.99 instead of 239.1.1.10 - its BUM traffic goes to a group no other VTEP has joined
apply()  { cfg leaf3 <<<$'interface nve1\n  member vni 10010\n    no mcast-group 239.1.1.10\n    mcast-group 239.1.1.99'; }
revert() { cfg leaf3 <<<$'interface nve1\n  member vni 10010\n    no mcast-group 239.1.1.99\n    mcast-group 239.1.1.10'; }
