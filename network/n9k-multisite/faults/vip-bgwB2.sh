# symptom: cross-site traffic mostly works, but site B's BGWs disagree about who they are; some flows through bgwB2 fail
# reveal: bgwB2's Multi-Site VIP (loopback100) is 10.254.20.101 instead of the shared 10.254.20.100 - the anycast BGW pair is split
apply()  { cfg bgwB2 <<<$'interface loopback100\n  ip address 10.254.20.101/32'; }
revert() { cfg bgwB2 <<<$'interface loopback100\n  ip address 10.254.20.100/32'; }
