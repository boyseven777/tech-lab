# symptom: small pings work everywhere; large transfers from pod 1 stall whenever ECMP picks pod spine p1s2
# reveal: p1s2 swp1-5 MTU lowered to 1500 - VXLAN-encapsulated jumbo frames are dropped on that spine
apply()  { cfg p1s2 <<<$'nv set interface swp1-5 link mtu 1500\nnv config apply -y'; }
revert() { cfg p1s2 <<<$'nv set interface swp1-5 link mtu 9216\nnv config apply -y'; }
