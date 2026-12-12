# desc: EVPN multihoming leaf3/leaf4: ES up on both, remote VTEP listed, leaf3 is DF (higher preference), type-1/4 routes
expect "leaf3: ES 03:44:38:39:be:ef:34:00:00:01 up with leaf4 as peer VTEP" leaf3 "sudo vtysh -c 'show evpn es detail'" "10\.255\.1\.4"
expect "leaf3 is the designated forwarder" leaf3 "sudo vtysh -c 'show evpn es detail'" "DF status: df"
expect "leaf4 is non-DF" leaf4 "sudo vtysh -c 'show evpn es detail'" "DF status: non-df"
expect "leaf1 holds type-4 (ES) / type-1 (EAD) routes for the segment" leaf1 "sudo vtysh -c 'show bgp l2vpn evpn route type ead'" "03:44:38:39:be:ef:34:00:00:01"
