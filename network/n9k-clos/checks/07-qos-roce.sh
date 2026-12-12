# desc: RoCE QoS (config + show only; N9Kv has no real queues): DSCP 26 -> qos-group 3 with no-drop (PFC), DSCP 48 CNP -> qos-group 7, policies attached
for l in leaf1 leaf3; do
  expect "$l: classifier maps DSCP 26 -> qos-group 3" "$l" "show policy-map type qos QOS-ROCE-IN" "set qos-group 3"
  expect "$l: classifier maps DSCP 48 (CNP) -> qos-group 7" "$l" "show policy-map type qos QOS-ROCE-IN" "set qos-group 7"
  expect "$l: network-qos makes qos-group 3 no-drop (PFC)" "$l" "show policy-map system type network-qos" "pause pfc-cos 3"
done
expect "leaf3: QOS-ROCE-IN applied on the host port Eth1/3" leaf3 "show running-config interface Ethernet1/3" "service-policy type qos input QOS-ROCE-IN"
