#!/usr/bin/env python3
"""Generate ceos-clos3 reference solution configs (configs/solution/*.cfg).
Addressing plan (also in README.md):
  P2P /31 : spine1 Et<n> 10.0.1.<2(n-1)>, peer +1 ; spine2 10.0.2.x  (n = leaf1..4, border1..2)
  Lo0     : spines 10.255.0.<1|2> ; leaves/borders 10.255.1.<1..6>
  Lo1 VTEP: leaf1+leaf2 anycast 10.255.2.12 ; leaf3 .3 ; leaf4 .4 ; border1 .5 ; border2 .6
  ASN     : spines 65000 ; leaf1/2 65101 (MLAG pair) ; leaf3 65103 ; leaf4 65104 ; border1 65105 ; border2 65106
  Tenants : VRF RED L3VNI 50001 (VLAN10 10.10.10.0/24 VNI 10010, VLAN20 10.10.20.0/24 VNI 10020)
            VRF BLUE L3VNI 50002 (VLAN30 10.20.30.0/24 VNI 10030)
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "configs" / "solution"
SW = {  # name: (index on spine, lo0, vtep, asn, mgmt)
    "leaf1": (1, "10.255.1.1", "10.255.2.12", 65101, "172.20.10.21"),
    "leaf2": (2, "10.255.1.2", "10.255.2.12", 65101, "172.20.10.22"),
    "leaf3": (3, "10.255.1.3", "10.255.2.3", 65103, "172.20.10.23"),
    "leaf4": (4, "10.255.1.4", "10.255.2.4", 65104, "172.20.10.24"),
    "border1": (5, "10.255.1.5", "10.255.2.5", 65105, "172.20.10.31"),
    "border2": (6, "10.255.1.6", "10.255.2.6", 65106, "172.20.10.32"),
}
SPINES = {"spine1": (1, "10.255.0.1", "172.20.10.11"), "spine2": (2, "10.255.0.2", "172.20.10.12")}
VLANS = {10: ("RED", "10.10.10.1/24", 10010), 20: ("RED", "10.10.20.1/24", 10020), 30: ("BLUE", "10.20.30.1/24", 10030)}
VRFS = {"RED": 50001, "BLUE": 50002}


def p2p(spine: int, idx: int) -> tuple[str, str]:
    base = 2 * (idx - 1)
    return f"10.0.{spine}.{base}", f"10.0.{spine}.{base + 1}"


def header(name: str, mgmt: str, title: str = "REFERENCE SOLUTION", note: str = "(spoilers)") -> str:
    # Management lives in its own VRF so a fabric outage can never fall back to the mgmt default route
    return f"""! ceos-clos3 {title} - {name} {note}
no aaa root
username admin privilege 15 role network-admin secret admin
!
vrf instance MGMT
!
management api http-commands
   no shutdown
   !
   vrf MGMT
      no shutdown
!
management api gnmi
   transport grpc default
      vrf MGMT
!
management api netconf
   transport ssh default
      vrf MGMT
!
management ssh
   vrf MGMT
      no shutdown
!
service routing protocols model multi-agent
!
hostname {name}
!
spanning-tree mode mstp
!
interface Management0
   vrf MGMT
   ip address {mgmt}/24
!
ip route vrf MGMT 0.0.0.0/0 172.20.10.1
!
"""


BFD = """router bfd
   interval 300 min-rx 300 multiplier 3 default
!
"""


def start(name: str, mgmt: str) -> str:
    return header(name, mgmt, "start config", "(blank fabric: you build everything below management)") + "no ip routing\n!\nend\n"


def spine(name: str) -> str:
    s, lo0, mgmt = SPINES[name]
    c = header(name, mgmt) + BFD
    for leaf, (i, *_rest) in SW.items():
        mine, _ = p2p(s, i)
        c += f"interface Ethernet{i}\n   description {leaf}\n   mtu 9214\n   no switchport\n   ip address {mine}/31\n!\n"
    c += f"interface Loopback0\n   ip address {lo0}/32\n!\nip routing\n!\n"
    c += f"""router bgp 65000
   router-id {lo0}
   no bgp default ipv4-unicast
   maximum-paths 4 ecmp 4
   neighbor UNDERLAY peer group
   neighbor UNDERLAY bfd
   neighbor UNDERLAY send-community
   neighbor EVPN peer group
   neighbor EVPN update-source Loopback0
   neighbor EVPN ebgp-multihop 3
   neighbor EVPN next-hop-unchanged
   neighbor EVPN send-community extended
