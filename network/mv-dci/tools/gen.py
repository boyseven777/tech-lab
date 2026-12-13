#!/usr/bin/env python3
"""Generate mv-dci: a multi-vendor DCI - an Arista cEOS EVPN site and a Cisco NX-OS (N9Kv) EVPN site joined over
an IP WAN by EVPN gateways of different vendors (Arista RFC 9014 domain gateway <-> Cisco Multi-Site BGW).

Site A (Arista cEOS, eBGP underlay + eBGP EVPN, as ceos-dci):
  spineA AS 65010 Lo0 10.255.10.1   Et1 leafA1, Et2 bgwA          P2P 10.0.10.{0,2}/31 (spine even)
  leafA1 AS 65011 Lo0 10.255.10.11  VTEP Lo1 10.254.10.11  Et2 hA1 (VLAN 10), Et3 hA2 (VLAN 20)
  bgwA   AS 65013 Lo0 10.255.10.13  VTEP Lo1 10.254.10.13  Et2 dci1 10.100.0.0/31
Site B (Cisco N9Kv, OSPF underlay + iBGP EVPN AS 65021, spine RR, as n9k-multisite):
  spineB Lo0 10.255.20.1   Eth1/1 leafB1, Eth1/2 bgwB             P2P 10.0.20.{0,2}/31 (spine even)
  leafB1 Lo0 10.255.20.11  VTEP lo1 10.254.20.11  Eth1/2 hB1 (VLAN 10), Eth1/3 hB2 (VLAN 30)
  bgwB   Lo0 10.255.20.21  VTEP lo1 10.254.20.21, Multi-Site VIP lo100 10.254.20.100  Eth1/2 dci1 10.100.0.2/31
dci1 (FRR, AS 65100, pre-configured provider) carries only the gateways' loopbacks.
EVPN between the sites: eBGP multihop bgwA Lo0 <-> bgwB Lo0. Both vendors' auto route-targets differ, so every
VNI uses explicit RTs VNI:VNI and both sites share one anycast-gateway MAC 00:1c:73:00:00:99.
Tenant VRF RED L3VNI 50001: VLAN 10 10.10.10.0/24 VNI 10010 stretched; VLAN 20 10.10.20.0/24 VNI 10020 site A
only; VLAN 30 10.10.30.0/24 VNI 10030 site B only.
Scaffolding (advanced lab): both site fabrics and dci1 come pre-built; both gateways start as plain site
members - the hands-on work is the cross-vendor gateway pair.
"""
import shutil
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402

LAB, NET, GW = "mv-dci", "172.20.21", "172.20.21.1"
CEOS_IMG, N9K_IMG = "ceos:4.37.0F", "vrnetlab/cisco_n9kv:9300-lite-10.6.4.M"
N9K_BOOT = "boot nxos bootflash:/nxos64-cs-lite.10.6.4.M.bin\n"  # LAB-QUIRKS N6
GWMAC_EOS, GWMAC_NX = "00:1c:73:00:00:99", "001c.7300.0099"
VLANS = {10: ("10.10.10.1/24", 10010), 20: ("10.10.20.1/24", 10020), 30: ("10.10.30.1/24", 10030)}
L3VNI = 50001
HOSTS = {"hA1": ("leafA1", 10, "10.10.10.11/24", 2, 51), "hA2": ("leafA1", 20, "10.10.20.12/24", 3, 52),
         "hB1": ("leafB1", 10, "10.10.10.21/24", 2, 53), "hB2": ("leafB1", 30, "10.10.30.22/24", 3, 54)}

# site A (cEOS)
A = {"spineA": dict(asn=65010, lo0="10.255.10.1", mgmt=11),
     "leafA1": dict(asn=65011, lo0="10.255.10.11", vtep="10.254.10.11", idx=1, mgmt=12),
     "bgwA": dict(asn=65013, lo0="10.255.10.13", vtep="10.254.10.13", idx=2, mgmt=13)}
# site B (N9Kv), one AS
B_ASN = 65021
B = {"spineB": dict(lo0="10.255.20.1", mgmt=21),
     "leafB1": dict(lo0="10.255.20.11", vtep="10.254.20.11", idx=1, mgmt=22),
     "bgwB": dict(lo0="10.255.20.21", vtep="10.254.20.21", idx=2, mgmt=23)}
