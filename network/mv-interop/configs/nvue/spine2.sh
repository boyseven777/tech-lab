nv set system hostname spine2
nv set interface lo ip address 10.255.0.2/32
nv set interface swp1-6 type swp
nv set interface swp1-6 link mtu 9216
nv set router bgp autonomous-system 65000
nv set router bgp router-id 10.255.0.2
nv set evpn enable on
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set interface swp1 ip address 10.0.2.0/31
nv set vrf default router bgp neighbor 10.0.2.1 remote-as 65101
nv set vrf default router bgp neighbor 10.0.2.1 type numbered
nv set vrf default router bgp neighbor 10.0.2.1 bfd enable on
nv set vrf default router bgp neighbor 10.255.1.1 remote-as 65101
nv set vrf default router bgp neighbor 10.255.1.1 type numbered
nv set vrf default router bgp neighbor 10.255.1.1 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.1.1 update-source lo
nv set vrf default router bgp neighbor 10.255.1.1 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.1.1 address-family l2vpn-evpn enable on
nv set interface swp2 ip address 10.0.2.2/31
nv set vrf default router bgp neighbor 10.0.2.3 remote-as 65102
nv set vrf default router bgp neighbor 10.0.2.3 type numbered
nv set vrf default router bgp neighbor 10.0.2.3 bfd enable on
nv set vrf default router bgp neighbor 10.255.1.2 remote-as 65102
nv set vrf default router bgp neighbor 10.255.1.2 type numbered
nv set vrf default router bgp neighbor 10.255.1.2 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.1.2 update-source lo
nv set vrf default router bgp neighbor 10.255.1.2 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.1.2 address-family l2vpn-evpn enable on
nv set interface swp3 ip address 10.0.2.4/31
nv set vrf default router bgp neighbor 10.0.2.5 remote-as 65103
nv set vrf default router bgp neighbor 10.0.2.5 type numbered
nv set vrf default router bgp neighbor 10.0.2.5 bfd enable on
nv set vrf default router bgp neighbor 10.255.1.3 remote-as 65103
nv set vrf default router bgp neighbor 10.255.1.3 type numbered
nv set vrf default router bgp neighbor 10.255.1.3 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.1.3 update-source lo
nv set vrf default router bgp neighbor 10.255.1.3 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.1.3 address-family l2vpn-evpn enable on
nv set interface swp4 ip address 10.0.2.6/31
nv set vrf default router bgp neighbor 10.0.2.7 remote-as 65104
nv set vrf default router bgp neighbor 10.0.2.7 type numbered
nv set vrf default router bgp neighbor 10.0.2.7 bfd enable on
nv set vrf default router bgp neighbor 10.255.1.4 remote-as 65104
nv set vrf default router bgp neighbor 10.255.1.4 type numbered
nv set vrf default router bgp neighbor 10.255.1.4 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.1.4 update-source lo
nv set vrf default router bgp neighbor 10.255.1.4 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.1.4 address-family l2vpn-evpn enable on
nv set interface swp5 ip address 10.0.2.8/31
nv set vrf default router bgp neighbor 10.0.2.9 remote-as 65105
nv set vrf default router bgp neighbor 10.0.2.9 type numbered
nv set vrf default router bgp neighbor 10.0.2.9 bfd enable on
nv set vrf default router bgp neighbor 10.255.1.5 remote-as 65105
nv set vrf default router bgp neighbor 10.255.1.5 type numbered
nv set vrf default router bgp neighbor 10.255.1.5 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.1.5 update-source lo
nv set vrf default router bgp neighbor 10.255.1.5 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.1.5 address-family l2vpn-evpn enable on
nv set interface swp6 ip address 10.0.2.10/31
nv set vrf default router bgp neighbor 10.0.2.11 remote-as 65106
nv set vrf default router bgp neighbor 10.0.2.11 type numbered
nv set vrf default router bgp neighbor 10.0.2.11 bfd enable on
nv set vrf default router bgp neighbor 10.255.1.6 remote-as 65106
nv set vrf default router bgp neighbor 10.255.1.6 type numbered
nv set vrf default router bgp neighbor 10.255.1.6 multihop-ttl 3
nv set vrf default router bgp neighbor 10.255.1.6 update-source lo
nv set vrf default router bgp neighbor 10.255.1.6 address-family ipv4-unicast enable off
nv set vrf default router bgp neighbor 10.255.1.6 address-family l2vpn-evpn enable on
