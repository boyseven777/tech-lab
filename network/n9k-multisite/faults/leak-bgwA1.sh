# symptom: everything works, but the DCI provider complains that site A advertises internal prefixes
# reveal: bgwA1 redistributes ALL connected routes into the DCI underlay (route-map ALL instead of BGW-LOOPBACKS) - its site links leak into the WAN
apply()  { cfg bgwA1 <<<$'router bgp 65011\n  address-family ipv4 unicast\n    redistribute direct route-map ALL'; }
revert() { cfg bgwA1 <<<$'router bgp 65011\n  address-family ipv4 unicast\n    redistribute direct route-map BGW-LOOPBACKS'; }
