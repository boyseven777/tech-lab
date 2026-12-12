# symptom: unicast between all hosts is fine, but h3 on leaf3 receives no multicast from senders on other leaves (TRM)
# reveal: leaf3 maps L3VNI 50001 to underlay group 225.3.3.9 instead of 225.3.3.3 - routed tenant multicast is sent to 225.3.3.3, a group leaf3 no longer joins
apply()  { cfg leaf3 <<<$'interface nve1\n  member vni 50001 associate-vrf\n    no mcast-group 225.3.3.3\n    mcast-group 225.3.3.9'; }
revert() { cfg leaf3 <<<$'interface nve1\n  member vni 50001 associate-vrf\n    no mcast-group 225.3.3.9\n    mcast-group 225.3.3.3'; }
