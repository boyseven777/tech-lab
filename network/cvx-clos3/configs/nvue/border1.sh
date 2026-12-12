nv set system hostname border1
nv set interface lo ip address 10.255.1.5/32
nv set interface swp1-2 type swp
nv set interface swp1-2 link mtu 9216
nv set router bgp autonomous-system 65105
nv set router bgp router-id 10.255.1.5
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set evpn enable on
nv set nve vxlan source address 10.255.1.5
nv set nve vxlan arp-nd-suppress on
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp1 bfd enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp neighbor swp2 bfd enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv set vrf RED evpn vni 50001
nv set vrf RED evpn enable on
nv set vrf RED router bgp autonomous-system 65105
nv set vrf RED router bgp router-id 10.255.1.5
nv set vrf RED router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf RED router bgp address-family ipv4-unicast route-export to-evpn enable on
nv set vrf BLUE evpn vni 50002
nv set vrf BLUE evpn enable on
nv set vrf BLUE router bgp autonomous-system 65105
nv set vrf BLUE router bgp router-id 10.255.1.5
nv set vrf BLUE router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf BLUE router bgp address-family ipv4-unicast route-export to-evpn enable on
nv set interface swp3.100 type sub
nv set interface swp3.100 base-interface swp3
nv set interface swp3.100 vlan 100
nv set interface swp3.100 ip address 10.100.1.0/31
nv set interface swp3.100 ip vrf RED
nv set vrf RED router bgp neighbor 10.100.1.1 remote-as 65500
nv set vrf RED router bgp neighbor 10.100.1.1 type numbered
nv set interface swp3.200 type sub
nv set interface swp3.200 base-interface swp3
nv set interface swp3.200 vlan 200
nv set interface swp3.200 ip address 10.100.2.0/31
nv set interface swp3.200 ip vrf BLUE
nv set vrf BLUE router bgp neighbor 10.100.2.1 remote-as 65500
nv set vrf BLUE router bgp neighbor 10.100.2.1 type numbered
