# symptom: everything works inside each pod, but VLAN 10 between pods and all inter-pod routing fail; every BGP session is up
# reveal: l2vpn-evpn was disabled on every neighbor of both super-spines - EVPN routes stop at the pod spines, so the pods never learn each other's VTEPs, MACs or IP routes
apply()  { for s in ss1 ss2; do cfg $s <<<$'for i in 1 2 3 4; do nv set vrf default router bgp neighbor swp$i address-family l2vpn-evpn enable off; done\nnv config apply -y'; done; }
revert() { for s in ss1 ss2; do cfg $s <<<$'for i in 1 2 3 4; do nv set vrf default router bgp neighbor swp$i address-family l2vpn-evpn enable on; done\nnv config apply -y'; done; }
