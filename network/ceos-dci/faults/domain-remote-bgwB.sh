# symptom: the BGW-to-BGW EVPN session is Established, but nothing crosses between the sites any more (stretched or routed)
# reveal: bgwB lost "neighbor EVPN-REMOTE domain remote" - it treats bgwA as part of its local domain and stops re-originating between domains
apply()  { cfg bgwB <<<$'router bgp 65023\n   address-family evpn\n      no neighbor EVPN-REMOTE domain remote'; }
revert() { cfg bgwB <<<$'router bgp 65023\n   address-family evpn\n      neighbor EVPN-REMOTE domain remote'; }
