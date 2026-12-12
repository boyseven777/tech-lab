# symptom: everything still pings, but leaf4 now reaches the other VTEPs over only one path and spine1 logs a BGP notification
# reveal: spine1 neighbor 10.0.1.7 (leaf4) remote-as set to 65105 instead of 65104 - session stuck in OpenConfirm/Idle with "bad peer AS"
apply()  { cfg spine1 <<<$'router bgp 65000\n   neighbor 10.0.1.7 remote-as 65105'; }
revert() { cfg spine1 <<<$'router bgp 65000\n   neighbor 10.0.1.7 remote-as 65104'; }
