# symptom: training traffic (rails) is fine, but SU2 servers lost storage / front-end reachability
# reveal: fe2's VLAN 20 SVI (172.31.2.254) removed - the SU2 front-end gateway is gone
apply()  { cfg fe2 <<<$'nv unset interface vlan20\nnv config apply -y'; }
revert() { cfg fe2 <<<$'nv set interface vlan20 ip address 172.31.2.254/24\nnv config apply -y'; }
