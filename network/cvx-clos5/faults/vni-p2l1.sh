# symptom: h11 and h21 (same subnet, different pods) can't reach each other; routed traffic and all sessions look fine
# reveal: p2l1 maps VLAN 10 to VNI 10011 instead of 10010 - h21's frames go into a VNI nobody else has
apply()  { cfg p2l1 <<<$'nv config detach\nnv unset bridge domain br_default vlan 10 vni 10010\nnv set bridge domain br_default vlan 10 vni 10011\nnv config apply -y'; }
revert() { cfg p2l1 <<<$'nv config detach\nnv unset bridge domain br_default vlan 10 vni 10011\nnv set bridge domain br_default vlan 10 vni 10010\nnv config apply -y'; }
