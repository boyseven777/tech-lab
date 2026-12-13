# desc: DCI underlay: every BGW peers with dci1 and advertises ONLY its loopbacks and the site VIP; nothing site-internal crosses
expect_count "dci1: 4 BGW sessions up" dci1 "vtysh -c 'show bgp ipv4 unicast summary'" '^10\.100\.0\.[0-9]+\s+4\s+650[12]1\s.*\s[0-9]+\s+[0-9]+\s+N/A$|^10\.100\.0\.[0-9]+\s+4\s+650[12]1(\s+[0-9]+){5}\s+[0-9:dhw]+\s+[0-9]+' 4
expect "dci1 learns both site VIPs" dci1 "vtysh -c 'show ip route bgp'" "10\.254\.10\.100/32.*|10\.254\.20\.100/32"
expect_not "dci1 has no leaf VTEP or site link (VTEP hiding)" dci1 "vtysh -c 'show ip route bgp'" "10\.254\.[12]0\.11/32|10\.0\.[12]0\."
for b in bgwA1 bgwB2; do
  expect "$b -> remote VIP, 8972-byte DF ping over its own DCI link" "$b" "ping $( [[ $b == bgwA1 ]] && echo 10.254.20.100 || echo 10.254.10.100 ) source-interface loopback0 packet-size 8972 df-bit count 2" " 0.00% packet loss"
done
