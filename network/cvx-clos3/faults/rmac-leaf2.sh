# symptom: RED hosts behind leaf1/leaf2 reach each other and their gateway, but about half of their routed flows to other VTEPs (WAN, other leaves) die
# reveal: leaf2 lost "system global anycast-mac" - the MLAG pair now advertises two different router MACs behind the one shared VTEP 10.255.2.12
apply()  { cfg leaf2 <<<$'nv unset system global anycast-mac\nnv config apply -y'; }
revert() { cfg leaf2 <<<$'nv set system global anycast-mac 44:38:39:FF:00:12\nnv config apply -y'; }
