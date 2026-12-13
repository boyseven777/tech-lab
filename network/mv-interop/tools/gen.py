#!/usr/bin/env python3
"""Generate mv-interop: one EVPN-VXLAN fabric built from three vendors.

  spine1  Arista cEOS     AS 65000  Lo 10.255.0.1   Et1-6  -> ce1, ce2, nx1, nx2, cv1, cv2
  spine2  Cumulus VX      AS 65000  Lo 10.255.0.2   swp1-6 -> same order
  ce1/ce2 Arista MLAG pair        AS 65101/65102  Lo0 10.255.1.1/.2  shared VTEP Lo1 10.254.1.12   uplinks Et1/Et2
  nx1/nx2 NX-OS vPC pair (N9Kv)   AS 65103/65104  Lo0 10.255.1.3/.4  VTEP lo1 10.254.2.3/.4 + anycast 10.254.2.12
  cv1/cv2 Cumulus EVPN-MH pair    AS 65105/65106  Lo  10.255.1.5/.6  (VTEP = lo)  ES on bond1
  Underlay: numbered eBGP, spine s port i <-> leaf uplink s: 10.0.s.(2(i-1))/31 (spine even)
  Overlay:  eBGP EVPN multihop leaf Lo0 <-> both spine loopbacks; ingress replication (type-3) everywhere
  Tenant:   VRF RED L3VNI 50001, VLAN 10 10.10.10.0/24 VNI 10010, VLAN 20 10.10.20.0/24 VNI 10020,
            anycast gateway .1 with ONE virtual MAC on all vendors (00:1c:73:00:00:99), explicit RTs VNI:VNI
            (auto-RTs differ by vendor and ASN - the interop lesson)
  Hosts:    hce (LACP ce1+ce2), hnx (LACP nx1+nx2), hcv (LACP cv1+cv2) VLAN 10; h20 on ce1 VLAN 20
Scaffolding (advanced lab): start configs pre-build the underlay, loopbacks, pair redundancy (MLAG / vPC /
EVPN-MH ES), host ports and VLANs; the learner builds the cross-vendor overlay. Spines start complete.
"""
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402

LAB, NET, GW = "mv-interop", "172.20.20", "172.20.20.1"
CEOS_IMG, N9K_IMG, CVX_IMG = "ceos:4.37.0F", "vrnetlab/cisco_n9kv:9300-lite-10.6.4.M", "vrnetlab/nvidia_cumulus-vx:5.12.1"
N9K_BOOT = "boot nxos bootflash:/nxos64-cs-lite.10.6.4.M.bin\n"  # LAB-QUIRKS N6
LEAVES = {  # name: (index on spines, asn, lo0, vendor, mgmt)
    "ce1": (1, 65101, "10.255.1.1", "ceos", 21), "ce2": (2, 65102, "10.255.1.2", "ceos", 22),
    "nx1": (3, 65103, "10.255.1.3", "n9k", 23), "nx2": (4, 65104, "10.255.1.4", "n9k", 24),
    "cv1": (5, 65105, "10.255.1.5", "cvx", 25), "cv2": (6, 65106, "10.255.1.6", "cvx", 26),
}
VLANS = {10: ("10.10.10", 10010), 20: ("10.10.20", 10020)}
GWMAC = "00:1c:73:00:00:99"
HOSTS = {  # name: (mode, ip, gw, mgmt, [(switch, port)])
    "hce": ("lacp", "10.10.10.11/24", "10.10.10.1", 51, [("ce1", "eth5"), ("ce2", "eth5")]),
    "hnx": ("lacp", "10.10.10.12/24", "10.10.10.1", 52, [("nx1", "eth5"), ("nx2", "eth5")]),
    "hcv": ("lacp", "10.10.10.13/24", "10.10.10.1", 53, [("cv1", "swp5"), ("cv2", "swp5")]),
    "h20": ("single", "10.10.20.14/24", "10.10.20.1", 54, [("ce1", "eth6")]),
}


