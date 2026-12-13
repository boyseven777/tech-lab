# symptom: small pings between the sites work; large transfers stall whenever traffic uses bgwA1's DCI link
# reveal: dci1 eth1 (towards bgwA1) has MTU 1500 - VXLAN-encapsulated jumbo frames are dropped on that link
apply()  { cfg dci1 <<<'ip link set eth1 mtu 1500'; }
revert() { cfg dci1 <<<'ip link set eth1 mtu 9216'; }
