# symptom: everything still works, but the DCI provider's table suddenly holds site-A leaf VTEPs and site links
# reveal: bgwA's outbound route-map towards dci1 removed - site-internal underlay routes leak into the provider network (VTEP hiding broken)
apply()  { cfg bgwA <<<$'router bgp 65013\n   no neighbor 10.100.0.1 route-map ONLY-OWN-LOOPBACKS out'; }
revert() { cfg bgwA <<<$'router bgp 65013\n   neighbor 10.100.0.1 route-map ONLY-OWN-LOOPBACKS out'; }
