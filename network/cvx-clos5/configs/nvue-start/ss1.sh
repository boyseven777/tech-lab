nv set system hostname ss1
nv set interface lo ip address 10.255.0.1/32
nv set interface swp1-2 type swp
nv set interface swp1-2 link mtu 9216
nv set router bgp autonomous-system 65000
nv set router bgp router-id 10.255.0.1
nv set evpn enable on
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp1 bfd enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp neighbor swp2 bfd enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
