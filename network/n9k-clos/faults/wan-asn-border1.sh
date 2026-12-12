# symptom: tenant RED lost its internet (198.51.100.0/24) and its default route; BLUE is fine
# reveal: border1's VRF RED neighbor 10.100.1.1 has remote-as 65501 instead of 65500 - the eBGP session to wan1 never establishes
apply()  { cfg border1 <<<$'router bgp 65000\n  vrf RED\n    neighbor 10.100.1.1\n      remote-as 65501'; }
revert() { cfg border1 <<<$'router bgp 65000\n  vrf RED\n    neighbor 10.100.1.1\n      remote-as 65500'; }
