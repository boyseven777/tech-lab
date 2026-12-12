# desc: RoCE lossless profile on every leaf (config/show only on VX - no Spectrum ASIC): PFC on prio 3, ECN on TC 3, DSCP trust
for l in leaf1 leaf2 leaf3 leaf4; do
  expect "$l: qos roce mode lossless (operational)" "$l" "nv show qos roce" "mode\s+lossless\s+lossless"
done
expect "leaf3: PFC priority 3" leaf3 "nv show qos roce" "pfc-priority\s+3"
expect "leaf3: ECN congestion control enabled" leaf3 "nv show qos roce" "congestion-mode\s+ECN"
