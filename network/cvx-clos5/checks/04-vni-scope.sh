# desc: VNI scope: pod-local VLANs stay in their pod; the other pod reaches them only as routed (type-5 / host) routes
expect_not "p2l2 has no L2VNI 10110 (pod-1-only VLAN)" p2l2 "sudo vtysh -c 'show evpn vni'" "^10110\s"
expect "p1l2 has L2VNI 10110" p1l2 "sudo vtysh -c 'show evpn vni'" "^10110\s"
expect "p2l2 reaches h12 as a routed host route in VRF RED" p2l2 "sudo vtysh -c 'show ip route vrf RED 10.11.0.12'" "10\.11\.0\.12/32"
