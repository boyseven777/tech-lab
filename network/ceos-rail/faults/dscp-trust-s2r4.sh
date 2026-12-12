# symptom: no connectivity problem at all - but the RoCE traffic class on SU2 rail 4 no longer follows the NIC's DSCP marking
# reveal: s2r4 Ethernet1-8 lost "qos trust dscp" - server markings are ignored (traffic lands in the port's default class), PFC/ECN would never see it as RoCE
apply()  { cfg s2r4 <<<$'interface Ethernet1-8\n   no qos trust dscp'; }
revert() { cfg s2r4 <<<$'interface Ethernet1-8\n   qos trust dscp'; }
