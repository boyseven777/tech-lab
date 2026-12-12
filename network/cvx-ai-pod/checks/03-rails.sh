# desc: rail traffic: same rail inside an SU (one leaf), same rail across SUs (leaf-spine-superspine-spine-leaf), jumbo end to end
ping_ok "g11 nic1 -> g14 nic1 (rail 1, same SU)" g11 10.1.1.4
ping_ok "g11 nic1 -> g21 nic1 (rail 1, SU1 -> SU2)" g11 10.1.2.1
ping_ok "g24 nic3 -> g12 nic3 (rail 3, SU2 -> SU1)" g24 10.3.1.2
# flush first: a frag-needed seen during an MTU fault is cached as a lower PMTU for ~10 min (LAB-QUIRKS L5)
expect "g11 -> g21 with 8900-byte DF payload across 5 hops" g11 "ip route flush cache; ping -c3 -W1 -M do -s 8900 10.1.2.1" " 0% packet loss"
# Sourced on each super-spine, so ECMP can't route around a super-spine with a low MTU (fault mtu-ss3)
for s in ss1 ss2 ss3 ss4; do
  expect "$s -> s1r1 Lo, 8900-byte DF ping over its own fabric links" "$s" "sudo ip vrf exec default ping -c2 -W1 -M do -s 8900 10.255.1.1" " 0% packet loss"
done
