nv set system hostname s1r1
nv set interface swp1-6 link mtu 9216
nv set interface swp1-4 bridge domain br_default access 10
nv set interface vlan10 ip address 10.1.1.254/24
nv set interface lo ip address 10.255.1.1/32
nv set router bgp autonomous-system 65211
nv set router bgp router-id 10.255.1.1
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp neighbor swp5 remote-as external
nv set vrf default router bgp neighbor swp5 bfd enable on
nv set vrf default router bgp neighbor swp6 remote-as external
nv set vrf default router bgp neighbor swp6 bfd enable on
nv set qos roce mode lossless
nv set router adaptive-routing enable on
