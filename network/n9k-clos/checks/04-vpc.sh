# desc: vPC: peer-link up, keepalive over Eth1/6 in VRF KEEPALIVE, vPC 1 to h1 up and consistent on both peers, anycast VTEP 10.254.1.12
for l in leaf1 leaf2; do
  expect "$l: vPC peer adjacency formed" "$l" "show vpc brief" "Peer status\s+: peer adjacency formed ok"
  expect "$l: keepalive alive" "$l" "show vpc brief" "keep-alive status\s+: peer is alive"
  expect "$l: vPC 1 (Po1) up and consistent" "$l" "show vpc brief" "^1\s+Po1\s+up\s+success"
done
expect "leaf1: NVE uses the shared anycast VTEP 10.254.1.12" leaf1 "show nve interface nve1 detail" "secondary: 10\.254\.1\.12"
