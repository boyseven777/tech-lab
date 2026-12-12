nv set system hostname s2sp1
nv set interface swp1-8 link mtu 9216
nv set interface lo ip address 10.255.2.101/32
nv set router bgp autonomous-system 65202
nv set router bgp router-id 10.255.2.101
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp1 bfd enable on
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp neighbor swp2 bfd enable on
nv set vrf default router bgp neighbor swp3 remote-as external
nv set vrf default router bgp neighbor swp3 bfd enable on
nv set vrf default router bgp neighbor swp4 remote-as external
nv set vrf default router bgp neighbor swp4 bfd enable on
nv set vrf default router bgp neighbor swp5 remote-as external
nv set vrf default router bgp neighbor swp5 bfd enable on
nv set vrf default router bgp neighbor swp6 remote-as external
nv set vrf default router bgp neighbor swp6 bfd enable on
nv set vrf default router bgp neighbor swp7 remote-as external
nv set vrf default router bgp neighbor swp7 bfd enable on
nv set vrf default router bgp neighbor swp8 remote-as external
nv set vrf default router bgp neighbor swp8 bfd enable on
nv set qos roce mode lossless
nv set router adaptive-routing enable on
