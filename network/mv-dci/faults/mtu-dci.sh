# symptom: small pings between the sites work; large transfers between them stall; inside each site jumbo frames are fine
# reveal: dci1 eth2 (towards bgwB) has MTU 1500 - VXLAN-encapsulated jumbo frames are dropped on the provider link
apply()  { cfg dci1 <<<'ip link set eth2 mtu 1500'; }
# dci1 (Linux) answers with ICMP frag-needed, so bgwA's kernel caches PMTU 1500 towards site B for ~10 min (LAB-QUIRKS L5)
revert() { cfg dci1 <<<'ip link set eth2 mtu 9216'; docker exec "$(cname bgwA)" ip route flush cache; }
