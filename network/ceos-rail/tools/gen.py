#!/usr/bin/env python3
"""Generate ceos-rail: rail-optimized AI back-end fabric on Arista cEOS.

  2 scalable units (SU) x 8 GPU servers x 8 NICs; NIC k of every server -> rail leaf k of its SU.
  rail leaf s<s>r<k>  AS 651<s><k>   Lo0 10.255.<s>.<k>   Et1-8 -> servers 1-8 (VLAN 10, SVI 10.<k>.<s>.254/24)
                                                          Et9-16 -> spine1-8 (BGP unnumbered, RFC 5549)
  spine<n>            AS 65000       Lo0 10.255.0.<n>     Et<(s-1)*8+k> -> leaf s<s>r<k>
  server g<s><j>: eth<k> = 10.<k>.<s>.<j>/24, route 10.<k>.0.0/16 via 10.<k>.<s>.254 (rail-local by design)
  Pure L3 (no EVPN): same rail + same SU = 1 leaf hop; same rail, other SU = leaf-spine-leaf (8-way ECMP).
  QoS (mode C on cEOS): trust DSCP on server ports, DSCP 26 (RoCE) -> TC 3, DSCP 48 (CNP) -> TC 6.
"""
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402

LAB, NET, GW = "ceos-rail", "172.20.14", "172.20.14.1"
SUS, RAILS, SERVERS, SPINES = (1, 2), range(1, 9), range(1, 9), range(1, 9)


def leaf_name(s, k): return f"s{s}r{k}"
def leaf_asn(s, k): return 65100 + 10 * s + k
def leaf_mgmt(s, k): return f"{NET}.{10 + 10 * s + k}"


def spine(n: int) -> str:
    name = f"spine{n}"
    c = ceos.header(LAB, name, f"{NET}.{40 + n}", GW)
    for s in SUS:
        for k in RAILS:
            c += (f"interface Ethernet{(s - 1) * 8 + k}\n   description {leaf_name(s, k)}\n   mtu 9214\n   no switchport\n"
                  "   ipv6 enable\n   ipv6 nd ra interval 5\n!\n")
    c += f"interface Loopback0\n   ip address 10.255.0.{n}/32\n!\nip routing\nip routing ipv6 interfaces\nipv6 unicast-routing\n!\n"
    c += f"router bgp 65000\n   router-id 10.255.0.{n}\n   no bgp default ipv4-unicast\n   maximum-paths 8 ecmp 8\n   neighbor LEAFS peer group\n"
    for s in SUS:
        for k in RAILS:
            c += f"   neighbor interface Ethernet{(s - 1) * 8 + k} peer-group LEAFS remote-as {leaf_asn(s, k)}\n"
    c += (f"   !\n   address-family ipv4\n      neighbor LEAFS activate\n      neighbor LEAFS next-hop address-family ipv6 originate\n"
          f"      network 10.255.0.{n}/32\n!\nend\n")
    return c


def leaf(s: int, k: int, full: bool = True) -> str:
    """full=False is the scaffolded start: uplinks, loopback and BGP to the spines only. The learner adds the
    rail server subnet, 8-way ECMP and the RoCE classification."""
    name = leaf_name(s, k)
    if not full:
        c = ceos.header(LAB, name, leaf_mgmt(s, k), GW, "start config", "(pre-configured: uplinks + BGP to the spines)")
        for n in SPINES:
            c += (f"interface Ethernet{8 + n}\n   description spine{n}\n   mtu 9214\n   no switchport\n"
                  "   ipv6 enable\n   ipv6 nd ra interval 5\n!\n")
        c += (f"interface Loopback0\n   ip address 10.255.{s}.{k}/32\n!\n"
              "ip routing\nip routing ipv6 interfaces\nipv6 unicast-routing\n!\n")
        c += f"router bgp {leaf_asn(s, k)}\n   router-id 10.255.{s}.{k}\n   no bgp default ipv4-unicast\n   neighbor SPINES peer group\n"
        for n in SPINES:
            c += f"   neighbor interface Ethernet{8 + n} peer-group SPINES remote-as 65000\n"
        c += (f"   !\n   address-family ipv4\n      neighbor SPINES activate\n      neighbor SPINES next-hop address-family ipv6 originate\n"
              f"      network 10.255.{s}.{k}/32\n!\nend\n")
        return c
    c = ceos.header(LAB, name, leaf_mgmt(s, k), GW)
    c += """! RoCEv2 classification (cEOS-lab accepts DSCP maps and trust; PFC/ECN/ETS are rejected - see curriculum.md)
qos map dscp 26 to traffic-class 3
qos map dscp 48 to traffic-class 6
!
vlan 10
   name RAIL
!
"""
    for j in SERVERS:
        c += f"interface Ethernet{j}\n   description g{s}{j}-nic{k}\n   mtu 9214\n   switchport access vlan 10\n   qos trust dscp\n!\n"
    for n in SPINES:
        c += (f"interface Ethernet{8 + n}\n   description spine{n}\n   mtu 9214\n   no switchport\n"
              "   ipv6 enable\n   ipv6 nd ra interval 5\n!\n")
    c += (f"interface Loopback0\n   ip address 10.255.{s}.{k}/32\n!\n"
          f"interface Vlan10\n   description rail {k} SU {s} servers\n   mtu 9000\n   ip address 10.{k}.{s}.254/24\n!\n"
          "ip routing\nip routing ipv6 interfaces\nipv6 unicast-routing\n!\n")
    c += f"router bgp {leaf_asn(s, k)}\n   router-id 10.255.{s}.{k}\n   no bgp default ipv4-unicast\n   maximum-paths 8 ecmp 8\n   neighbor SPINES peer group\n"
    for n in SPINES:
        c += f"   neighbor interface Ethernet{8 + n} peer-group SPINES remote-as 65000\n"
    c += (f"   !\n   address-family ipv4\n      neighbor SPINES activate\n      neighbor SPINES next-hop address-family ipv6 originate\n"
          f"      network 10.255.{s}.{k}/32\n      network 10.{k}.{s}.0/24\n!\nend\n")
    return c


