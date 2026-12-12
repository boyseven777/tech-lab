# desc: RoCEv2 classification on rail leaves (mode C on cEOS: DSCP maps + trust work; PFC/ECN/ETS are not available on cEOS-lab)
# EOS defaults already map DSCP 26 -> TC 3 and 48 -> TC 6, so the explicit "qos map" lines are no-ops and never show in
# the running-config - grade the EFFECTIVE map instead.
tc_of() { cli s1r1 "show qos maps | json" | jq -r ".dscpToTcMap[\"$1\"]"; }
[[ $(tc_of 26) == 3 ]] && pass "s1r1: DSCP 26 (RoCE data) -> traffic-class 3" || fail "s1r1: DSCP 26 maps to TC $(tc_of 26), expected 3"
[[ $(tc_of 48) == 6 ]] && pass "s1r1: DSCP 48 (CNP) -> traffic-class 6" || fail "s1r1: DSCP 48 maps to TC $(tc_of 48), expected 6"
expect "s1r1 Ethernet1 trusts DSCP from the server NIC" s1r1 "show running-config interfaces Ethernet1" "qos trust dscp"
expect "s2r4 Ethernet1 trusts DSCP from the server NIC" s2r4 "show running-config interfaces Ethernet1" "qos trust dscp"