def p2p(s, i):
    return f"10.0.{s}.{2 * (i - 1)}", f"10.0.{s}.{2 * (i - 1) + 1}"


# ---------------------------------------------------------------- spines (start complete)
def spine1():
    c = ceos.header(LAB, "spine1", f"{NET}.11", GW) + ceos.BFD
    for n, (i, *_r) in LEAVES.items():
        c += f"interface Ethernet{i}\n   description {n}\n   mtu 9214\n   no switchport\n   ip address {p2p(1, i)[0]}/31\n!\n"
    c += "interface Loopback0\n   ip address 10.255.0.1/32\n!\nip routing\n!\n"
    c += ("router bgp 65000\n   router-id 10.255.0.1\n   no bgp default ipv4-unicast\n   maximum-paths 4 ecmp 4\n"
          "   neighbor LEAFS peer group\n   neighbor LEAFS bfd\n   neighbor EVPN peer group\n   neighbor EVPN update-source Loopback0\n"
          "   neighbor EVPN ebgp-multihop 3\n   neighbor EVPN next-hop-unchanged\n   neighbor EVPN send-community extended\n")
    for n, (i, asn, lo0, *_r) in LEAVES.items():
        c += (f"   neighbor {p2p(1, i)[1]} peer group LEAFS\n   neighbor {p2p(1, i)[1]} remote-as {asn}\n"
              f"   neighbor {lo0} peer group EVPN\n   neighbor {lo0} remote-as {asn}\n   neighbor {lo0} description {n}\n")
    c += ("   !\n   address-family evpn\n      neighbor EVPN activate\n   !\n   address-family ipv4\n      neighbor LEAFS activate\n"
          "      network 10.255.0.1/32\n!\nend\n")
    return c


def spine2_nv():
    c = ["nv set system hostname spine2", "nv set interface lo ip address 10.255.0.2/32",
         "nv set interface swp1-6 type swp", "nv set interface swp1-6 link mtu 9216",
         "nv set router bgp autonomous-system 65000", "nv set router bgp router-id 10.255.0.2", "nv set evpn enable on",
         "nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on",
         "nv set vrf default router bgp address-family l2vpn-evpn enable on"]
    for n, (i, asn, lo0, *_r) in LEAVES.items():
        me, peer = p2p(2, i)
        c += [f"nv set interface swp{i} ip address {me}/31",
              f"nv set vrf default router bgp neighbor {peer} remote-as {asn}",
              f"nv set vrf default router bgp neighbor {peer} type numbered",
              f"nv set vrf default router bgp neighbor {peer} bfd enable on",
              f"nv set vrf default router bgp neighbor {lo0} remote-as {asn}",
              f"nv set vrf default router bgp neighbor {lo0} type numbered",
              f"nv set vrf default router bgp neighbor {lo0} multihop-ttl 3",
              f"nv set vrf default router bgp neighbor {lo0} update-source lo",
              f"nv set vrf default router bgp neighbor {lo0} address-family ipv4-unicast enable off",
              f"nv set vrf default router bgp neighbor {lo0} address-family l2vpn-evpn enable on"]
    return "\n".join(c) + "\n"


