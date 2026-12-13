# symptom: the NX-OS pair's host can't reach hosts on the other vendors in VLAN 10; routing and all EVPN sessions look fine
# reveal: nx1/nx2 VNI 10010 went back to "route-target auto" - NX-OS auto-RTs are <local ASN>:<VNI> (65103:10010), which no other vendor exports
apply()  { for n in nx1 nx2; do cfg $n <<<$'evpn\n  vni 10010 l2\n    no route-target import 10010:10010\n    no route-target export 10010:10010\n    route-target import auto\n    route-target export auto'; done; }
revert() { for n in nx1 nx2; do cfg $n <<<$'evpn\n  vni 10010 l2\n    no route-target import auto\n    no route-target export auto\n    route-target import 10010:10010\n    route-target export 10010:10010'; done; }
