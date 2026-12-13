# symptom: hosts behind the Cumulus pair see a different gateway MAC than everyone else; a host moving between pairs would black-hole
# reveal: cv1/cv2 VRR MAC for VLAN 10 is 00:1c:73:00:00:98 - the anycast gateway is no longer one MAC fabric-wide
apply()  { for n in cv1 cv2; do cfg $n <<<$'nv set interface vlan10 ip vrr mac-address 00:1c:73:00:00:98\nnv config apply -y'; done; }
revert() { for n in cv1 cv2; do cfg $n <<<$'nv set interface vlan10 ip vrr mac-address 00:1c:73:00:00:99\nnv config apply -y'; done; }
