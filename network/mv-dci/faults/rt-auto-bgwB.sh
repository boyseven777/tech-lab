# symptom: hA1 and hB1 (same VLAN 10, different sites) can no longer reach each other; every BGP session is up
# reveal: bgwB's VNI 10010 went back to NX-OS auto route-targets (65021:10010) - the Arista site exports 10010:10010, so neither side imports the other's L2 routes
apply()  { cfg bgwB <<<$'evpn\n  vni 10010 l2\n    no route-target import 10010:10010\n    no route-target export 10010:10010\n    route-target import auto\n    route-target export auto'; }
revert() { cfg bgwB <<<$'evpn\n  vni 10010 l2\n    no route-target import auto\n    no route-target export auto\n    route-target import 10010:10010\n    route-target export 10010:10010'; }
