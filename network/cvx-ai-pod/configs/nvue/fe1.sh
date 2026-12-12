nv set system hostname fe1
nv set interface swp1-6 link mtu 9216
nv set interface swp1-4 bridge domain br_default access 20
nv set interface vlan20 ip address 172.31.1.254/24
nv set interface lo ip address 10.255.9.1/32
nv set router bgp autonomous-system 65291
nv set router bgp router-id 10.255.9.1
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp neighbor swp5 remote-as external
nv set vrf default router bgp neighbor swp5 bfd enable on
nv set vrf default router bgp neighbor swp6 remote-as external
nv set vrf default router bgp neighbor swp6 bfd enable on
