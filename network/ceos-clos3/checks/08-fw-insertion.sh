# desc: stateful firewall insertion RED<->BLUE on border1: RED may open icmp/tcp-5201 to BLUE, BLUE cannot open to RED
ping_ok "h1 (RED) -> h4 (BLUE) through fw1" h1 10.20.30.14
ping_fail "h4 (BLUE) -> h1 (RED) must be blocked by fw1" h4 10.10.10.11
expect "fw1 forwarded RED->BLUE icmp (counter > 0)" fw1 "nft list chain inet fw forward" "icmp counter packets [1-9]"
