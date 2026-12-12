# symptom: RED hosts can no longer reach BLUE hosts (h1 -> h4), while each tenant still reaches the WAN
# reveal: border1 static route "vrf RED 10.20.0.0/16 via fw1" removed - RED has no path into the firewall any more
apply()  { cfg border1 <<<'no ip route vrf RED 10.20.0.0/16 10.200.1.1'; }
revert() { cfg border1 <<<'ip route vrf RED 10.20.0.0/16 10.200.1.1 name via-fw1'; }
