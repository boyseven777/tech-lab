# desc: tenant RED across sites: VLAN 10 stretched (VNI 10010), site-local VLANs routed over L3VNI 50001
ping_ok "hA1 -> anycast GW 10.10.10.1" hA1 10.10.10.1
ping_ok "hA1 (site A) -> hB1 (site B), VLAN 10 bridged across the DCI" hA1 10.10.10.21
ping_ok "hA1 -> hB1 with 8900-byte DF payload" hA1 10.10.10.21 "-M do -s 8900"
ping_ok "hA2 (VLAN 20, site A) -> hB2 (VLAN 30, site B), routed in VRF RED" hA2 10.10.30.22
ping_ok "hB2 -> hA1, routed in VRF RED" hB2 10.10.10.11
