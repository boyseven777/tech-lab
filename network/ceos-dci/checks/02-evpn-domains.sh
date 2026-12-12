# desc: local EVPN domain per site + remote domain between the BGWs (multihop over the WAN)
expect_count "spineA: 3 EVPN sessions (2 leaves + BGW)" spineA "show bgp evpn summary" "Estab" 3
expect "bgwA: remote-domain EVPN session to bgwB Established" bgwA "show bgp evpn summary" "10\.255\.20\.13 .*Estab"
expect "bgwA re-originates site-B MACs into site A (domain remote routes present)" bgwA "show bgp evpn route-type mac-ip" "remote"
