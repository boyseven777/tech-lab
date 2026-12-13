# desc: L2VNI 10010 bridged across vendors (ARP cache flushed first, so BUM / ingress replication is exercised)
f() { expect "$1" "$2" "ip neigh flush all; ping -c3 -W1 ${4:-} $3" " 0% packet loss"; }
f "hce (Arista MLAG) -> hnx (NX-OS vPC)" hce 10.10.10.12
f "hce (Arista MLAG) -> hcv (Cumulus EVPN-MH)" hce 10.10.10.13
f "hnx (NX-OS vPC) -> hcv (Cumulus EVPN-MH)" hnx 10.10.10.13
f "hnx -> hcv with 8900-byte DF payload" hnx 10.10.10.13 "-M do -s 8900"
