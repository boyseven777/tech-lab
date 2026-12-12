# symptom: h2 (leaf1/leaf2) and h5 (leaf3) share 10.10.20.0/24 but cannot ping each other, yet both can ping hosts in other subnets
# reveal: leaf3 maps VLAN 20 to VNI 10021 instead of 10020 - bridged traffic is sent in the wrong VNI; routed traffic still works over L3VNI 50001
apply()  { cfg leaf3 <<<$'interface Vxlan1\n   no vxlan vlan 20 vni 10020\n   vxlan vlan 20 vni 10021'; }
revert() { cfg leaf3 <<<$'interface Vxlan1\n   no vxlan vlan 20 vni 10021\n   vxlan vlan 20 vni 10020'; }
