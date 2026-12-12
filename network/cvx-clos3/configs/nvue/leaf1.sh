nv set system hostname leaf1
nv set interface lo ip address 10.255.1.1/32
nv set interface swp1-2 type swp
nv set interface swp1-2 link mtu 9216
nv set router bgp autonomous-system 65101
nv set router bgp router-id 10.255.1.1
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set evpn enable on
nv set nve vxlan source address 10.255.1.1
nv set nve vxlan arp-nd-suppress on
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp1 bfd enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp neighbor swp2 bfd enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv set vrf RED evpn vni 50001
nv set vrf RED evpn enable on
nv set vrf RED router bgp autonomous-system 65101
nv set vrf RED router bgp router-id 10.255.1.1
nv set vrf RED router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf RED router bgp address-family ipv4-unicast route-export to-evpn enable on
nv set vrf BLUE evpn vni 50002
nv set vrf BLUE evpn enable on
nv set vrf BLUE router bgp autonomous-system 65101
nv set vrf BLUE router bgp router-id 10.255.1.1
nv set vrf BLUE router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf BLUE router bgp address-family ipv4-unicast route-export to-evpn enable on
nv set qos roce mode lossless
nv set bridge domain br_default vlan 10 vni 10010
nv set interface vlan10 ip vrf RED
nv set interface vlan10 ip address 10.10.10.251/24
nv set interface vlan10 ip vrr address 10.10.10.1/24
nv set interface vlan10 ip vrr mac-address 00:00:5e:00:01:01
nv set interface vlan10 ip vrr state up
nv set bridge domain br_default vlan 20 vni 10020
nv set interface vlan20 ip vrf RED
nv set interface vlan20 ip address 10.10.20.251/24
nv set interface vlan20 ip vrr address 10.10.20.1/24
nv set interface vlan20 ip vrr mac-address 00:00:5e:00:01:01
nv set interface vlan20 ip vrr state up
nv set bridge domain br_default vlan 30 vni 10030
nv set interface vlan30 ip vrf BLUE
nv set interface vlan30 ip address 10.20.30.251/24
nv set interface vlan30 ip vrr address 10.20.30.1/24
nv set interface vlan30 ip vrr mac-address 00:00:5e:00:01:01
nv set interface vlan30 ip vrr state up
nv set interface peerlink bond member swp3-4
nv set interface swp3-4 link mtu 9216
nv set mlag mac-address 44:38:39:BE:EF:12
nv set mlag backup 10.255.1.2
nv set mlag peer-ip linklocal
nv set mlag priority 1000
nv set mlag init-delay 30
nv set system global anycast-mac 44:38:39:FF:00:12
nv set nve vxlan mlag shared-address 10.255.2.12
nv set interface bond1 bond member swp5
nv set interface bond1 bond mlag id 1
nv set interface bond1 bridge domain br_default access 10
nv set interface swp6 bridge domain br_default access 20
