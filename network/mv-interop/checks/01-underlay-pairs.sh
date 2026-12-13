# desc: underlay + pair redundancy (pre-built): numbered eBGP to both spines, Arista MLAG, NX-OS vPC, Cumulus EVPN-MH segment
expect_count "spine1 (cEOS): 6 underlay sessions Established" spine1 "show ip bgp summary" "Estab" 6
expect_count "spine2 (Cumulus): 6 numbered underlay sessions up" spine2 "sudo vtysh -c 'show bgp ipv4 unicast summary'" '^([a-z0-9-]+\()?10\.0\.2\.[0-9]+\)?\s+4\s+651[0-9]{2}(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+' 6
expect "ce1: MLAG active" ce1 "show mlag" "state\s+:\s+Active"
expect "nx1: vPC peer adjacency formed" nx1 "show vpc brief" "Peer status\s+: peer adjacency formed ok"
expect "cv1: ethernet segment for hcv is up" cv1 "sudo vtysh -c 'show evpn es'" "03:44:38:39:be:ef:56"