VIP_B = "10.254.20.100"
DCI = {"bgwA": ("10.100.0.0", "10.100.0.1", 1), "bgwB": ("10.100.0.2", "10.100.0.3", 2)}  # (gw, dci1, dci1 port)


def p2p(x, idx):
    return f"10.0.{x}.{2 * (idx - 1)}", f"10.0.{x}.{2 * (idx - 1) + 1}"  # (spine, peer)


# ---------------------------------------------------------------- site A: Arista cEOS
def hdr(n, *note):
    return ceos.header(LAB, n, f"{NET}.{A[n]['mgmt']}", GW, *note) + ceos.BFD


def spine_a():
    n = "spineA"; d = A[n]
    c = hdr(n)
    for pn in ("leafA1", "bgwA"):
        c += f"interface Ethernet{A[pn]['idx']}\n   description {pn}\n   mtu 9214\n   no switchport\n   ip address {p2p(10, A[pn]['idx'])[0]}/31\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\nip routing\n!\n"
    c += f"""router bgp {d['asn']}
   router-id {d['lo0']}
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
    for pn in ("leafA1", "bgwA"):
        pd = A[pn]; peer = p2p(10, pd["idx"])[1]
        c += (f"   neighbor {peer} peer group UNDERLAY\n   neighbor {peer} remote-as {pd['asn']}\n   neighbor {peer} description {pn}\n"
              f"   neighbor {pd['lo0']} peer group EVPN\n   neighbor {pd['lo0']} remote-as {pd['asn']}\n   neighbor {pd['lo0']} description {pn}-evpn\n")
    c += f"   !\n   address-family evpn\n      neighbor EVPN activate\n   !\n   address-family ipv4\n      neighbor UNDERLAY activate\n      network {d['lo0']}/32\n!\nend\n"
    return c


def eos_bgp_site(d):
    sp = A["spineA"]
    return f"""router bgp {d['asn']}
   router-id {d['lo0']}
   no bgp default ipv4-unicast
   maximum-paths 4 ecmp 4
   neighbor SPINE peer group
   neighbor SPINE remote-as {sp['asn']}
   neighbor SPINE bfd
   neighbor SPINE send-community
   neighbor EVPN peer group
   neighbor EVPN remote-as {sp['asn']}
   neighbor EVPN update-source Loopback0
   neighbor EVPN ebgp-multihop 3
   neighbor EVPN send-community extended
   neighbor {p2p(10, d['idx'])[0]} peer group SPINE
   neighbor {sp['lo0']} peer group EVPN
