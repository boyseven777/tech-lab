# symptom: everything works, but SU1-to-SU2 throughput through s1sp1 drops
# reveal: s1sp1 BGP neighbours swp5-6 (to ss1, ss2) removed - that SU spine now has 2 instead of 4 super-spine paths
apply()  { cfg s1sp1 <<<$'nv unset vrf default router bgp neighbor swp5\nnv unset vrf default router bgp neighbor swp6\nnv config apply -y'; }
revert() { cfg s1sp1 <<<$'nv set vrf default router bgp neighbor swp5 remote-as external\nnv set vrf default router bgp neighbor swp5 bfd enable on\nnv set vrf default router bgp neighbor swp6 remote-as external\nnv set vrf default router bgp neighbor swp6 bfd enable on\nnv config apply -y'; }
