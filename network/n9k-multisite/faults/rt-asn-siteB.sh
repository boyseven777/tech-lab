# symptom: inside each site everything works, but nothing crosses between the sites; all BGP sessions are up
# reveal: site B's BGWs lost "rewrite-evpn-rt-asn" - auto route-targets carry the local ASN (65021:VNI vs 65011:VNI), so neither site imports the other's routes
apply()  { for b in bgwB1 bgwB2; do cfg $b <<<$'router bgp 65021\n  neighbor 10.255.10.21\n    address-family l2vpn evpn\n      no rewrite-evpn-rt-asn\n  neighbor 10.255.10.22\n    address-family l2vpn evpn\n      no rewrite-evpn-rt-asn'; done; }
revert() { for b in bgwB1 bgwB2; do cfg $b <<<$'router bgp 65021\n  neighbor 10.255.10.21\n    address-family l2vpn evpn\n      rewrite-evpn-rt-asn\n  neighbor 10.255.10.22\n    address-family l2vpn evpn\n      rewrite-evpn-rt-asn'; done; }