"""


def leaf_a():
    n = "leafA1"; d = A[n]; vl = [10, 20]
    c = hdr(n) + "vrf instance RED\n!\n" + "".join(f"vlan {v}\n   name RED-{v}\n!\n" for v in vl)
    c += f"interface Ethernet1\n   description spineA\n   mtu 9214\n   no switchport\n   ip address {p2p(10, 1)[1]}/31\n!\n"
    for h, (sw, v, _ip, port, _m) in HOSTS.items():
        if sw == n:
            c += f"interface Ethernet{port}\n   description {h}\n   switchport access vlan {v}\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\ninterface Loopback1\n   description VTEP\n   ip address {d['vtep']}/32\n!\n"
    c += "".join(f"interface Vlan{v}\n   mtu 9000\n   vrf RED\n   ip address virtual {VLANS[v][0]}\n!\n" for v in vl)
    c += "interface Vxlan1\n   vxlan source-interface Loopback1\n   vxlan udp-port 4789\n"
    c += "".join(f"   vxlan vlan {v} vni {VLANS[v][1]}\n" for v in vl)
    c += f"   vxlan vrf RED vni {L3VNI}\n!\nip virtual-router mac-address {GWMAC_EOS}\n!\nip routing\nip routing vrf RED\n!\n"
    c += eos_bgp_site(d)
    for v in vl:
        vni = VLANS[v][1]
        c += f"   !\n   vlan {v}\n      rd {d['lo0']}:{vni}\n      route-target both {vni}:{vni}\n      redistribute learned\n"
    c += "   !\n   address-family evpn\n      neighbor EVPN activate\n   !\n   address-family ipv4\n      neighbor SPINE activate\n"
    c += f"      network {d['lo0']}/32\n      network {d['vtep']}/32\n"
    c += f"   !\n   vrf RED\n      rd {d['lo0']}:{L3VNI}\n      route-target import evpn {L3VNI}:{L3VNI}\n      route-target export evpn {L3VNI}:{L3VNI}\n      redistribute connected\n!\nend\n"
    return c


def bgw_a(full=True):
    n = "bgwA"; d = A[n]; me, wan, _p = DCI[n]
    if not full:
        c = hdr(n, "start config", "(pre-configured: site member only - you build the gateway)")
    else:
        c = hdr(n) + "vrf instance RED\n!\nvlan 10\n   name RED-10\n!\n"
    c += f"interface Ethernet1\n   description spineA\n   mtu 9214\n   no switchport\n   ip address {p2p(10, d['idx'])[1]}/31\n!\n"
    if full:
        c += f"interface Ethernet2\n   description dci1\n   mtu 9214\n   no switchport\n   ip address {me}/31\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\ninterface Loopback1\n   description VTEP\n   ip address {d['vtep']}/32\n!\n"
    if not full:
        c += "ip routing\n!\n" + eos_bgp_site(d)
        c += (f"   !\n   address-family evpn\n      neighbor EVPN activate\n   !\n   address-family ipv4\n      neighbor SPINE activate\n"
              f"      network {d['lo0']}/32\n      network {d['vtep']}/32\n!\nend\n")
        return c
    # The gateway needs VLAN 10's SVI in VRF RED: without it EOS re-originates MAC-IP routes as L2 only (no
    # L3VNI label / RT / router MAC), and the Cisco site never installs host routes for site-A hosts (LAB-QUIRKS A19)
    c += "interface Vlan10\n   mtu 9000\n   vrf RED\n   ip address virtual 10.10.10.1/24\n!\n"
    c += f"interface Vxlan1\n   vxlan source-interface Loopback1\n   vxlan udp-port 4789\n   vxlan vlan 10 vni 10010\n   vxlan vrf RED vni {L3VNI}\n!\n"
    c += f"ip virtual-router mac-address {GWMAC_EOS}\n!\nip routing\nip routing vrf RED\n!\n"
    c += f"""ip prefix-list OWN-LOOPBACKS seq 10 permit {d['lo0']}/32
ip prefix-list OWN-LOOPBACKS seq 20 permit {d['vtep']}/32
!
route-map ONLY-OWN-LOOPBACKS permit 10
   match ip address prefix-list OWN-LOOPBACKS
!
"""
    c += eos_bgp_site(d)
    c += f"""   ! --- DCI underlay: the WAN carries only this gateway's loopbacks; site routes stay inside the site
   neighbor SPINE route-map ONLY-OWN-LOOPBACKS out
   neighbor {wan} remote-as 65100
   neighbor {wan} description dci1
   neighbor {wan} bfd
   neighbor {wan} route-map ONLY-OWN-LOOPBACKS out
   ! --- remote EVPN domain: site B's Cisco Multi-Site BGW, multihop across the WAN
   neighbor EVPN-REMOTE peer group
   neighbor EVPN-REMOTE remote-as {B_ASN}
   neighbor EVPN-REMOTE update-source Loopback0
   neighbor EVPN-REMOTE ebgp-multihop 5
   neighbor EVPN-REMOTE send-community extended
   neighbor {B['bgwB']['lo0']} peer group EVPN-REMOTE
   neighbor {B['bgwB']['lo0']} description bgwB-evpn
   !
   vlan 10
      rd {d['lo0']}:10010
      route-target both 10010:10010
      redistribute learned
      rd evpn domain remote {d['lo0']}:10010
      route-target import export evpn domain remote 10010:10010
   !
   address-family evpn
      neighbor EVPN activate
      neighbor EVPN-REMOTE activate
      neighbor EVPN-REMOTE domain remote
      neighbor default next-hop-self received-evpn-routes route-type ip-prefix inter-domain
      domain identifier {d['asn']}:1
      domain identifier {B_ASN}:2 remote
   !
   address-family ipv4
      neighbor SPINE activate
      neighbor {wan} activate
      network {d['lo0']}/32
      network {d['vtep']}/32
   !
   vrf RED
      rd {d['lo0']}:{L3VNI}
      route-target import evpn {L3VNI}:{L3VNI}
      route-target export evpn {L3VNI}:{L3VNI}
      rd evpn domain remote {d['lo0']}:{L3VNI}
      route-target import export evpn domain remote {L3VNI}:{L3VNI}
