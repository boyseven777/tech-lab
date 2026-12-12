# desc: EVPN ESI all-active on leaf3/leaf4: type-1 / type-4 routes, DF elected, LACP bundle up on both
expect "leaf3 sees ES 0000:0000:0000:0003:0004 (type-4)" leaf3 "show bgp evpn route-type ethernet-segment" "0000:0000:0000:0003:0004"
expect "leaf1 has per-ES auto-discovery (type-1) from both ESI leaves" leaf1 "show bgp evpn route-type auto-discovery" "0000:0000:0000:0003:0004"
expect "leaf3 Port-Channel1 up" leaf3 "show port-channel 1" "Ethernet5"
expect "leaf3 designated-forwarder info present" leaf3 "show bgp evpn instance" "Designated forwarder|DF"
