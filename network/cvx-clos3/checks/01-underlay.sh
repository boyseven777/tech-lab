# desc: unnumbered eBGP underlay (BGP on swp interfaces, no IPv4 on fabric links), BFD up, ECMP between leaves, jumbo MTU
for s in spine1 spine2; do
  expect_count "$s: 5 unnumbered IPv4 sessions up (prefixes received)" "$s" "sudo vtysh -c 'show bgp ipv4 unicast summary'" '\(swp[1-5]\)\s+4\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9:]+\s+[0-9]+' 5
  # Cumulus runs BFD in ptmd (not FRR bfdd): per-neighbour BFD state is in "show bgp neighbors"
  expect_count "$s: BFD up on all 5 sessions" "$s" "sudo vtysh -c 'show bgp neighbors'" 'Status: Up, Last update' 5
done
expect_count "leaf1: leaf4 loopback via both spines (ECMP)" leaf1 "sudo vtysh -c 'show ip route 10.255.1.4'" "via swp[12]" 2
ping_ok "h1 -> VRR gateway 10.10.10.1" h1 10.10.10.1
ping_ok "h1 -> h2 across pairs with 8900-byte DF payload" h1 10.10.10.12 "-M do -s 8900"
# Sourced on each spine, so ECMP can't route around a spine with a low MTU (fault mtu-spine2)
for s in spine1 spine2; do
  expect "$s -> leaf4 Lo0, 8900-byte DF ping over its own fabric link" "$s" "sudo ip vrf exec default ping -c2 -W1 -M do -s 8900 10.255.1.4" " 0% packet loss"
done
