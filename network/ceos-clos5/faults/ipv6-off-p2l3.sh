# symptom: h23 on p2l3 is unreachable from the rest of the fabric, although p2l3's fabric links are up/up
# reveal: on p2l3 "ipv6 enable" was removed from Ethernet1-2 and "ip routing ipv6 interfaces" was removed globally - without it EOS cannot install IPv4 routes whose next hop is an IPv6 link-local (RFC 5549), so unnumbered BGP may look fine but nothing forwards
apply()  { cfg p2l3 <<<$'interface Ethernet1-2\n   no ipv6 enable\nno ip routing ipv6 interfaces'; }
revert() { cfg p2l3 <<<$'interface Ethernet1-2\n   ipv6 enable\nip routing ipv6 interfaces'; }
