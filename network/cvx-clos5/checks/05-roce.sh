# desc: RoCE lossless profile on every leaf (config/show only on VX - no Spectrum ASIC): PFC on prio 3, ECN on TC 3
for l in p1l1 p1l2 p1l3 p2l1 p2l2 p2l3; do
  expect "$l: qos roce mode lossless (operational)" "$l" "nv show qos roce" "mode\s+lossless\s+lossless"
done
expect "p2l2: PFC priority 3" p2l2 "nv show qos roce" "pfc-priority\s+3"
expect "p2l2: ECN congestion control enabled" p2l2 "nv show qos roce" "congestion-mode\s+ECN"
