# desc: route-target scope: pod VLAN VNIs live only in their pod; pod3 leaves import no pod1 VLAN-110 MAC-VRF
expect_not "p3l1 has no MAC-VRF for VNI 10110 (pod1-only VLAN)" p3l1 "show bgp evpn instance vni 10110" "VNI 10110"
expect "p1l3 has the MAC-VRF for VNI 10110" p1l3 "show bgp evpn instance" "10110"
