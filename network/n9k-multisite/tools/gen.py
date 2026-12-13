#!/usr/bin/env python3
"""Generate n9k-multisite: Cisco NX-OS VXLAN EVPN Multi-Site with anycast border gateways (N9Kv-lite 10.6.4.M).

Site X in (A=10, B=20), AS 650X1 (site A 65011, site B 65021):
  spineX   Lo0 10.255.X.1    OSPF + iBGP EVPN route reflector; Eth1/1 leafX1, Eth1/2 bgwX1, Eth1/3 bgwX2
  leafX1   Lo0 10.255.X.11   VTEP Lo1 10.254.X.11; Eth1/1 spine, Eth1/2 hX1 (VLAN 10), Eth1/3 hX2 (site VLAN)
  bgwX1/2  Lo0 10.255.X.21/.22  VTEP Lo1 10.254.X.21/.22, shared Multi-Site VIP Lo100 10.254.X.100 (anycast BGW,
           site-id = site AS); Eth1/1 spine (fabric-tracking), Eth1/2 dci1 (dci-tracking)
  Site P2P spineX Eth1/i <-> peer Eth1/1: 10.0.X.(2(i-1))/31 (spine even)
dci1 (FRR, AS 65100) eth1..4 -> bgwA1, bgwA2, bgwB1, bgwB2: 10.100.0.(2(n-1))/31 (dci1 odd), carries only BGW loopbacks
BUM: ingress replication (BGP) inside each site and across the DCI (multisite ingress-replication).
EVPN across sites: eBGP multihop between every BGW of A and every BGW of B (peer-type fabric-external,
rewrite-evpn-rt-asn). VRF RED L3VNI 50001: VLAN 10 10.10.10.0/24 VNI 10010 stretched; VLAN 20 10.10.20.0/24
VNI 10020 site A only; VLAN 30 10.10.30.0/24 VNI 10030 site B only.
"""
import shutil
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402  (write / copy_host_script / host_node are vendor neutral)

LAB, NET = "n9k-multisite", "172.20.19"
IMG = "vrnetlab/cisco_n9kv:9300-lite-10.6.4.M"
# Without a saved boot variable a reloaded N9Kv stops at "loader >" (LAB-QUIRKS N6)
BOOT = "boot nxos bootflash:/nxos64-cs-lite.10.6.4.M.bin\n"
FEATURES = """feature bgp
feature ospf
feature interface-vlan
feature vn-segment-vlan-based
feature nv overlay
nv overlay evpn
feature fabric forwarding
"""
SITES = {"A": 10, "B": 20}
SITE_VLAN = {"A": 20, "B": 30}
VLANS = {10: ("10.10.10.1/24", 10010), 20: ("10.10.20.1/24", 10020), 30: ("10.10.30.1/24", 10030)}
DCI_PORT = {"bgwA1": 1, "bgwA2": 2, "bgwB1": 3, "bgwB2": 4}
HOSTS = {"hA1": ("A", 10, "10.10.10.11/24", 2), "hA2": ("A", 20, "10.10.20.12/24", 3),
         "hB1": ("B", 10, "10.10.10.21/24", 2), "hB2": ("B", 30, "10.10.30.22/24", 3)}


def asn(site): return 65001 + SITES[site]


def node(site, role):
    x = SITES[site]
    return {"spine": dict(lo0=f"10.255.{x}.1", idx=0, mgmt=x + 1),
            "leaf1": dict(lo0=f"10.255.{x}.11", vtep=f"10.254.{x}.11", idx=1, mgmt=x + 2),
            "bgw1": dict(lo0=f"10.255.{x}.21", vtep=f"10.254.{x}.21", idx=2, mgmt=x + 3),
            "bgw2": dict(lo0=f"10.255.{x}.22", vtep=f"10.254.{x}.22", idx=3, mgmt=x + 4)}[role]


def p2p(site, i):
    x = SITES[site]
    return f"10.0.{x}.{2 * (i - 1)}", f"10.0.{x}.{2 * (i - 1) + 1}"


def dci_p2p(bgw):
    n = DCI_PORT[bgw]
    return f"10.100.0.{2 * (n - 1)}", f"10.100.0.{2 * (n - 1) + 1}"  # (bgw, dci1)


