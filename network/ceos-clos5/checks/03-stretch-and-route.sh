# desc: VLAN 10 stretched across all pods (L2VNI 10010) and pod-local subnets routed between pods (L3VNI 50001)
ping_ok "h11 (pod1) -> h31 (pod3), VLAN 10 stretched" h11 10.10.10.31
ping_ok "h22 (pod2) -> h12 (pod1), VLAN 10 stretched" h22 10.10.10.12
ping_ok "h13 (pod1 VLAN 110) -> h33 (pod3 VLAN 310), routed in VRF RED" h13 10.13.0.3
ping_ok "h24 (pod2 VLAN 210) -> h11 (VLAN 10), routed in VRF RED" h24 10.10.10.11
ping_ok "h11 (VLAN 10) -> h23 (pod2 leaf3, VLAN 210), routed in VRF RED" h11 10.12.0.3
