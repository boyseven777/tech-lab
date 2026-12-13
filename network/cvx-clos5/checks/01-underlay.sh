# desc: 5-stage underlay: BGP unnumbered on every fabric link (super-spine <-> pod spine <-> leaf), BFD, RFC 7938 ASNs, inter-pod ECMP, jumbo MTU
for s in ss1 ss2; do
  expect_count "$s: 4 unnumbered sessions to the pod spines (prefixes received)" "$s" "sudo vtysh -c 'show bgp ipv4 unicast summary'" '\(swp[1-5]\)\s+4\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9:]+\s+[0-9]+' 4
  expect_count "$s: BFD up on all 4 sessions" "$s" "sudo vtysh -c 'show bgp neighbors'" 'Status: Up, Last update' 4
done
for s in p1s1 p1s2 p2s1 p2s2; do
  expect_count "$s: 2 super-spine + 3 leaf sessions up" "$s" "sudo vtysh -c 'show bgp ipv4 unicast summary'" '\(swp[1-5]\)\s+4\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9:]+\s+[0-9]+' 5
done
expect_count "p1l1: p2l1 loopback via both pod spines (ECMP)" p1l1 "sudo vtysh -c 'show ip route 10.255.2.1'" "via swp[12]" 2
expect_count "p1s1: p2l1 loopback via both super-spines (ECMP)" p1s1 "sudo vtysh -c 'show ip route 10.255.2.1'" "via swp[12]" 2
# Sourced on each pod spine and super-spine, so ECMP can't route around a low-MTU switch (fault mtu-p1s2)
for s in ss1 ss2 p1s1 p1s2; do
  expect "$s -> p2l1 Lo, 8900-byte DF ping" "$s" "sudo ip vrf exec default ping -c2 -W1 -M do -s 8900 10.255.2.1" " 0% packet loss"
done
