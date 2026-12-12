# desc: RoCE lossless profile on every compute switch (config + operational show on VX; no Spectrum ASIC): PFC prio 3, ECN, DSCP trust
for n in ss1 ss2 ss3 ss4 s1sp1 s1sp2 s2sp1 s2sp2 s1r1 s1r2 s1r3 s1r4 s2r1 s2r2 s2r3 s2r4; do expect "$n: qos roce lossless" "$n" "nv show qos roce" "mode\s+lossless\s+lossless"; done
expect "s2r3: PFC on switch-priority 3" s2r3 "nv show qos roce" "pfc-priority\s+3"
expect "s2r3: ECN congestion control" s2r3 "nv show qos roce" "congestion-mode\s+ECN"
expect_not "front-end fe1 is NOT lossless (storage/mgmt traffic stays best effort)" fe1 "nv show qos roce" "mode\s+lossless\s+lossless"
