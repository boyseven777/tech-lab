# symptom: h1 sees intermittent loss and duplicate/unstable MACs; leaf1 and leaf2 disagree about MLAG state
# reveal: MLAG peer-link (Ethernet3-4 on leaf2) shut - no separate peer-keepalive, so the pair loses its control channel (split-brain drill)
apply()  { cfg leaf2 <<<$'interface Ethernet3-4\n   shutdown'; }
revert() { cfg leaf2 <<<$'interface Ethernet3-4\n   no shutdown'; }
