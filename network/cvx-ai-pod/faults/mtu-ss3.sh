# symptom: small messages between SUs are fine, large RoCE/NCCL transfers between SUs stall intermittently
# reveal: ss3 swp1-4 MTU 1500 - jumbo frames die whenever ECMP picks super-spine 3
apply()  { cfg ss3 <<<$'nv set interface swp1-4 link mtu 1500\nnv config apply -y'; }
revert() { cfg ss3 <<<$'nv set interface swp1-4 link mtu 9216\nnv config apply -y'; }
