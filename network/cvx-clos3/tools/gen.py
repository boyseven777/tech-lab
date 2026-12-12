#!/usr/bin/env python3
"""Generate cvx-clos3 (Cumulus VX 5.12.1 / NVUE) topology and the NVUE command scripts of the
reference solution (configs/nvue/<node>.sh). The startup YAML in configs/solution/ is NOT hand
written: tools/build-solution.sh applies these scripts to a dev deployment and exports
`nv config show -o yaml`, so the YAML is exactly what NVUE produced.

Design:
  spine1/2  AS 65199  Lo 10.255.0.1/.2        swp1-5 -> leaf1..4, border1   (unnumbered eBGP, ipv4 + l2vpn-evpn)
  leaf1+2   AS 65101/65102 MLAG pair (peerlink swp3-4), anycast VTEP 10.255.2.12, h1 bond on swp5 (LACP)
  leaf3+4   AS 65103/65104 EVPN-MH pair, ES local-id 1 on bond1 (swp5 -> h2 LACP), DF preference leaf3
  leaf1 swp6 -> h3 (VLAN 20) ; leaf4 swp6 -> h4 (VLAN 30)
  border1   AS 65105, VRF-lite swp3.100 (RED) / swp3.200 (BLUE) -> wan1 (FRR AS 65500)
  VRF RED L3VNI 50001: VLAN 10 10.10.10.0/24 VNI 10010, VLAN 20 10.10.20.0/24 VNI 10020
  VRF BLUE L3VNI 50002: VLAN 30 10.20.30.0/24 VNI 10030 ; VRR anycast .1, MAC 00:00:5e:00:01:01
"""
import shutil
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402  (write / copy_host_script helpers are vendor neutral)

LAB, NET = "cvx-clos3", "172.20.12"
IMG = "vrnetlab/nvidia_cumulus-vx:5.12.1"
SPINES = {"spine1": ("10.255.0.1", 11), "spine2": ("10.255.0.2", 12)}
LEAVES = {  # name: (asn, lo, vtep-or-None(shared), mgmt)
    "leaf1": (65101, "10.255.1.1", 21), "leaf2": (65102, "10.255.1.2", 22),
    "leaf3": (65103, "10.255.1.3", 23), "leaf4": (65104, "10.255.1.4", 24),
    "border1": (65105, "10.255.1.5", 31),
}
VLANS = {10: ("RED", "10.10.10", 10010), 20: ("RED", "10.10.20", 10020), 30: ("BLUE", "10.20.30", 10030)}
VRFS = {"RED": 50001, "BLUE": 50002}
HOSTS = {  # name: (mode, vlan, ip, gw, mgmt, links)
    "h1": ("lacp", 10, "10.10.10.11/24", "10.10.10.1", 51, [("leaf1", "swp5"), ("leaf2", "swp5")]),
    "h2": ("lacp", 10, "10.10.10.12/24", "10.10.10.1", 52, [("leaf3", "swp5"), ("leaf4", "swp5")]),
    "h3": ("single", 20, "10.10.20.13/24", "10.10.20.1", 53, [("leaf1", "swp6")]),
    "h4": ("single", 30, "10.20.30.14/24", "10.20.30.1", 54, [("leaf4", "swp6")]),
}


def nv_spine(name: str) -> str:
    lo, _m = SPINES[name]
    c = [f"nv set system hostname {name}", f"nv set interface lo ip address {lo}/32",
         "nv set interface swp1-5 type swp", "nv set interface swp1-5 link mtu 9216",
         "nv set router bgp autonomous-system 65199", f"nv set router bgp router-id {lo}",
         "nv set evpn enable on",
         "nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on",
         "nv set vrf default router bgp address-family l2vpn-evpn enable on"]
    for i in range(1, 6):
        c += [f"nv set vrf default router bgp neighbor swp{i} remote-as external",
              f"nv set vrf default router bgp neighbor swp{i} bfd enable on",
              f"nv set vrf default router bgp neighbor swp{i} address-family l2vpn-evpn enable on"]
    return "\n".join(c) + "\n"


