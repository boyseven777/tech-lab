# symptom: everything across the DCI pings, but large transfers between sites stall; inside each site jumbo frames are fine
# reveal: wan1 Ethernet2 (towards bgwB) MTU set to 1500 - the classic DCI MTU trap: the provider link is smaller than the fabric
apply()  { cfg wan1 <<<$'interface Ethernet2\n   mtu 1500'; }
revert() { cfg wan1 <<<$'interface Ethernet2\n   mtu 9214'; }
