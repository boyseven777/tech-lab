# desc: MLAG leaf1/leaf2: peer alive, backup active, bond1 dual-connected, shared VTEP and shared router MAC
expect "leaf1 MLAG peer alive" leaf1 "sudo clagctl" "The peer is alive"
expect "leaf1 bond1 dual-connected" leaf1 "sudo clagctl" "bond1\s+bond1\s+1\s+-"
expect "leaf2 routes behind 10.255.2.12 with the shared anycast router MAC" leaf2 "sudo vtysh -c 'show evpn vni 50001'" "Router MAC: 44:38:39:ff:00:12"
