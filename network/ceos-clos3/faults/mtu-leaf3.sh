# symptom: small pings between h1 and h3 work, but large transfers (iperf3, 8000-byte pings) between the pairs stall
# reveal: leaf3 fabric links Ethernet1-2 MTU lowered to 1500 - VXLAN-encapsulated jumbo frames are dropped (no PMTUD inside the overlay)
apply()  { cfg leaf3 <<<$'interface Ethernet1-2\n   mtu 1500'; }
revert() { cfg leaf3 <<<$'interface Ethernet1-2\n   mtu 9214'; }
