# desc: any host reaches any other host across the dragonfly
ping_ok "h11 -> h33 (group 1 -> group 3)" h11 10.3.3.10
ping_ok "h22 -> h11 (group 2 -> group 1)" h22 10.1.1.10
ping_ok "h12 -> h32 (group 1 -> group 3)" h12 10.3.2.10
ping_ok "h31 -> h23 (group 3 -> group 2)" h31 10.2.3.10