def ul_if(name, ip, desc, extra=""):
    return (f"interface {name}\n  description {desc}\n  no switchport\n  mtu 9216\n  ip address {ip}/31\n"
            f"  ip ospf network point-to-point\n  ip router ospf UNDERLAY area 0.0.0.0\n{extra}  no shutdown\n!\n")


def lo(name, ip, desc=""):
    d = f"  description {desc}\n" if desc else ""
    return f"interface {name}\n{d}  ip address {ip}/32\n  ip router ospf UNDERLAY area 0.0.0.0\n!\n"


def spine(site):
    d = node(site, "spine"); a = asn(site)
    c = f"hostname spine{site}\n" + BOOT + FEATURES + "!\n"
    c += f"router ospf UNDERLAY\n  router-id {d['lo0']}\n!\n"
    for i, role in ((1, "leaf1"), (2, "bgw1"), (3, "bgw2")):
        c += ul_if(f"Ethernet1/{i}", p2p(site, i)[0], f"{role.replace('1', site + '1').replace('2', site + '2')}")
    c += lo("loopback0", d["lo0"])
    c += (f"router bgp {a}\n  router-id {d['lo0']}\n  template peer SITE-VTEPS\n    remote-as {a}\n    update-source loopback0\n"
          "    address-family l2vpn evpn\n      send-community\n      send-community extended\n      route-reflector-client\n")
    for role in ("leaf1", "bgw1", "bgw2"):
        c += f"  neighbor {node(site, role)['lo0']}\n    inherit peer SITE-VTEPS\n"
    return c + "!\n"


def vtep_common(site, role, name, vlans):
    """Site-member part of a VTEP: underlay, loopbacks, iBGP EVPN to the RR."""
    d = node(site, role)
    c = f"router ospf UNDERLAY\n  router-id {d['lo0']}\n!\n"
    c += ul_if("Ethernet1/1", p2p(site, d["idx"])[1], f"spine{site}",
               "  evpn multisite fabric-tracking\n" if role.startswith("bgw") and vlans else "")
    c += lo("loopback0", d["lo0"]) + lo("loopback1", d["vtep"], "VTEP")
    return c


def evpn_tenant(vlans, bgw=False):
    c = "fabric forwarding anycast-gateway-mac 0000.2222.3333\n"
    c += "vlan 3001\n  name L3VNI-RED\n  vn-segment 50001\n!\n"
    c += "vrf context RED\n  vni 50001\n  rd auto\n  address-family ipv4 unicast\n    route-target both auto\n    route-target both auto evpn\n!\n"
    c += "".join(f"vlan {v}\n  name RED-{v}\n  vn-segment {VLANS[v][1]}\n!\n" for v in vlans)
    c += "interface Vlan3001\n  no shutdown\n  vrf member RED\n  ip forward\n  mtu 9216\n!\n"
    if not bgw:
        c += "".join(f"interface Vlan{v}\n  no shutdown\n  vrf member RED\n  ip address {VLANS[v][0]}\n  mtu 9000\n"
                     "  fabric forwarding mode anycast-gateway\n!\n" for v in vlans)
    return c


def nve(vlans, vip=None):
    c = "interface nve1\n  no shutdown\n  host-reachability protocol bgp\n  source-interface loopback1\n"
    if vip:
        c += "  multisite border-gateway interface loopback100\n"
    for v in vlans:
        c += f"  member vni {VLANS[v][1]}\n" + ("    multisite ingress-replication\n" if vip else "") + "    ingress-replication protocol bgp\n"
    c += "  member vni 50001 associate-vrf\n" + ("    multisite ingress-replication\n" if vip else "") + "!\n"
    return c


def evpn_vnis(vlans):
    return "evpn\n" + "".join(f"  vni {VLANS[v][1]} l2\n    rd auto\n    route-target import auto\n    route-target export auto\n" for v in vlans)


