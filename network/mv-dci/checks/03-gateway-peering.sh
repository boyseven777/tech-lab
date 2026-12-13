# desc: cross-vendor gateway pair: Arista domain gateway <-> Cisco Multi-Site BGW, eBGP EVPN multihop, routes imported both ways
expect "bgwA: remote-domain EVPN session to bgwB Established" bgwA "show bgp evpn summary" "10\.255\.20\.21 .*Estab"
expect "bgwB: EVPN session to bgwA exchanging prefixes" bgwB "show bgp l2vpn evpn summary" '^10\.255\.10\.13\s+4\s+65013(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+\s*$'
expect "bgwB: NVE is a Multi-Site BGW on loopback100" bgwB "show nve interface nve1 detail" "[Mm]ulti-?[Ss]ite.*loopback100"
expect "bgwB: tunnel to the Arista gateway VTEP 10.254.10.13 is Up" bgwB "show nve peers" "10\.254\.10\.13\s+Up"
expect "bgwA: tunnel to site B's VIP 10.254.20.100" bgwA "show vxlan vtep" "10\.254\.20\.100"