# ---------------------------------------------------------------- Arista MLAG pair
def ce(name, full=True):
    i, asn, lo0, _v, m = LEAVES[name]
    me, peer = ("0", "1") if name == "ce1" else ("1", "0")
    title = ("REFERENCE SOLUTION", "(spoilers)") if full else ("start config", "(pre-configured: underlay + MLAG - you build the overlay)")
    c = ceos.header(LAB, name, f"{NET}.{m}", GW, *title) + ceos.BFD
    c += "".join(f"vlan {v}\n   name RED-{v}\n!\n" for v in VLANS)
    c += f"""no spanning-tree vlan-id 4094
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
   description hce-LACP
   switchport access vlan 10
   mlag 1
!
interface Ethernet5
   description hce
   channel-group 1 mode active
!
interface Vlan4094
   description MLAG-PEER
   mtu 9214
   no autostate
   ip address 10.254.0.{me}/31
!
mlag configuration
   domain-id CE12
   local-interface Vlan4094
   peer-address 10.254.0.{peer}
   peer-link Port-Channel10
!
"""
    if name == "ce1":
        c += "interface Ethernet6\n   description h20\n   switchport access vlan 20\n!\n"
    for s in (1, 2):
        c += f"interface Ethernet{s}\n   description spine{s}\n   mtu 9214\n   no switchport\n   ip address {p2p(s, i)[1]}/31\n!\n"
    c += f"interface Loopback0\n   ip address {lo0}/32\n!\n"
    if full:
        c += "vrf instance RED\n!\ninterface Loopback1\n   description VTEP (shared by the MLAG pair)\n   ip address 10.254.1.12/32\n!\n"
        c += "".join(f"interface Vlan{v}\n   mtu 9000\n   vrf RED\n   ip address virtual {net}.1/24\n!\n" for v, (net, _n) in VLANS.items())
        c += "interface Vxlan1\n   vxlan source-interface Loopback1\n   vxlan udp-port 4789\n   vxlan virtual-router encapsulation mac-address mlag-system-id\n"
        c += "".join(f"   vxlan vlan {v} vni {n}\n" for v, (_net, n) in VLANS.items()) + "   vxlan vrf RED vni 50001\n!\n"
        c += f"ip virtual-router mac-address {GWMAC}\n!\nip routing\nip routing vrf RED\n!\n"
    else:
        c += "ip routing\n!\n"
    c += (f"router bgp {asn}\n   router-id {lo0}\n   no bgp default ipv4-unicast\n   maximum-paths 4 ecmp 4\n"
          "   neighbor SPINES peer group\n   neighbor SPINES remote-as 65000\n   neighbor SPINES bfd\n"
          f"   neighbor {p2p(1, i)[0]} peer group SPINES\n   neighbor {p2p(2, i)[0]} peer group SPINES\n")
    if full:
        c += ("   neighbor EVPN peer group\n   neighbor EVPN remote-as 65000\n   neighbor EVPN update-source Loopback0\n"
              "   neighbor EVPN ebgp-multihop 3\n   neighbor EVPN send-community extended\n"
              "   neighbor 10.255.0.1 peer group EVPN\n   neighbor 10.255.0.2 peer group EVPN\n")
        for v, (_net, n) in VLANS.items():
            c += f"   !\n   vlan {v}\n      rd {lo0}:{n}\n      route-target both {n}:{n}\n      redistribute learned\n"
        c += "   !\n   address-family evpn\n      neighbor EVPN activate\n"
    c += f"   !\n   address-family ipv4\n      neighbor SPINES activate\n      network {lo0}/32\n"
    if full:
        c += "      network 10.254.1.12/32\n   !\n   vrf RED\n      rd {0}:50001\n      route-target import evpn 50001:50001\n".format(lo0)
        c += "      route-target export evpn 50001:50001\n      redistribute connected\n"
    return c + "!\nend\n"


