# desc: per-site eBGP underlay, BGW <-> WAN underlay carrying ONLY BGW loopbacks (no site routes leak into the WAN)
for s in spineA spineB; do expect_count "$s: 3 underlay sessions Established" "$s" "show ip bgp summary" "Estab" 3; done
expect_count "wan1 learns exactly the 4 BGW loopbacks via BGP" wan1 "show ip route" "^ B E\s+10\.25[45]\.(10|20)\.13/32" 4
expect_not "wan1 has no site-internal prefixes (leaf VTEPs hidden)" wan1 "show ip route" "10\.254\.(10|20)\.1[12]/32"
expect "bgwA reaches bgwB VTEP across the WAN" bgwA "ping 10.254.20.13 source 10.254.10.13 repeat 2" "2 received"