"""
    for leaf, (i, llo0, _v, asn, _m) in SW.items():
        _, peer = p2p(s, i)
        c += f"   neighbor {peer} peer group UNDERLAY\n   neighbor {peer} remote-as {asn}\n   neighbor {peer} description {leaf}\n"
        c += f"   neighbor {llo0} peer group EVPN\n   neighbor {llo0} remote-as {asn}\n   neighbor {llo0} description {leaf}-evpn\n"
    c += f"""   !
   address-family evpn
      neighbor EVPN activate
   !
   address-family ipv4
      neighbor UNDERLAY activate
      network {lo0}/32
!
end
"""
    return c


def vtep(name: str) -> str:
    i, lo0, vt, asn, mgmt = SW[name]
    is_leaf = name.startswith("leaf")
    c = header(name, mgmt) + BFD
    c += "".join(f"vrf instance {v}\n!\n" for v in VRFS)
    if is_leaf:
        c += "".join(f"vlan {v}\n   name {t}-{v}\n!\n" for v, (t, _g, _n) in VLANS.items())
    if name in ("leaf1", "leaf2"):
        me, peer = ("0", "1") if name == "leaf1" else ("1", "0")
        c += """no spanning-tree vlan-id 4093-4094
!
vlan 4093
   name MLAG-iBGP
   trunk group MLAGPEER
!
vlan 4094
   name MLAG-PEER
   trunk group MLAGPEER
!
interface Port-Channel10
   description MLAG-PEER-LINK
   switchport mode trunk
   switchport trunk group MLAGPEER
!
interface Ethernet3
   channel-group 10 mode active
!
interface Ethernet4
   channel-group 10 mode active
!
interface Port-Channel1
   description h1-LACP
   switchport access vlan 10
   mlag 1
!
interface Ethernet5
   description h1
   channel-group 1 mode active
!
interface Ethernet6
   description h2-active-backup
   switchport access vlan 20
!
"""
        if name == "leaf2":
            c += "interface Ethernet7\n   description h6\n   switchport access vlan 30\n!\n"
        c += f"""interface Vlan4094
   description MLAG-PEER
   mtu 9214
   no autostate
   ip address 10.254.0.{me}/31
!
interface Vlan4093
   description MLAG-iBGP
   mtu 9214
   ip address 10.254.1.{me}/31
!
mlag configuration
   domain-id LEAF12
   local-interface Vlan4094
   peer-address 10.254.0.{peer}
   peer-link Port-Channel10
!
"""
    if name in ("leaf3", "leaf4"):
        c += """interface Port-Channel1
   description h3-ESI-LAG
   switchport access vlan 10
   evpn ethernet-segment
      identifier 0000:0000:0000:0003:0004
      route-target import 00:00:00:00:03:04
   lacp system-id 0000.0000.0034
!
interface Ethernet5
   description h3
   channel-group 1 mode active
!
"""
        c += ("interface Ethernet6\n   description h5\n   switchport access vlan 20\n!\n" if name == "leaf3"
              else "interface Ethernet6\n   description h4\n   switchport access vlan 30\n!\n")
    if name == "border1":
        c += """interface Ethernet3
   description wan1
   mtu 9214
   no switchport
!
interface Ethernet3.100
   encapsulation dot1q vlan 100
   vrf RED
   ip address 10.100.1.0/31
!
interface Ethernet3.200
   encapsulation dot1q vlan 200
   vrf BLUE
   ip address 10.100.2.0/31
!
interface Ethernet4
   description fw1-inside-RED
   mtu 9000
   no switchport
   vrf RED
   ip address 10.200.1.0/31
!
interface Ethernet5
   description fw1-outside-BLUE
   mtu 9000
   no switchport
   vrf BLUE
   ip address 10.200.2.0/31
!
"""
    if name == "border2":
        c += """interface Ethernet3
   description wan1
   mtu 9214
   no switchport
!
interface Ethernet3.100
   encapsulation dot1q vlan 100
   vrf RED
   ip address 10.100.1.2/31
!
interface Ethernet3.200
   encapsulation dot1q vlan 200
   vrf BLUE
   ip address 10.100.2.2/31