RAILHOST = """#!/bin/sh
# railhost.sh <su> <server> - GPU-server stand-in: 8 NICs, one per rail.
#   eth<k> = 10.<k>.<su>.<server>/24, traffic for rail k (10.<k>.0.0/16) leaves via NIC k only.
su=$1 sv=$2
for k in 1 2 3 4 5 6 7 8; do
  ip link set eth$k mtu 9000 up
  ip addr add 10.$k.$su.$sv/24 dev eth$k
  ip route add 10.$k.0.0/16 via 10.$k.$su.254 dev eth$k
done
"""


def topology() -> str:
    t = ceos.topo_header(LAB, f"{NET}.0/24", "# rail-optimized AI back-end fabric: 2 SUs x 8 rail leaves, 8 spines (unnumbered), 16 GPU servers x 8 NICs")
    for n in SPINES:
        t += f"    spine{n}: {{ kind: arista_ceos, mgmt-ipv4: {NET}.{40 + n}, startup-config: cfg/spine{n}.cfg }}\n"
    for s in SUS:
        for k in RAILS:
            t += f"    {leaf_name(s, k)}: {{ kind: arista_ceos, mgmt-ipv4: {leaf_mgmt(s, k)}, startup-config: cfg/{leaf_name(s, k)}.cfg }}\n"
    for s in SUS:
        for j in SERVERS:
            t += (f'    g{s}{j}: {{ kind: linux, mgmt-ipv4: {NET}.{100 + 10 * s + j}, binds: [ "hosts/railhost.sh:/railhost.sh:ro" ], '
                  f'exec: [ "sh /railhost.sh {s} {j}" ] }}\n')
    t += "  links:\n"
    for s in SUS:
        for k in RAILS:
            for n in SPINES:
                t += f'    - endpoints: ["spine{n}:eth{(s - 1) * 8 + k}", "{leaf_name(s, k)}:eth{8 + n}"]\n'
            for j in SERVERS:
                t += f'    - endpoints: ["g{s}{j}:eth{k}", "{leaf_name(s, k)}:eth{j}"]\n'
    return t


if __name__ == "__main__":
    sol, st = LAB_DIR / "configs" / "solution", LAB_DIR / "configs" / "start"
    for n in SPINES:
        ceos.write(sol / f"spine{n}.cfg", spine(n))
        # Scaffolding (advanced lab): spines pre-built, leaves start with uplinks + BGP only
        ceos.write(st / f"spine{n}.cfg", ceos.prebuilt(spine(n), "spine tier"))
    for s in SUS:
        for k in RAILS:
            ceos.write(sol / f"{leaf_name(s, k)}.cfg", leaf(s, k))
            ceos.write(st / f"{leaf_name(s, k)}.cfg", leaf(s, k, full=False))
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.write(LAB_DIR / "hosts" / "railhost.sh", RAILHOST)
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=arista\nRAM_GB=42\nDESC="Rail-optimized AI fabric: 2 SUs x 8 rails, 8 spines, 16 GPU servers x 8 NICs, ECMP entropy, RoCE DSCP"\n')
    print("generated", LAB, "24 switches, 16 servers")