!
end
"""
    return c


# ---------------------------------------------------------------- site B: Cisco N9Kv
FEATURES = """feature bgp
feature ospf
feature interface-vlan
feature vn-segment-vlan-based
feature nv overlay
nv overlay evpn
feature fabric forwarding
"""


def ul_if(name, ip, desc, extra=""):
    return (f"interface {name}\n  description {desc}\n  no switchport\n  mtu 9216\n  ip address {ip}/31\n"
            f"  ip ospf network point-to-point\n  ip router ospf UNDERLAY area 0.0.0.0\n{extra}  no shutdown\n!\n")


def lo(name, ip, desc=""):
    dd = f"  description {desc}\n" if desc else ""
    return f"interface {name}\n{dd}  ip address {ip}/32\n  ip router ospf UNDERLAY area 0.0.0.0\n!\n"


def nx_head(n):
    return f"hostname {n}\n" + N9K_BOOT + FEATURES + "!\n" + f"router ospf UNDERLAY\n  router-id {B[n]['lo0']}\n!\n"


def spine_b():
    d = B["spineB"]
    c = nx_head("spineB")
    for pn in ("leafB1", "bgwB"):
        c += ul_if(f"Ethernet1/{B[pn]['idx']}", p2p(20, B[pn]["idx"])[0], pn)
    c += lo("loopback0", d["lo0"])
    c += (f"router bgp {B_ASN}\n  router-id {d['lo0']}\n  template peer SITE-VTEPS\n    remote-as {B_ASN}\n    update-source loopback0\n"
          "    address-family l2vpn evpn\n      send-community\n      send-community extended\n      route-reflector-client\n")
    for pn in ("leafB1", "bgwB"):
        c += f"  neighbor {B[pn]['lo0']}\n    inherit peer SITE-VTEPS\n"
    return c + "!\n"


def nx_tenant(vlans, svi=True):
    c = f"fabric forwarding anycast-gateway-mac {GWMAC_NX}\n"
    c += f"vlan 3001\n  name L3VNI-RED\n  vn-segment {L3VNI}\n!\n"
    c += (f"vrf context RED\n  vni {L3VNI}\n  rd auto\n  address-family ipv4 unicast\n"
          f"    route-target both {L3VNI}:{L3VNI}\n    route-target both {L3VNI}:{L3VNI} evpn\n!\n")
    c += "".join(f"vlan {v}\n  name RED-{v}\n  vn-segment {VLANS[v][1]}\n!\n" for v in vlans)
    c += "interface Vlan3001\n  no shutdown\n  vrf member RED\n  ip forward\n  mtu 9216\n!\n"
    if svi:
        c += "".join(f"interface Vlan{v}\n  no shutdown\n  vrf member RED\n  ip address {VLANS[v][0]}\n  mtu 9000\n"
                     "  fabric forwarding mode anycast-gateway\n!\n" for v in vlans)
    return c


def nx_nve(vlans, vip=False):
    c = "interface nve1\n  no shutdown\n  host-reachability protocol bgp\n  source-interface loopback1\n"
    if vip:
        c += "  multisite border-gateway interface loopback100\n"
    for v in vlans:
        c += f"  member vni {VLANS[v][1]}\n" + ("    multisite ingress-replication\n" if vip else "") + "    ingress-replication protocol bgp\n"
    return c + f"  member vni {L3VNI} associate-vrf\n!\n"


def nx_evpn(vlans):  # explicit RTs: NX-OS auto RTs are ASN:VNI, which the Arista site does not use
    return "evpn\n" + "".join(f"  vni {VLANS[v][1]} l2\n    rd auto\n    route-target import {VLANS[v][1]}:{VLANS[v][1]}\n"
                              f"    route-target export {VLANS[v][1]}:{VLANS[v][1]}\n" for v in vlans)


def nx_rr_neighbor():
    return (f"  neighbor {B['spineB']['lo0']}\n    remote-as {B_ASN}\n    update-source loopback0\n"
            "    address-family l2vpn evpn\n      send-community\n      send-community extended\n")


def leaf_b():
    n = "leafB1"; d = B[n]; vl = [10, 30]
    c = nx_head(n) + ul_if("Ethernet1/1", p2p(20, 1)[1], "spineB")
    c += lo("loopback0", d["lo0"]) + lo("loopback1", d["vtep"], "VTEP")
    c += nx_tenant(vl)
    for h, (sw, v, _ip, port, _m) in HOSTS.items():
        if sw == n:
            c += f"interface Ethernet1/{port}\n  description {h}\n  switchport\n  switchport access vlan {v}\n  mtu 9216\n  no shutdown\n!\n"
    c += nx_nve(vl)
    c += (f"router bgp {B_ASN}\n  router-id {d['lo0']}\n" + nx_rr_neighbor() +
          "  vrf RED\n    address-family ipv4 unicast\n      advertise l2vpn evpn\n      redistribute direct route-map ALL\n")
    return c + nx_evpn(vl) + "route-map ALL permit 10\n!\n"


def bgw_b(full=True):
    n = "bgwB"; d = B[n]; me, dci, _p = DCI[n]; ra = A["bgwA"]
    c = f"hostname {n}\n" + N9K_BOOT + FEATURES + "!\n"
    if full:
        c += f"evpn multisite border-gateway {B_ASN}\n  delay-restore time 30\n!\n"
    c += f"router ospf UNDERLAY\n  router-id {d['lo0']}\n!\n"
    c += ul_if("Ethernet1/1", p2p(20, d["idx"])[1], "spineB", "  evpn multisite fabric-tracking\n" if full else "")
    c += lo("loopback0", d["lo0"]) + lo("loopback1", d["vtep"], "VTEP")
    if not full:
        c += "interface Ethernet1/2\n  description dci1\n  no switchport\n  mtu 9216\n  no shutdown\n!\n"
        return c + f"router bgp {B_ASN}\n  router-id {d['lo0']}\n" + nx_rr_neighbor()
    c += (f"interface Ethernet1/2\n  description dci1\n  no switchport\n  mtu 9216\n  ip address {me}/31\n"
          "  evpn multisite dci-tracking\n  no shutdown\n!\n")
    c += lo("loopback100", VIP_B, "Multi-Site VIP")
    c += nx_tenant([10], svi=False) + nx_nve([10], vip=True)
    c += (f"ip prefix-list BGW-LOOPBACKS seq 10 permit {d['lo0']}/32\nip prefix-list BGW-LOOPBACKS seq 20 permit {d['vtep']}/32\n"
          f"ip prefix-list BGW-LOOPBACKS seq 30 permit {VIP_B}/32\n"
          "route-map BGW-LOOPBACKS permit 10\n  match ip address prefix-list BGW-LOOPBACKS\n!\n")
    c += (f"router bgp {B_ASN}\n  router-id {d['lo0']}\n  address-family ipv4 unicast\n    redistribute direct route-map BGW-LOOPBACKS\n"
          + nx_rr_neighbor() +
          f"  neighbor {dci}\n    remote-as 65100\n    description dci1\n    address-family ipv4 unicast\n"
          f"  neighbor {ra['lo0']}\n    remote-as {ra['asn']}\n    description bgwA (Arista domain gateway)\n    update-source loopback0\n"
          "    ebgp-multihop 5\n    peer-type fabric-external\n    address-family l2vpn evpn\n"
          "      send-community\n      send-community extended\n"
          "  vrf RED\n    address-family ipv4 unicast\n      advertise l2vpn evpn\n")
    return c + nx_evpn([10])


# ---------------------------------------------------------------- dci1 (FRR provider)
def dci_frr():
    c = """! dci1 - DCI provider (FRR, AS 65100), pre-configured: carries only the gateways' loopbacks between the sites
