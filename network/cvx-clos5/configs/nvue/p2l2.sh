nv set system hostname p2l2
nv set interface lo ip address 10.255.2.2/32
nv set interface swp1-2 type swp
nv set interface swp1-2 link mtu 9216
nv set router bgp autonomous-system 65202
nv set router bgp router-id 10.255.2.2
nv set evpn enable on
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp1 bfd enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp neighbor swp2 bfd enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv set nve vxlan source address 10.255.2.2
nv set nve vxlan arp-nd-suppress on
nv set vrf RED evpn vni 50001
nv set vrf RED evpn enable on
nv set vrf RED router bgp autonomous-system 65202
nv set vrf RED router bgp router-id 10.255.2.2
nv set vrf RED router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf RED router bgp address-family ipv4-unicast route-export to-evpn enable on
nv set qos roce mode lossless
nv set bridge domain br_default vlan 10 vni 10010
nv set interface vlan10 ip vrf RED
nv set interface vlan10 ip address 10.10.10.252/24
nv set interface vlan10 ip vrr address 10.10.10.1/24
nv set interface vlan10 ip vrr mac-address 00:00:5e:00:01:01
nv set interface vlan10 ip vrr state up
nv set bridge domain br_default vlan 210 vni 10210
nv set interface vlan210 ip vrf RED
nv set interface vlan210 ip address 10.12.0.252/24
nv set interface vlan210 ip vrr address 10.12.0.1/24
nv set interface vlan210 ip vrr mac-address 00:00:5e:00:01:01
nv set interface vlan210 ip vrr state up
nv set interface swp3 type swp
nv set interface swp3 link mtu 9216
nv set interface swp3 bridge domain br_default access 210
