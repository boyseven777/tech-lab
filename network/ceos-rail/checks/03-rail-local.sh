# desc: rail locality: NIC k only ever talks on rail k; same rail + same SU stays on one leaf (no spine hop)
ping_ok "g11 nic1 -> g18 nic1 (same rail, same SU: one leaf)" g11 10.1.1.8
expect "g11 sends rail-3 traffic out NIC 3 (eth3), never across rails" g11 "ip route get 10.3.2.5" "dev eth3"
expect_count "s1r1 reaches another rail's subnet in its own SU only via the spines (rails are separate leaves)" s1r1 "show ip route 10.3.1.0/24" "via fe80::" 8