# ---------------------------------------------------------------- NX-OS vPC pair
def nx(name, full=True):
    i, asn, lo0, _v, _m = LEAVES[name]
    vt = f"10.254.2.{i}"
    ka_me, ka_peer = ("10.199.0.0", "10.199.0.1") if name == "nx1" else ("10.199.0.1", "10.199.0.0")
    c = f"hostname {name}\n" + N9K_BOOT
    c += ("feature bgp\nfeature bfd\nfeature lacp\nfeature vpc\nfeature interface-vlan\nfeature vn-segment-vlan-based\n"
          "feature nv overlay\nnv overlay evpn\nfeature fabric forwarding\n!\n")
    for v in VLANS:
        c += f"vlan {v}\n  name RED-{v}\n" + (f"  vn-segment {VLANS[v][1]}\n" if full else "") + "!\n"
    c += f"""vrf context KEEPALIVE
!
interface Ethernet1/6
  description vPC keepalive
  no switchport
  vrf member KEEPALIVE
  ip address {ka_me}/31
  no shutdown
!
vpc domain 20
  role priority {100 if name == 'nx1' else 200}
  peer-keepalive destination {ka_peer} source {ka_me} vrf KEEPALIVE
  peer-gateway
  ip arp synchronize
!
interface port-channel10
  description vPC peer-link
  switchport
  switchport mode trunk
  spanning-tree port type network
  vpc peer-link
!
interface Ethernet1/3-4
  description vPC peer-link member
  switchport
  switchport mode trunk
  channel-group 10 mode active
  no shutdown
!
interface port-channel1
  description hnx
  switchport
  switchport access vlan 10
  mtu 9216
  vpc 1
!
interface Ethernet1/5
  description hnx
  switchport
  switchport access vlan 10
  mtu 9216
  channel-group 1 mode active
  no shutdown
!
"""
    for s in (1, 2):
        c += (f"interface Ethernet1/{s}\n  description spine{s}\n  no switchport\n  mtu 9216\n  ip address {p2p(s, i)[1]}/31\n"
              "  no shutdown\n!\n")
    c += f"interface loopback0\n  ip address {lo0}/32\n!\n"
    if full:
        c += f"interface loopback1\n  description VTEP\n  ip address {vt}/32\n  ip address 10.254.2.12/32 secondary\n!\n"
        c += "fabric forwarding anycast-gateway-mac 001c.7300.0099\n"
        c += ("vlan 3001\n  name L3VNI-RED\n  vn-segment 50001\n!\n"
              "vrf context RED\n  vni 50001\n  rd auto\n  address-family ipv4 unicast\n"
              "    route-target import 50001:50001\n    route-target export 50001:50001\n"
              "    route-target import 50001:50001 evpn\n    route-target export 50001:50001 evpn\n!\n"
              "interface Vlan3001\n  no shutdown\n  vrf member RED\n  ip forward\n  mtu 9216\n!\n")
        for v, (net, _n) in VLANS.items():
            c += (f"interface Vlan{v}\n  no shutdown\n  vrf member RED\n  ip address {net}.1/24\n  mtu 9000\n"
                  "  fabric forwarding mode anycast-gateway\n!\n")
        c += "interface nve1\n  no shutdown\n  host-reachability protocol bgp\n  source-interface loopback1\n  advertise virtual-rmac\n"
        for v, (_net, n) in VLANS.items():
            c += f"  member vni {n}\n    ingress-replication protocol bgp\n"
        c += "  member vni 50001 associate-vrf\n!\nroute-map ALL permit 10\n!\n"
    c += f"router bgp {asn}\n  router-id {lo0}\n  bestpath as-path multipath-relax\n  address-family ipv4 unicast\n    maximum-paths 4\n"
    c += f"    network {lo0}/32\n" + ("    network 10.254.2.12/32\n    network {0}/32\n".format(vt) if full else "")
    if full:
        c += "  address-family l2vpn evpn\n    advertise-pip\n"
    for s in (1, 2):
        c += f"  neighbor {p2p(s, i)[0]}\n    remote-as 65000\n    bfd\n    address-family ipv4 unicast\n"
    if full:
        for slo in ("10.255.0.1", "10.255.0.2"):
            c += (f"  neighbor {slo}\n    remote-as 65000\n    update-source loopback0\n    ebgp-multihop 3\n"
                  "    address-family l2vpn evpn\n      send-community\n      send-community extended\n")
        c += "  vrf RED\n    address-family ipv4 unicast\n      advertise l2vpn evpn\n      redistribute direct route-map ALL\n"
        c += "evpn\n" + "".join(f"  vni {n} l2\n    rd auto\n    route-target import {n}:{n}\n    route-target export {n}:{n}\n"
                                for _v, (_net, n) in VLANS.items())
    return c


