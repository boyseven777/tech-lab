# symptom: everything still works, but wan1's routing table suddenly holds site-A leaf VTEPs - and a leaf in site B could now tunnel straight to them
# reveal: bgwA's outbound route-map towards the WAN removed - site-internal underlay routes leak into the provider network (Multi-Site VTEP hiding broken)
apply()  { cfg bgwA <<<$'router bgp 65013\n   no neighbor 10.0.100.1 route-map ONLY-OWN-LOOPBACKS out\n   no neighbor SPINE route-map ONLY-OWN-LOOPBACKS out'; }
revert() { cfg bgwA <<<$'router bgp 65013\n   neighbor 10.0.100.1 route-map ONLY-OWN-LOOPBACKS out\n   neighbor SPINE route-map ONLY-OWN-LOOPBACKS out'; }
