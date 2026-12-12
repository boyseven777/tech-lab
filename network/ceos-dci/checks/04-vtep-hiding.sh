# desc: Multi-Site VTEP hiding: site A leaves tunnel to their own BGW for anything in site B, never to site-B VTEPs
expect "leafA1: hB1's MAC is behind bgwA's VTEP 10.254.10.13" leafA1 "show vxlan address-table vlan 10" "10\.254\.10\.13"
expect_not "leafA1: no VXLAN tunnel to any site-B VTEP" leafA1 "show vxlan vtep" "10\.254\.20\."
expect_not "leafA1: site-B VTEPs not even routable from site A" leafA1 "show ip route 10.254.20.11" "B E\s+10\.254\.20\.11"