# ---------------------------------------------------------------- Cumulus EVPN-MH pair
def cv_nv(name, full=True):
    i, asn, lo0, _v, _m = LEAVES[name]
    c = [f"nv set system hostname {name}", f"nv set interface lo ip address {lo0}/32",
         "nv set interface swp1-2 type swp", "nv set interface swp1-2 link mtu 9216",
         f"nv set router bgp autonomous-system {asn}", f"nv set router bgp router-id {lo0}",
         "nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on"]
    for s in (1, 2):
        peer, me = p2p(s, i)  # (spine, leaf)
        c += [f"nv set interface swp{s} ip address {me}/31",
              f"nv set vrf default router bgp neighbor {peer} remote-as 65000",
              f"nv set vrf default router bgp neighbor {peer} type numbered",
              f"nv set vrf default router bgp neighbor {peer} bfd enable on"]
    # pair redundancy: EVPN multihoming ES on bond1 -> hcv (pre-built)
    c += ["nv set evpn enable on", "nv set evpn multihoming enable on", "nv set evpn multihoming startup-delay 30",
          "nv set interface bond1 bond member swp5", "nv set interface bond1 evpn multihoming segment local-id 1",
          "nv set interface bond1 evpn multihoming segment mac-address 44:38:39:BE:EF:56",
          f"nv set interface bond1 evpn multihoming segment df-preference {50000 if name == 'cv1' else 40000}",
          "nv set interface swp1-2 evpn multihoming uplink on",
          "nv set interface bond1 bridge domain br_default access 10"]
    for v in VLANS:
        c += [f"nv set bridge domain br_default vlan {v}"]
    if full:
        c += [f"nv set nve vxlan source address {lo0}", "nv set nve vxlan arp-nd-suppress on",
              "nv set vrf default router bgp address-family l2vpn-evpn enable on"]
        for slo in ("10.255.0.1", "10.255.0.2"):
            c += [f"nv set vrf default router bgp neighbor {slo} remote-as 65000",
                  f"nv set vrf default router bgp neighbor {slo} type numbered",
                  f"nv set vrf default router bgp neighbor {slo} multihop-ttl 3",
                  f"nv set vrf default router bgp neighbor {slo} update-source lo",
                  f"nv set vrf default router bgp neighbor {slo} address-family ipv4-unicast enable off",
                  f"nv set vrf default router bgp neighbor {slo} address-family l2vpn-evpn enable on"]
        c += ["nv set vrf RED evpn vni 50001", "nv set vrf RED evpn enable on",
              f"nv set vrf RED router bgp autonomous-system {asn}", f"nv set vrf RED router bgp router-id {lo0}",
              "nv set vrf RED router bgp address-family ipv4-unicast redistribute connected enable on",
              "nv set vrf RED router bgp address-family ipv4-unicast route-export to-evpn enable on",
              "nv set vrf RED router bgp route-import from-evpn route-target 50001:50001",
              "nv set vrf RED router bgp route-export to-evpn route-target 50001:50001"]
        for v, (net, n) in VLANS.items():
            c += [f"nv set bridge domain br_default vlan {v} vni {n}",
                  f"nv set evpn vni {n} route-target import {n}:{n}", f"nv set evpn vni {n} route-target export {n}:{n}",
                  f"nv set interface vlan{v} ip vrf RED", f"nv set interface vlan{v} ip address {net}.24{i - 4}/24",
                  f"nv set interface vlan{v} ip vrr address {net}.1/24", f"nv set interface vlan{v} ip vrr mac-address {GWMAC}",
                  f"nv set interface vlan{v} ip vrr state up"]
    return "\n".join(c) + "\n"


