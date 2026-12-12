# symptom: h4 cannot reach anything - not its gateway, not h6 in its own subnet; leaf4's uplinks and BGP look healthy
# reveal: leaf4 Ethernet6 (h4) moved to access VLAN 31 - a VLAN with no SVI, no VNI and no other members
apply()  { cfg leaf4 <<<$'interface Ethernet6\n   switchport access vlan 31'; }
revert() { cfg leaf4 <<<$'interface Ethernet6\n   switchport access vlan 30'; }