frr defaults datacenter
hostname dci1
log stdout informational
service integrated-vtysh-config
!
router bgp 65100
 no bgp ebgp-requires-policy
"""
    c += f" neighbor {DCI['bgwA'][0]} remote-as {A['bgwA']['asn']}\n neighbor {DCI['bgwA'][0]} description bgwA\n"
    c += f" neighbor {DCI['bgwB'][0]} remote-as {B_ASN}\n neighbor {DCI['bgwB'][0]} description bgwB\n"
    return c + " address-family ipv4 unicast\n exit-address-family\nexit\n"


def dci_net():
    return "#!/bin/sh\nset -e\n" + "".join(f"ip link set eth{p} mtu 9216 up; ip addr add {ip}/31 dev eth{p}\n" for _g, ip, p in DCI.values())


def topology():
    t = f"""# {LAB} - GENERATED by tools/gen.py, edit the generator instead
# Multi-vendor DCI: Arista cEOS EVPN site A + Cisco N9Kv EVPN site B, joined by dci1 (FRR) through
# an Arista RFC 9014 domain gateway and a Cisco Multi-Site border gateway
name: {LAB}
mgmt:
  network: mgmt-{LAB}
  ipv4-subnet: {NET}.0/24
topology:
  kinds:
    arista_ceos:
      image: "{CEOS_IMG}"
      env: {{ CLAB_MGMT_VRF: MGMT }}
    cisco_n9kv:
      image: "{N9K_IMG}"
      env: {{ QEMU_MEMORY: "8192" }}
    linux:
      image: "labhost:latest"
  nodes:
"""
    for n, d in A.items():
        t += f"    {n}: {{ kind: arista_ceos, mgmt-ipv4: {NET}.{d['mgmt']}, startup-config: cfg/{n}.cfg }}\n"
    for n, d in B.items():
        t += f"    {n}: {{ kind: cisco_n9kv, mgmt-ipv4: {NET}.{d['mgmt']}, startup-config: cfg/{n}.cfg }}\n"
    t += (f"    dci1:\n      kind: linux\n      image: \"quay.io/frrouting/frr:10.2.1\"\n      mgmt-ipv4: {NET}.41\n"
          "      binds:\n        - hosts/dci1/daemons:/etc/frr/daemons\n        - hosts/dci1/frr.conf:/etc/frr/frr.conf\n"
          "        - hosts/dci1/net.sh:/net.sh:ro\n      exec: [ \"sh /net.sh\" ]\n")
    for h, (_sw, v, ip, _port, m) in HOSTS.items():
        t += ceos.host_node(h, f"{NET}.{m}", f"single {v} {ip} {VLANS[v][0].split('/')[0]}")
    t += "  links:\n"
    t += '    - endpoints: ["spineA:eth1", "leafA1:eth1"]\n    - endpoints: ["spineA:eth2", "bgwA:eth1"]\n'
    t += '    - endpoints: ["spineB:eth1", "leafB1:eth1"]\n    - endpoints: ["spineB:eth2", "bgwB:eth1"]\n'
    for g, (_me, _ip, p) in DCI.items():
        t += f'    - endpoints: ["{g}:eth2", "dci1:eth{p}"]\n'
    for h, (sw, _v, _ip, port, _m) in HOSTS.items():
        t += f'    - endpoints: ["{h}:eth1", "{sw}:eth{port}"]\n'
    return t


if __name__ == "__main__":
    sol, st = LAB_DIR / "configs" / "solution", LAB_DIR / "configs" / "start"
    ceos.write(sol / "spineA.cfg", spine_a()); ceos.write(sol / "leafA1.cfg", leaf_a()); ceos.write(sol / "bgwA.cfg", bgw_a())
    ceos.write(sol / "spineB.cfg", spine_b()); ceos.write(sol / "leafB1.cfg", leaf_b()); ceos.write(sol / "bgwB.cfg", bgw_b())
    # Scaffolding (advanced lab): both site fabrics pre-built, the gateways start as plain site members
    ceos.write(st / "spineA.cfg", ceos.prebuilt(spine_a(), "site A fabric"))
    ceos.write(st / "leafA1.cfg", ceos.prebuilt(leaf_a(), "site A fabric"))
    ceos.write(st / "bgwA.cfg", bgw_a(full=False))
    ceos.write(st / "spineB.cfg", spine_b()); ceos.write(st / "leafB1.cfg", leaf_b()); ceos.write(st / "bgwB.cfg", bgw_b(full=False))
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "hosts" / "dci1" / "frr.conf", dci_frr())
    ceos.write(LAB_DIR / "hosts" / "dci1" / "net.sh", dci_net())
    shutil.copyfile(LAB_DIR.parent / "n9k-clos" / "hosts" / "wan1" / "daemons", LAB_DIR / "hosts" / "dci1" / "daemons")
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=multi\nRAM_GB=34\nDESC="Multi-vendor DCI: Arista RFC 9014 domain gateway <-> Cisco Multi-Site BGW over an IP WAN"\nREADY_TIMEOUT=1200\n')
    print("generated", LAB, len(A) + len(B), "switches")
