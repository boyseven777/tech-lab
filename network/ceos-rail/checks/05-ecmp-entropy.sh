# desc: ECMP entropy: RoCEv2-style UDP/4791 flows with varying source ports spread over the 8 spine uplinks of a rail leaf
# Counts unicast packets leaving s1r1 Ethernet9-16 (to spine1-8) while g11 sends 2000 packets to g21 on rail 1.
uplink_out() { cli s1r1 "show interfaces Ethernet9-16 counters | json" | jq -r '.interfaces | to_entries[] | "\(.key) \(.value.outUcastPkts)"' | sort; }
before=$(uplink_out)
cli g11 "timeout 60 roce-gen 10.1.2.1 --count 2000 --size 256 --sport-range 49152-53247" >/dev/null 2>&1
sleep 3
after=$(uplink_out)
used=$(join <(echo "$before") <(echo "$after") | awk '$3 - $2 >= 50 {n++} END {print n+0}')
if (( used >= 6 )); then pass "UDP source-port entropy spread the flows over $used/8 spine uplinks"
else fail "only $used/8 uplinks carried >= 50 of the 2000 packets"; join <(echo "$before") <(echo "$after") | awk '{print "        | " $1 " +" $3 - $2}'; fi
# single flow (one source port) must stay on ONE uplink - per-flow hashing, no reordering
before=$(uplink_out)
cli g11 "timeout 60 roce-gen 10.1.2.1 --count 500 --size 256 --sport-range 49999-49999" >/dev/null 2>&1
sleep 3
after=$(uplink_out)
used=$(join <(echo "$before") <(echo "$after") | awk '$3 - $2 >= 400 {n++} END {print n+0}')
if (( used == 1 )); then pass "a single flow (fixed source port) stays on exactly one uplink"
else fail "single flow spread over $used uplinks (expected exactly 1 carrying >= 400)"; fi
