# symptom: VLAN 10 works inside each pod but every inter-pod flow fails; all EVPN sessions are Established and prefixes are exchanged
# reveal: "neighbor EVPN send-community extended" was removed on both super-spines - EVPN routes cross them without route targets (or the encapsulation community), so leaves in other pods import nothing
apply()  { for s in ss1 ss2; do cfg $s <<<$'router bgp 65000\n   no neighbor EVPN send-community extended'; done; }
revert() { for s in ss1 ss2; do cfg $s <<<$'router bgp 65000\n   neighbor EVPN send-community extended'; done; }
