# symptom: the NX-OS pair's host can't resolve ARP for hosts on other vendors (existing ARP entries keep working until they expire)
# reveal: nx1/nx2 VNI 10010 lost "ingress-replication protocol bgp" - no type-3 route, so no other VTEP floods BUM to the NX-OS pair and it floods to nobody
apply()  { for n in nx1 nx2; do cfg $n <<<$'interface nve1\n  member vni 10010\n    no ingress-replication protocol bgp'; done; }
revert() { for n in nx1 nx2; do cfg $n <<<$'interface nve1\n  member vni 10010\n    ingress-replication protocol bgp'; done; }
