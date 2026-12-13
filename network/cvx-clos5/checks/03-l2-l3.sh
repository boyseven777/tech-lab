# desc: VLAN 10 stretched across pods (VNI 10010), pod-local VLANs routed in VRF RED over L3VNI 50001 (symmetric IRB), VRR gateways
ping_ok "h11 -> VRR gateway 10.10.10.1" h11 10.10.10.1
ping_ok "h11 (pod 1) -> h21 (pod 2), VLAN 10 bridged across 5 stages" h11 10.10.10.21
ping_ok "h11 -> h21 with 8900-byte DF payload" h11 10.10.10.21 "-M do -s 8900"
ping_ok "h12 -> h13, VLAN 110 bridged inside pod 1" h12 10.11.0.13
ping_ok "h12 (pod 1 VLAN 110) -> h22 (pod 2 VLAN 210), routed in VRF RED" h12 10.12.0.22
ping_ok "h23 (pod 2 VLAN 210) -> h11 (VLAN 10), routed in VRF RED" h23 10.10.10.11
