# symptom: everything forwards, but both vPC peers complain about the keepalive; a peer-link failure now would cause split-brain
# reveal: leaf2's peer-keepalive points at 10.199.0.9 instead of leaf1's 10.199.0.0 - the peers can't tell "peer dead" from "peer-link dead"
apply()  { cfg leaf2 <<<$'vpc domain 10\n  peer-keepalive destination 10.199.0.9 source 10.199.0.1 vrf KEEPALIVE'; }
revert() { cfg leaf2 <<<$'vpc domain 10\n  peer-keepalive destination 10.199.0.0 source 10.199.0.1 vrf KEEPALIVE'; }
