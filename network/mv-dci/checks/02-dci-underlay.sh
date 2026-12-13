# desc: DCI underlay: each gateway peers with dci1 and advertises ONLY its own loopbacks (and site B's Multi-Site VIP)
expect_count "dci1: 2 gateway sessions up" dci1 "vtysh -c 'show bgp ipv4 unicast summary'" '^10\.100\.0\.[02]\s+4\s+650(13|21)(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+' 2
expect "dci1 learns bgwA's VTEP 10.254.10.13" dci1 "vtysh -c 'show ip route bgp'" "10\.254\.10\.13/32"
expect "dci1 learns site B's Multi-Site VIP 10.254.20.100" dci1 "vtysh -c 'show ip route bgp'" "10\.254\.20\.100/32"
expect_not "dci1 has no leaf VTEP or site link (VTEP hiding)" dci1 "vtysh -c 'show ip route bgp'" "10\.254\.[12]0\.11/32|10\.0\.[12]0\."
expect "bgwA -> site B VIP, 8972-byte DF ping across the DCI" bgwA "ping 10.254.20.100 source 10.254.10.13 size 8972 df-bit repeat 2" "2 received"
