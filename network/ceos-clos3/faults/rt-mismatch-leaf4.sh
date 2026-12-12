# symptom: h4 and h6 are both in 10.20.30.0/24 (VLAN 30) but cannot ping each other; all BGP sessions are Established
# reveal: leaf4 vlan 30 route-target changed to 10030:10031 - leaf4 no longer imports (or exports matching) type-2/type-3 routes for VNI 10030
apply()  { cfg leaf4 <<<$'router bgp 65104\n   vlan 30\n      no route-target both 10030:10030\n      route-target both 10030:10031'; }
revert() { cfg leaf4 <<<$'router bgp 65104\n   vlan 30\n      no route-target both 10030:10031\n      route-target both 10030:10030'; }
