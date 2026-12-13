nv set system hostname cv2
nv set interface lo ip address 10.255.1.6/32
nv set interface swp1-2 type swp
nv set interface swp1-2 link mtu 9216
nv set router bgp autonomous-system 65106
nv set router bgp router-id 10.255.1.6
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set interface swp1 ip address 10.0.1.11/31
nv set vrf default router bgp neighbor 10.0.1.10 remote-as 65000
nv set vrf default router bgp neighbor 10.0.1.10 type numbered
nv set vrf default router bgp neighbor 10.0.1.10 bfd enable on
nv set interface swp2 ip address 10.0.2.11/31
nv set vrf default router bgp neighbor 10.0.2.10 remote-as 65000
nv set vrf default router bgp neighbor 10.0.2.10 type numbered
nv set vrf default router bgp neighbor 10.0.2.10 bfd enable on
nv set evpn enable on
nv set evpn multihoming enable on
nv set evpn multihoming startup-delay 30
nv set interface bond1 bond member swp5
nv set interface bond1 evpn multihoming segment local-id 1
nv set interface bond1 evpn multihoming segment mac-address 44:38:39:BE:EF:56
nv set interface bond1 evpn multihoming segment df-preference 40000
nv set interface swp1-2 evpn multihoming uplink on
nv set interface bond1 bridge domain br_default access 10
nv set bridge domain br_default vlan 10
nv set bridge domain br_default vlan 20