def nv_vtep(name: str) -> str:
    asn, lo, _m = LEAVES[name]
    leaf = name.startswith("leaf")
    c = [f"nv set system hostname {name}", f"nv set interface lo ip address {lo}/32",
         "nv set interface swp1-2 type swp", "nv set interface swp1-2 link mtu 9216",
         f"nv set router bgp autonomous-system {asn}", f"nv set router bgp router-id {lo}",
         "nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on",
         "nv set vrf default router bgp address-family l2vpn-evpn enable on",
         "nv set evpn enable on", f"nv set nve vxlan source address {lo}", "nv set nve vxlan arp-nd-suppress on"]
    for i in (1, 2):
        c += [f"nv set vrf default router bgp neighbor swp{i} remote-as external",
              f"nv set vrf default router bgp neighbor swp{i} bfd enable on",
              f"nv set vrf default router bgp neighbor swp{i} address-family l2vpn-evpn enable on"]
    for v, n in VRFS.items():
        c += [f"nv set vrf {v} evpn vni {n}", f"nv set vrf {v} evpn enable on",
              f"nv set vrf {v} router bgp autonomous-system {asn}", f"nv set vrf {v} router bgp router-id {lo}",
              f"nv set vrf {v} router bgp address-family ipv4-unicast redistribute connected enable on",
              f"nv set vrf {v} router bgp address-family ipv4-unicast route-export to-evpn enable on"]
    if leaf:
        c += ["nv set qos roce mode lossless"]  # RoCE task: PFC prio 3 + ECN on TC3 (config/show only on VX)
        idx = int(name[-1])
        for v, (vrf, net, vni) in VLANS.items():
            c += [f"nv set bridge domain br_default vlan {v} vni {vni}",
                  f"nv set interface vlan{v} ip vrf {vrf}",
                  f"nv set interface vlan{v} ip address {net}.{250 + idx}/24",
                  f"nv set interface vlan{v} ip vrr address {net}.1/24",
                  f"nv set interface vlan{v} ip vrr mac-address 00:00:5e:00:01:01",
                  f"nv set interface vlan{v} ip vrr state up"]
    if name in ("leaf1", "leaf2"):
        peer = "10.255.1.2" if name == "leaf1" else "10.255.1.1"
        c += ["nv set interface peerlink bond member swp3-4", "nv set interface swp3-4 link mtu 9216",
              "nv set mlag mac-address 44:38:39:BE:EF:12", f"nv set mlag backup {peer}",
              "nv set mlag peer-ip linklocal", f"nv set mlag priority {1000 if name == 'leaf1' else 2000}",
              "nv set mlag init-delay 30",  # lab: default 180 s
              # both MLAG members must route with the SAME router MAC behind the shared VTEP, else
              # remote VTEPs learn one member's RMAC and the other member drops symmetric-IRB traffic
              "nv set system global anycast-mac 44:38:39:FF:00:12",
              "nv set nve vxlan mlag shared-address 10.255.2.12",
              "nv set interface bond1 bond member swp5", "nv set interface bond1 bond mlag id 1",
              "nv set interface bond1 bridge domain br_default access 10"]
        if name == "leaf1":
            c += ["nv set interface swp6 bridge domain br_default access 20"]
    if name in ("leaf3", "leaf4"):
        c += ["nv set evpn multihoming enable on",
              "nv set evpn multihoming startup-delay 30",  # lab: default 180 s ES protodown after boot/apply
              "nv set interface bond1 bond member swp5",
              "nv set interface bond1 evpn multihoming segment local-id 1",
              "nv set interface bond1 evpn multihoming segment mac-address 44:38:39:BE:EF:34",
              f"nv set interface bond1 evpn multihoming segment df-preference {50000 if name == 'leaf3' else 40000}",
              "nv set interface swp1-2 evpn multihoming uplink on",
              "nv set interface bond1 bridge domain br_default access 10"]
        if name == "leaf4":
            c += ["nv set interface swp6 bridge domain br_default access 30"]
    if name == "border1":
        for v, (vid, peer, me) in {"RED": (100, "10.100.1.1", "10.100.1.0"), "BLUE": (200, "10.100.2.1", "10.100.2.0")}.items():
            c += [f"nv set interface swp3.{vid} type sub", f"nv set interface swp3.{vid} base-interface swp3",
                  f"nv set interface swp3.{vid} vlan {vid}", f"nv set interface swp3.{vid} ip address {me}/31",
                  f"nv set interface swp3.{vid} ip vrf {v}",
                  f"nv set vrf {v} router bgp neighbor {peer} remote-as 65500",
                  f"nv set vrf {v} router bgp neighbor {peer} type numbered"]
    return "\n".join(c) + "\n"