!
"""
    for s in (1, 2):
        _, mine = p2p(s, i)
        c += f"interface Ethernet{s}\n   description spine{s}\n   mtu 9214\n   no switchport\n   ip address {mine}/31\n!\n"
    c += f"interface Loopback0\n   ip address {lo0}/32\n!\ninterface Loopback1\n   description VTEP\n   ip address {vt}/32\n!\n"
    if is_leaf:
        for v, (t, gw, _n) in VLANS.items():
            c += f"interface Vlan{v}\n   mtu 9000\n   vrf {t}\n   ip address virtual {gw}\n!\n"
    c += "interface Vxlan1\n   vxlan source-interface Loopback1\n   vxlan udp-port 4789\n"
    if name in ("leaf1", "leaf2"):
        c += "   vxlan virtual-router encapsulation mac-address mlag-system-id\n"
    if is_leaf:
        c += "".join(f"   vxlan vlan {v} vni {n}\n" for v, (_t, _g, n) in VLANS.items())
    c += "".join(f"   vxlan vrf {v} vni {n}\n" for v, n in VRFS.items())
    c += "!\nip virtual-router mac-address 00:1c:73:00:00:99\n!\nip routing\n"
    c += "".join(f"ip routing vrf {v}\n" for v in VRFS)
    if name == "border1":
        c += "!\nip route vrf RED 10.20.0.0/16 10.200.1.1 name via-fw1\nip route vrf BLUE 10.10.0.0/16 10.200.2.1 name via-fw1\n"
    c += f"""!
router bgp {asn}
   router-id {lo0}
   no bgp default ipv4-unicast
   maximum-paths 4 ecmp 4
   neighbor SPINES peer group
   neighbor SPINES remote-as 65000
   neighbor SPINES bfd
   neighbor SPINES send-community
   neighbor EVPN peer group
   neighbor EVPN remote-as 65000
   neighbor EVPN update-source Loopback0
   neighbor EVPN ebgp-multihop 3
   neighbor EVPN send-community extended
   neighbor 10.0.1.{2 * (i - 1)} peer group SPINES
   neighbor 10.0.2.{2 * (i - 1)} peer group SPINES
   neighbor 10.255.0.1 peer group EVPN
   neighbor 10.255.0.2 peer group EVPN
"""
    if name in ("leaf1", "leaf2"):
        peer = "10.254.1.1" if name == "leaf1" else "10.254.1.0"
        c += f"""   neighbor MLAG-IBGP peer group
   neighbor MLAG-IBGP remote-as {asn}
   neighbor MLAG-IBGP next-hop-self
   neighbor MLAG-IBGP send-community
   neighbor {peer} peer group MLAG-IBGP
"""
    if is_leaf:
        for v, (_t, _g, n) in VLANS.items():
            c += f"   !\n   vlan {v}\n      rd {lo0}:{n}\n      route-target both {n}:{n}\n      redistribute learned\n"
    c += "   !\n   address-family evpn\n      neighbor EVPN activate\n   !\n   address-family ipv4\n      neighbor SPINES activate\n"
    if name in ("leaf1", "leaf2"):
        c += "      neighbor MLAG-IBGP activate\n"
    c += f"      network {lo0}/32\n      network {vt}/32\n"
    for v, n in VRFS.items():
        c += f"   !\n   vrf {v}\n      rd {lo0}:{n}\n      route-target import evpn {n}:{n}\n      route-target export evpn {n}:{n}\n      redistribute connected\n"
        if name == "border1":
            c += "      redistribute static\n"
        if name.startswith("border"):
            wan = {"RED": ("10.100.1.1" if name == "border1" else "10.100.1.3"),
                   "BLUE": ("10.100.2.1" if name == "border1" else "10.100.2.3")}[v]
            c += f"      neighbor {wan} remote-as 65500\n      neighbor {wan} description wan1-{v}\n      address-family ipv4\n         neighbor {wan} activate\n"
    c += "!\nend\n"
    return c


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in SPINES:
        (OUT / f"{n}.cfg").write_text(spine(n), encoding="ascii", newline="\n")
    for n in SW:
        (OUT / f"{n}.cfg").write_text(vtep(n), encoding="ascii", newline="\n")
    START = OUT.parent / "start"
    START.mkdir(exist_ok=True)
    for n, (_s, _lo, mgmt) in SPINES.items():
        (START / f"{n}.cfg").write_text(start(n, mgmt), encoding="ascii", newline="\n")
    for n, (*_r, mgmt) in SW.items():
        (START / f"{n}.cfg").write_text(start(n, mgmt), encoding="ascii", newline="\n")
    print("wrote", sorted(p.name for p in OUT.glob("*.cfg")))
