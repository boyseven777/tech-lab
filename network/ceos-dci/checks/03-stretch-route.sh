# desc: VLAN 10 stretched across sites through the gateways; site-local subnets routed between sites (type-5 re-origination)
ping_ok "hA1 -> hB1, VLAN 10 stretched site A <-> site B" hA1 10.10.10.21
ping_ok "hA2 (site A VLAN 20) -> hB2 (site B VLAN 30) routed across sites" hA2 10.10.30.22
ping_ok "hB1 -> hA2, routed across sites" hB1 10.10.20.12
