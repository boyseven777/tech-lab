# symptom: h1 <-> h2 (same subnet, different leaf pairs) loses packets or fails completely, while routed traffic and all BGP/EVPN sessions look fine
# reveal: leaf3 maps VLAN 10 to VNI 10011 instead of 10010 - frames entering via leaf3 are bridged into a VNI nobody else has
apply()  { cfg leaf3 <<<$'nv config detach\nnv unset bridge domain br_default vlan 10 vni 10010\nnv set bridge domain br_default vlan 10 vni 10011\nnv config apply -y'; }
revert() { cfg leaf3 <<<$'nv config detach\nnv unset bridge domain br_default vlan 10 vni 10011\nnv set bridge domain br_default vlan 10 vni 10010\nnv config apply -y'; }
