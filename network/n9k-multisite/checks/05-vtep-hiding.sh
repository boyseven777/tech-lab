# desc: VTEP hiding: a site's leaf tunnels only to its own BGWs; the other site is reached through the local VIP
expect_not "leafA1 never tunnels to a site-B VTEP" leafA1 "show nve peers" "10\.254\.20\."
expect "leafA1 has the local VIP 10.254.10.100 as NVE peer" leafA1 "show nve peers" "10\.254\.10\.100\s+Up"
expect "leafA1 learns hB1's MAC behind the local VIP" leafA1 "show l2route evpn mac all" "10\.254\.10\.100"
