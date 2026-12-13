# desc: VTEP hiding on both sides: each leaf tunnels only to its own gateway; the other site is never visible
expect_not "leafA1: no tunnel to any site-B VTEP" leafA1 "show vxlan vtep" "10\.254\.20\."
expect "leafA1: hB1's MAC is behind bgwA's VTEP 10.254.10.13" leafA1 "show vxlan address-table vlan 10" "10\.254\.10\.13"
expect_not "leafB1: no tunnel to any site-A VTEP" leafB1 "show nve peers" "10\.254\.10\."
expect "leafB1: local VIP 10.254.20.100 is an NVE peer" leafB1 "show nve peers" "10\.254\.20\.100\s+Up"
