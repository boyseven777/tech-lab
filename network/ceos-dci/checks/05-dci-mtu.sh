# desc: jumbo frames survive the DCI: VXLAN re-encapsulated at both gateways
ping_ok "hA1 -> hB1 with 8900-byte DF payload across both gateways" hA1 10.10.10.21 "-M do -s 8900"
