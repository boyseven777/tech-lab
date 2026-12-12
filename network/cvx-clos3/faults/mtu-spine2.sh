# symptom: small pings work everywhere; large transfers between leaves stall whenever ECMP picks spine2
# reveal: spine2 swp1-5 MTU lowered to 1500 - VXLAN-encapsulated jumbo frames are dropped on that spine
apply()  { cfg spine2 <<<$'nv set interface swp1-5 link mtu 1500\nnv config apply -y'; }
revert() { cfg spine2 <<<$'nv set interface swp1-5 link mtu 9216\nnv config apply -y'; }
