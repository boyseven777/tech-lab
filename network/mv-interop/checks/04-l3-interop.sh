# desc: symmetric IRB across vendors over L3VNI 50001 (VRF RED): every pair routes to h20 (VLAN 20, behind ce1)
f() { expect "$1" "$2" "ip neigh flush all; ping -c3 -W1 $3" " 0% packet loss"; }
f "hce -> h20 (routed on Arista)" hce 10.10.20.14
f "hnx -> h20 (NX-OS -> Arista over the L3VNI)" hnx 10.10.20.14
f "hcv -> h20 (Cumulus -> Arista over the L3VNI)" hcv 10.10.20.14
