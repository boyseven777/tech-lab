# symptom: h23 reaches h22 (same VLAN) but nothing in other subnets; bridged traffic everywhere is fine
# reveal: p2l3's VRF RED uses L3VNI 50009 instead of 50001 - its type-5/host routes carry a VNI the other VTEPs don't route into
apply()  { cfg p2l3 <<<$'nv config detach\nnv unset vrf RED evpn vni 50001\nnv set vrf RED evpn vni 50009\nnv config apply -y'; }
revert() { cfg p2l3 <<<$'nv config detach\nnv unset vrf RED evpn vni 50009\nnv set vrf RED evpn vni 50001\nnv config apply -y'; }