def leaf(site):
    d = node(site, "leaf1"); a = asn(site); vl = [10, SITE_VLAN[site]]
    c = f"hostname leaf{site}1\n" + BOOT + FEATURES + "!\n" + vtep_common(site, "leaf1", f"leaf{site}1", vl)
    c += evpn_tenant(vl)
    for (h, (s, v, _ip, port)) in HOSTS.items():
        if s == site:
            c += f"interface Ethernet1/{port}\n  description {h}\n  switchport\n  switchport access vlan {v}\n  mtu 9216\n  no shutdown\n!\n"
    c += nve(vl)
    c += (f"router bgp {a}\n  router-id {d['lo0']}\n  neighbor {node(site, 'spine')['lo0']}\n    remote-as {a}\n    update-source loopback0\n"
          "    address-family l2vpn evpn\n      send-community\n      send-community extended\n"
          "  vrf RED\n    address-family ipv4 unicast\n      advertise l2vpn evpn\n      redistribute direct route-map ALL\n")
    c += evpn_vnis(vl) + "route-map ALL permit 10\n!\n"
    return c


def bgw(site, k, full=True):
    role = f"bgw{k}"; name = f"bgw{site}{k}"; d = node(site, role); a = asn(site); x = SITES[site]
    other = "B" if site == "A" else "A"
    me, dci = dci_p2p(name)
    vl = [10] if full else []
    c = f"hostname {name}\n" + BOOT + FEATURES + "!\n"
    if full:
        c += f"evpn multisite border-gateway {a}\n  delay-restore time 30\n!\n"
    c += vtep_common(site, role, name, vl)
    if not full:
        c += f"interface Ethernet1/2\n  description dci1\n  no switchport\n  mtu 9216\n  no shutdown\n!\n"
        c += (f"router bgp {a}\n  router-id {d['lo0']}\n  neighbor {node(site, 'spine')['lo0']}\n    remote-as {a}\n    update-source loopback0\n"
              "    address-family l2vpn evpn\n      send-community\n      send-community extended\n")
        return c
    c += (f"interface Ethernet1/2\n  description dci1\n  no switchport\n  mtu 9216\n  ip address {me}/31\n"
          "  evpn multisite dci-tracking\n  no shutdown\n!\n")
    c += lo("loopback100", f"10.254.{x}.100", "Multi-Site VIP (anycast BGW)")
    c += evpn_tenant(vl, bgw=True) + nve(vl, vip=True)
    c += (f"ip prefix-list BGW-LOOPBACKS seq 10 permit {d['lo0']}/32\nip prefix-list BGW-LOOPBACKS seq 20 permit {d['vtep']}/32\n"
          f"ip prefix-list BGW-LOOPBACKS seq 30 permit 10.254.{x}.100/32\n"
          "route-map BGW-LOOPBACKS permit 10\n  match ip address prefix-list BGW-LOOPBACKS\n!\nroute-map ALL permit 10\n!\n")
    c += (f"router bgp {a}\n  router-id {d['lo0']}\n  address-family ipv4 unicast\n    redistribute direct route-map BGW-LOOPBACKS\n"
          f"  neighbor {node(site, 'spine')['lo0']}\n    remote-as {a}\n    update-source loopback0\n"
          "    address-family l2vpn evpn\n      send-community\n      send-community extended\n"
          f"  neighbor {dci}\n    remote-as 65100\n    description dci1\n    address-family ipv4 unicast\n")
    for kk in (1, 2):
        ob = node(other, f"bgw{kk}")
        c += (f"  neighbor {ob['lo0']}\n    remote-as {asn(other)}\n    description bgw{other}{kk}\n    update-source loopback0\n"
              "    ebgp-multihop 5\n    peer-type fabric-external\n    address-family l2vpn evpn\n"
              "      send-community\n      send-community extended\n      rewrite-evpn-rt-asn\n")
    c += "  vrf RED\n    address-family ipv4 unicast\n      advertise l2vpn evpn\n"
    c += evpn_vnis(vl)
    return c


DCI_FRR_HEAD = """! dci1 - DCI core (FRR, AS 65100), pre-configured provider: carries only the BGWs' loopbacks between the sites
frr defaults datacenter
hostname dci1
log stdout informational
service integrated-vtysh-config
!
router bgp 65100
 no bgp ebgp-requires-policy
 bgp bestpath as-path multipath-relax
"""


def dci_frr():
    c = DCI_FRR_HEAD
    for b in DCI_PORT:
        site = b[3]
        c += f" neighbor {dci_p2p(b)[0]} remote-as {asn(site)}\n neighbor {dci_p2p(b)[0]} description {b}\n"
    return c + " address-family ipv4 unicast\n  maximum-paths 4\n exit-address-family\nexit\n"


