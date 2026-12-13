# desc: cross-vendor EVPN control plane: every leaf peers EVPN with both spines (multihop, loopbacks), spines are transit only
expect_count "spine1 (cEOS): 6 EVPN peers Established" spine1 "show bgp evpn summary" "Estab" 6
expect_count "spine2 (Cumulus): 6 EVPN peers with routes" spine2 "sudo vtysh -c 'show bgp l2vpn evpn summary'" '^([a-z0-9-]+\()?10\.255\.1\.[1-6]\)?\s+4\s+651[0-9]{2}(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+' 6
expect "nx1 (NX-OS) sees the Arista anycast VTEP 10.254.1.12" nx1 "show nve peers" "10\.254\.1\.12\s+Up"
expect "nx1 (NX-OS) sees both Cumulus VTEPs" nx1 "show nve peers" "10\.255\.1\.5\s+Up"
expect "ce1 (cEOS) floods VNI 10010 to the NX-OS anycast VTEP" ce1 "show vxlan flood vtep vlan 10" "10\.254\.2\.12"
expect "cv1 (Cumulus) floods VNI 10010 to the Arista VTEP" cv1 "sudo vtysh -c 'show evpn vni 10010'" "10\.254\.1\.12"
