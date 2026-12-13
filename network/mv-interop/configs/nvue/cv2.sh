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
nv set nve vxlan source address 10.255.1.6
nv set nve vxlan arp-nd-suppress on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor 10.255.0.1 remote-as 65000
nv set vrf default router bgp neighbor 10.255.0.1 type numbered
nv set vrf default router bgp neighbor 10.255.0.1 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.0.1 update-source lo
nv set vrf default router bgp neighbor 10.255.0.1 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.0.1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor 10.255.0.2 remote-as 65000
nv set vrf default router bgp neighbor 10.255.0.2 type numbered
nv set vrf default router bgp neighbor 10.255.0.2 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.0.2 update-source lo
nv set vrf default router bgp neighbor 10.255.0.2 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.0.2 address-family l2vpn-evpn enable on
nv set vrf RED evpn vni 50001
nv set vrf RED evpn enable on
nv set vrf RED router bgp autonomous-system 65106
nv set vrf RED router bgp router-id 10.255.1.6
nv set vrf RED router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf RED router bgp address-family ipv4-unicast route-export to-evpn enable on
nv set vrf RED router bgp route-import from-evpn route-target 50001:50001
nv set vrf RED router bgp route-export to-evpn route-target 50001:50001
nv set bridge domain br_default vlan 10 vni 10010
nv set evpn vni 10010 route-target import 10010:10010
nv set evpn vni 10010 route-target export 10010:10010
nv set interface vlan10 ip vrf RED
nv set interface vlan10 ip address 10.10.10.242/24
nv set interface vlan10 ip vrr address 10.10.10.1/24
nv set interface vlan10 ip vrr mac-address 00:1c:73:00:00:99
nv set interface vlan10 ip vrr state up
nv set bridge domain br_default vlan 20 vni 10020
nv set evpn vni 10020 route-target import 10020:10020
nv set evpn vni 10020 route-target export 10020:10020
nv set interface vlan20 ip vrf RED
nv set interface vlan20 ip address 10.10.20.242/24
nv set interface vlan20 ip vrr address 10.10.20.1/24
nv set interface vlan20 ip vrr mac-address 00:1c:73:00:00:99
nv set interface vlan20 ip vrr state up
