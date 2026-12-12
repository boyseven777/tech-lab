# symptom: everything still pings, but leaf3 reaches the rest of the fabric over only one spine
# reveal: leaf3 BGP neighbor swp2 removed - unnumbered sessions are per interface, so one missing line silently halves the ECMP
apply()  { cfg leaf3 <<<$'nv unset vrf default router bgp neighbor swp2\nnv config apply -y'; }
revert() { cfg leaf3 <<<$'nv set vrf default router bgp neighbor swp2 remote-as external\nnv set vrf default router bgp neighbor swp2 bfd enable on\nnv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on\nnv config apply -y'; }