def topology() -> str:
    t = f"""# {LAB} - GENERATED by tools/gen.py, edit the generator instead
# 3-stage leaf-spine on NVIDIA Cumulus VX 5.12.1 (NVUE): unnumbered eBGP + EVPN on the same sessions,
# MLAG pair leaf1/2, EVPN-MH pair leaf3/4, border1 VRF-lite to wan1 (FRR)
name: {LAB}
mgmt:
  network: mgmt-{LAB}
  ipv4-subnet: {NET}.0/24
topology:
  kinds:
    nvidia_cumulusvx:
      image: "{IMG}"
    linux:
      image: "labhost:latest"
  nodes:
"""
    for n, (_lo, m) in SPINES.items():
        t += f'    {n}: {{ kind: nvidia_cumulusvx, mgmt-ipv4: {NET}.{m}, binds: [ "cfg/{n}.yaml:/config/startup.yaml" ] }}\n'
    for n, (*_r, m) in LEAVES.items():
        t += f'    {n}: {{ kind: nvidia_cumulusvx, mgmt-ipv4: {NET}.{m}, binds: [ "cfg/{n}.yaml:/config/startup.yaml" ] }}\n'
    t += (f"    wan1:\n      kind: linux\n      image: \"quay.io/frrouting/frr:10.2.1\"\n      mgmt-ipv4: {NET}.41\n"
          "      binds:\n        - hosts/wan1/daemons:/etc/frr/daemons\n        - hosts/wan1/frr.conf:/etc/frr/frr.conf\n"
          "        - hosts/wan1/net.sh:/net.sh:ro\n      exec: [ \"sh /net.sh\" ]\n")
    for h, (mode, v, ip, gw, m, _l) in HOSTS.items():
        t += ceos.host_node(h, f"{NET}.{m}", f"{mode} {v} {ip} {gw}")
    t += "  links:\n"
    for s in (1, 2):
        for i, l in enumerate(LEAVES, start=1):
            t += f'    - endpoints: ["spine{s}:swp{i}", "{l}:swp{s}"]\n'
    t += '    - endpoints: ["leaf1:swp3", "leaf2:swp3"]\n    - endpoints: ["leaf1:swp4", "leaf2:swp4"]\n'
    for h, (*_r, links) in HOSTS.items():
        for k, (sw, port) in enumerate(links, start=1):
            t += f'    - endpoints: ["{h}:eth{k}", "{sw}:{port}"]\n'
    t += '    - endpoints: ["border1:swp3", "wan1:eth1"]\n'
    return t


WAN_FRR = """! wan1 - provider edge (FRR, AS 65500), pre-configured. VRF-lite per tenant on 802.1Q:
!   border1 swp3.100 (RED) 10.100.1.0/31 <-> wan1 eth1.100 10.100.1.1
!   border1 swp3.200 (BLUE) 10.100.2.0/31 <-> wan1 eth1.200 10.100.2.1
frr defaults datacenter
hostname wan1
log stdout informational
service integrated-vtysh-config
!
router bgp 65500 vrf RED
 no bgp ebgp-requires-policy
 neighbor 10.100.1.0 remote-as 65105
 address-family ipv4 unicast
  network 198.51.100.0/24
  neighbor 10.100.1.0 default-originate
 exit-address-family
exit
!
router bgp 65500 vrf BLUE
 no bgp ebgp-requires-policy
 neighbor 10.100.2.0 remote-as 65105
 address-family ipv4 unicast
  network 203.0.113.0/24
  neighbor 10.100.2.0 default-originate
 exit-address-family
exit
"""
WAN_NET = """#!/bin/sh
set -e
for v in RED:100 BLUE:200; do ip link add "${v%%:*}" type vrf table "${v##*:}"; ip link set "${v%%:*}" up; done
ip link set eth1 mtu 9216 up
ip link add link eth1 name eth1.100 type vlan id 100; ip link set eth1.100 master RED up; ip addr add 10.100.1.1/31 dev eth1.100
ip link add link eth1 name eth1.200 type vlan id 200; ip link set eth1.200 master BLUE up; ip addr add 10.100.2.1/31 dev eth1.200
ip link add inet-red type dummy;  ip link set inet-red master RED up;  ip addr add 198.51.100.1/24 dev inet-red
ip link add inet-blue type dummy; ip link set inet-blue master BLUE up; ip addr add 203.0.113.1/24 dev inet-blue
"""

if __name__ == "__main__":
    for n in SPINES:
        ceos.write(LAB_DIR / "configs" / "nvue" / f"{n}.sh", nv_spine(n))
    for n in LEAVES:
        ceos.write(LAB_DIR / "configs" / "nvue" / f"{n}.sh", nv_vtep(n))
    for n in [*SPINES, *LEAVES]:  # blank start: hostname only (management is set up by vrnetlab)
        ceos.write(LAB_DIR / "configs" / "start" / f"{n}.yaml", f"- set:\n    system:\n      hostname: {n}\n")
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "hosts" / "wan1" / "frr.conf", WAN_FRR)
    ceos.write(LAB_DIR / "hosts" / "wan1" / "net.sh", WAN_NET)
    shutil.copyfile(LAB_DIR.parent / "ceos-clos3" / "hosts" / "wan1" / "daemons", LAB_DIR / "hosts" / "wan1" / "daemons")
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=nvidia\nRAM_GB=20\nDESC="Cumulus NVUE 3-stage: unnumbered eBGP+EVPN, MLAG, EVPN-MH/DF, VRR, VRF-lite border"\n')
    print("generated", LAB)
