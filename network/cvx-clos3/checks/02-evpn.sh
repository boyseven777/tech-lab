# desc: EVPN carried on the same unnumbered sessions; every leaf has L2VNIs 10010/10020/10030 and L3VNIs 50001/50002 up
expect_count "spine1: 5 EVPN peers with routes" spine1 "sudo vtysh -c 'show bgp l2vpn evpn summary'" '\(swp[1-5]\)\s+4\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9]+\s+[0-9:]+\s+[0-9]+' 5
expect_count "leaf3: 5 VNIs (3 L2 + 2 L3)" leaf3 "sudo vtysh -c 'show evpn vni'" '^(100[123]0|5000[12])\s' 5
expect "leaf4 has IMET from the MLAG anycast VTEP 10.255.2.12" leaf4 "sudo vtysh -c 'show evpn vni 10010'" "10\.255\.2\.12"