def topology():
    t = f"""# {LAB} - GENERATED by tools/gen.py, edit the generator instead
# Multi-vendor EVPN fabric: cEOS + Cumulus spines; cEOS MLAG, N9Kv vPC and Cumulus EVPN-MH leaf pairs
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
    nvidia_cumulusvx:
      image: "{CVX_IMG}"
    linux:
      image: "labhost:latest"
  nodes:
    spine1: {{ kind: arista_ceos, mgmt-ipv4: {NET}.11, startup-config: cfg/spine1.cfg }}
    spine2: {{ kind: nvidia_cumulusvx, mgmt-ipv4: {NET}.12, binds: [ "cfg/spine2.yaml:/config/startup.yaml" ] }}
"""
    for n, (_i, _a, _l, v, m) in LEAVES.items():
        if v == "ceos":
            t += f"    {n}: {{ kind: arista_ceos, mgmt-ipv4: {NET}.{m}, startup-config: cfg/{n}.cfg }}\n"
        elif v == "n9k":
            t += f"    {n}: {{ kind: cisco_n9kv, mgmt-ipv4: {NET}.{m}, startup-config: cfg/{n}.cfg }}\n"
        else:
            t += f'    {n}: {{ kind: nvidia_cumulusvx, mgmt-ipv4: {NET}.{m}, binds: [ "cfg/{n}.yaml:/config/startup.yaml" ] }}\n'
    for h, (mode, ip, gw, m, _l) in HOSTS.items():
        t += ceos.host_node(h, f"{NET}.{m}", f"{mode} 0 {ip} {gw}")
    t += "  links:\n"
    for n, (i, _a, _l, v, _m) in LEAVES.items():
        up = {"ceos": ("eth1", "eth2"), "n9k": ("eth1", "eth2"), "cvx": ("swp1", "swp2")}[v]
        t += f'    - endpoints: ["spine1:eth{i}", "{n}:{up[0]}"]\n    - endpoints: ["spine2:swp{i}", "{n}:{up[1]}"]\n'
    t += ('    - endpoints: ["ce1:eth3", "ce2:eth3"]\n    - endpoints: ["ce1:eth4", "ce2:eth4"]\n'
          '    - endpoints: ["nx1:eth3", "nx2:eth3"]\n    - endpoints: ["nx1:eth4", "nx2:eth4"]\n    - endpoints: ["nx1:eth6", "nx2:eth6"]\n')
    for h, (*_r, links) in HOSTS.items():
        for k, (sw, port) in enumerate(links, start=1):
            t += f'    - endpoints: ["{h}:eth{k}", "{sw}:{port}"]\n'
    return t


if __name__ == "__main__":
    sol, st = LAB_DIR / "configs" / "solution", LAB_DIR / "configs" / "start"
    nvue, nvue_st = LAB_DIR / "configs" / "nvue", LAB_DIR / "configs" / "nvue-start"
    ceos.write(sol / "spine1.cfg", spine1()); ceos.write(st / "spine1.cfg", ceos.prebuilt(spine1(), "spine - transit only"))
    ceos.write(nvue / "spine2.sh", spine2_nv()); ceos.write(nvue_st / "spine2.sh", spine2_nv())
    for n in ("ce1", "ce2"):
        ceos.write(sol / f"{n}.cfg", ce(n)); ceos.write(st / f"{n}.cfg", ce(n, full=False))
    for n in ("nx1", "nx2"):
        ceos.write(sol / f"{n}.cfg", nx(n)); ceos.write(st / f"{n}.cfg", nx(n, full=False))
    for n in ("cv1", "cv2"):
        ceos.write(nvue / f"{n}.sh", cv_nv(n)); ceos.write(nvue_st / f"{n}.sh", cv_nv(n, full=False))
    for n in ("spine2", "cv1", "cv2"):  # placeholders until common/cvx-build-solution.sh exports the real YAML
        for d in (sol, st):
            f = d / f"{n}.yaml"
            if not (f.exists() and f.stat().st_size > 200):
                ceos.write(f, f"- set:\n    system:\n      hostname: {n}\n")
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=multi\nRAM_GB=32\nDESC="Multi-vendor EVPN: cEOS + Cumulus spines; cEOS MLAG, N9Kv vPC, Cumulus EVPN-MH pairs"\nREADY_TIMEOUT=1200\n')
    print("generated", LAB)
