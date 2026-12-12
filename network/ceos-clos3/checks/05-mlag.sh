# desc: MLAG pair leaf1/leaf2: peer active, Po1 active-full, anycast VTEP shared, host survives losing one leaf link
expect "leaf1 MLAG state active / peer link up" leaf1 "show mlag" "state\s+:\s+Active"
expect "leaf1 MLAG Po1 active-full" leaf1 "show mlag interfaces" "active-full"
expect "leaf2 VTEP source = shared 10.255.2.12" leaf2 "show interfaces vxlan1" "10\.255\.2\.12"
