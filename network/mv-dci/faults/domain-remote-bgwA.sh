# symptom: the gateway-to-gateway EVPN session is Established, but nothing crosses between the sites any more
# reveal: bgwA lost "neighbor EVPN-REMOTE domain remote" - it treats the Cisco BGW as part of its local domain and stops re-originating between domains
apply()  { cfg bgwA <<<$'router bgp 65013\n   address-family evpn\n      no neighbor EVPN-REMOTE domain remote'; }
revert() { cfg bgwA <<<$'router bgp 65013\n   address-family evpn\n      neighbor EVPN-REMOTE domain remote'; }