def dci_net():
    c = "#!/bin/sh\nset -e\n"
    for b, n in DCI_PORT.items():
        c += f"ip link set eth{n} mtu 9216 up; ip addr add {dci_p2p(b)[1]}/31 dev eth{n}\n"
    return c


NODES = {}
for s in SITES:
    NODES[f"spine{s}"] = node(s, "spine")["mgmt"]; NODES[f"leaf{s}1"] = node(s, "leaf1")["mgmt"]
    NODES[f"bgw{s}1"] = node(s, "bgw1")["mgmt"]; NODES[f"bgw{s}2"] = node(s, "bgw2")["mgmt"]


def topology():
    t = f"""# {LAB} - GENERATED by tools/gen.py, edit the generator instead
# Cisco NX-OS EVPN Multi-Site: two sites (spine RR, leaf, 2 anycast BGWs each) joined by a DCI core (FRR)
name: {LAB}
mgmt:
  network: mgmt-{LAB}
  ipv4-subnet: {NET}.0/24
topology:
  kinds:
    cisco_n9kv:
      image: "{IMG}"
      env: {{ QEMU_MEMORY: "8192" }}
    linux:
      image: "labhost:latest"
  nodes:
"""
    for n, o in NODES.items():
        t += f"    {n}: {{ kind: cisco_n9kv, mgmt-ipv4: {NET}.{o}, startup-config: cfg/{n}.cfg }}\n"
    t += (f"    dci1:\n      kind: linux\n      image: \"quay.io/frrouting/frr:10.2.1\"\n      mgmt-ipv4: {NET}.41\n"
          "      binds:\n        - hosts/dci1/daemons:/etc/frr/daemons\n        - hosts/dci1/frr.conf:/etc/frr/frr.conf\n"
          "        - hosts/dci1/net.sh:/net.sh:ro\n      exec: [ \"sh /net.sh\" ]\n")
    for i, (h, (s, v, ip, _port)) in enumerate(HOSTS.items(), start=51):
        t += ceos.host_node(h, f"{NET}.{i}", f"single 0 {ip} {VLANS[v][0].split('/')[0]}")
    t += "  links:\n"
    for s in SITES:
        for i, n in ((1, f"leaf{s}1"), (2, f"bgw{s}1"), (3, f"bgw{s}2")):
            t += f'    - endpoints: ["spine{s}:eth{i}", "{n}:eth1"]\n'
    for b, n in DCI_PORT.items():
        t += f'    - endpoints: ["{b}:eth2", "dci1:eth{n}"]\n'
    for h, (s, _v, _ip, port) in HOSTS.items():
        t += f'    - endpoints: ["{h}:eth1", "leaf{s}1:eth{port}"]\n'
    return t


if __name__ == "__main__":
    sol, st = LAB_DIR / "configs" / "solution", LAB_DIR / "configs" / "start"
    for s in SITES:
        ceos.write(sol / f"spine{s}.cfg", spine(s)); ceos.write(sol / f"leaf{s}1.cfg", leaf(s))
        # Scaffolding (advanced lab): both site fabrics pre-built; BGWs start as plain site members
        ceos.write(st / f"spine{s}.cfg", spine(s)); ceos.write(st / f"leaf{s}1.cfg", leaf(s))
        for k in (1, 2):
            ceos.write(sol / f"bgw{s}{k}.cfg", bgw(s, k)); ceos.write(st / f"bgw{s}{k}.cfg", bgw(s, k, full=False))
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "hosts" / "dci1" / "frr.conf", dci_frr())
    ceos.write(LAB_DIR / "hosts" / "dci1" / "net.sh", dci_net())
    shutil.copyfile(LAB_DIR.parent / "n9k-clos" / "hosts" / "wan1" / "daemons", LAB_DIR / "hosts" / "dci1" / "daemons")
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=cisco\nRAM_GB=72\nDESC="NX-OS EVPN Multi-Site: 2 sites, anycast BGWs, DCI core, ingress replication, VTEP hiding"\nREADY_TIMEOUT=1200\n')
    print("generated", LAB, len(NODES), "N9Kv")
