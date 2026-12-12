# desc: same rail across scalable units goes leaf -> spine -> leaf, jumbo frames end to end
ping_ok "g11 nic1 -> g21 nic1 (rail 1, SU 1 -> SU 2)" g11 10.1.2.1
ping_ok "g28 nic8 -> g13 nic8 (rail 8, SU 2 -> SU 1)" g28 10.8.1.3
ping_ok "g11 -> g21 with 8900-byte DF payload" g11 10.1.2.1 "-M do -s 8900"
ping_ok "g26 nic6 -> g11 nic6 (rail 6, SU 2 -> SU 1)" g26 10.6.1.1
