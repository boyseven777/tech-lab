# desc: border1 VRF-lite to wan1: each tenant reaches only its own internet prefix
ping_ok "h1 (RED, MLAG pair) -> 198.51.100.1" h1 198.51.100.1
ping_ok "h4 (BLUE) -> 203.0.113.1" h4 203.0.113.1
ping_fail "h1 (RED) must NOT reach 203.0.113.1" h1 203.0.113.1
