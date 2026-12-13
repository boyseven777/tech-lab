#!/usr/bin/env python3
"""Generate ceos-clos5 (5-stage Clos: 2 super-spines + 3 pods x (2 spines + 4 leaves)) topology,
start configs and reference solution.

Design (also in README.md):
  super-spines ss1/ss2          AS 65000          Lo0 10.255.0.1/.2
  pod p spines p<p>s1/p<p>s2    AS 65<p>00         Lo0 10.255.<p>.1/.2
  pod p leaves p<p>l1..4        AS 65<p>0<n>       Lo0 10.255.<p>.1<n>   VTEP Lo1 10.254.<p>.1<n>
  ss<x> Et<k> <-> spine Et<x>   numbered /31 10.1.<x>.<2(k-1)> (k = 2(p-1)+j)      BFD
  spine Et<2+n> <-> leaf Et<j>  UNNUMBERED: IPv6 link-local + RFC 5549 (IPv4 NLRI, IPv6 next hop)
  EVPN: leaf -> pod spines -> super-spines, loopback multihop, next-hop-unchanged at every spine tier
  VRF RED L3VNI 50001; VLAN 10 (VNI 10010, 10.10.10.0/24) on every leaf; pod VLAN <p>10 (VNI 10<p>10,
  10.1<p>.0.0/24) only on that pod's leaves (route-target filtering / scale topic).
  hosts h<p><n>: leaf 1-2 -> VLAN 10 10.10.10.<p><n>; leaf 3-4 -> pod VLAN 10.1<p>.0.<n>
"""
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402

LAB, GW, NET = "ceos-clos5", "172.20.11.1", "172.20.11"
PODS, LEAVES = (1, 2, 3), (1, 2, 3, 4)


def mg(i: int) -> str:
    return f"{NET}.{i}"


SS = {f"ss{x}": dict(lo0=f"10.255.0.{x}", mgmt=mg(10 + x)) for x in (1, 2)}
SP = {f"p{p}s{j}": dict(pod=p, j=j, asn=65000 + 100 * p, lo0=f"10.255.{p}.{j}", mgmt=mg(20 * p + j))
      for p in PODS for j in (1, 2)}
LF = {f"p{p}l{n}": dict(pod=p, n=n, asn=65000 + 100 * p + n, lo0=f"10.255.{p}.1{n}", vtep=f"10.254.{p}.1{n}",
                         mgmt=mg(20 * p + 4 + n)) for p in PODS for n in LEAVES}


def k_of(p: int, j: int) -> int:  # super-spine port towards pod p spine j
    return 2 * (p - 1) + j


def host_of(p: int, n: int) -> tuple[int, str, str]:
    if n <= 2:
        return 10, f"10.10.10.{p}{n}/24", "10.10.10.1"
    return 100 * p + 10, f"10.1{p}.0.{n}/24", f"10.1{p}.0.1"


def vlans_of(p: int) -> dict[int, tuple[str, int]]:
    return {10: ("10.10.10.1/24", 10010), 100 * p + 10: (f"10.1{p}.0.1/24", 10000 + 100 * p + 10)}


def super_spine(name: str, pods=PODS) -> str:
    x = int(name[-1]); d = SS[name]
    sp = {s: sd for s, sd in SP.items() if sd["pod"] in pods}
    c = ceos.header(LAB, name, d["mgmt"], GW) + ceos.BFD
    for s, sd in sp.items():
        k = k_of(sd["pod"], sd["j"])
        c += f"interface Ethernet{k}\n   description {s}\n   mtu 9214\n   no switchport\n   ip address 10.1.{x}.{2 * (k - 1)}/31\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\nip routing\n!\n"
    c += f"""router bgp 65000
   router-id {d['lo0']}
   no bgp default ipv4-unicast
   maximum-paths 8 ecmp 8
   neighbor SPINES peer group
   neighbor SPINES bfd
   neighbor SPINES send-community
   neighbor EVPN peer group
   neighbor EVPN update-source Loopback0
   neighbor EVPN ebgp-multihop 3
   neighbor EVPN next-hop-unchanged
   neighbor EVPN send-community extended
"""
    for s, sd in sp.items():
        k = k_of(sd["pod"], sd["j"])
        c += (f"   neighbor 10.1.{x}.{2 * (k - 1) + 1} peer group SPINES\n   neighbor 10.1.{x}.{2 * (k - 1) + 1} remote-as {sd['asn']}\n"
              f"   neighbor {sd['lo0']} peer group EVPN\n   neighbor {sd['lo0']} remote-as {sd['asn']}\n")
    c += f"   !\n   address-family evpn\n      neighbor EVPN activate\n   !\n   address-family ipv4\n      neighbor SPINES activate\n      network {d['lo0']}/32\n!\nend\n"
    return c


def spine(name: str) -> str:
    d = SP[name]; p, j = d["pod"], d["j"]; k = k_of(p, j)
    c = ceos.header(LAB, name, d["mgmt"], GW) + ceos.BFD
    for x in (1, 2):
        c += f"interface Ethernet{x}\n   description ss{x}\n   mtu 9214\n   no switchport\n   ip address 10.1.{x}.{2 * (k - 1) + 1}/31\n!\n"
    for n in LEAVES:
        c += f"interface Ethernet{2 + n}\n   description p{p}l{n} (unnumbered)\n   mtu 9214\n   no switchport\n   ipv6 enable\n   ipv6 nd ra interval 5\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\nip routing\nip routing ipv6 interfaces\n! unnumbered peers are discovered from IPv6 RAs, which need IPv6 routing on\nipv6 unicast-routing\n!\n"
    c += f"""router bgp {d['asn']}
   router-id {d['lo0']}
   no bgp default ipv4-unicast
   maximum-paths 8 ecmp 8
   neighbor SUPER peer group
   neighbor SUPER remote-as 65000
   neighbor SUPER bfd
   neighbor SUPER send-community
   neighbor LEAFS peer group
   neighbor LEAFS send-community
   neighbor EVPN-SUPER peer group
   neighbor EVPN-SUPER remote-as 65000
   neighbor EVPN-SUPER update-source Loopback0
   neighbor EVPN-SUPER ebgp-multihop 3
   neighbor EVPN-SUPER next-hop-unchanged
   neighbor EVPN-SUPER send-community extended
   neighbor EVPN-LEAFS peer group
   neighbor EVPN-LEAFS update-source Loopback0
   neighbor EVPN-LEAFS ebgp-multihop 3
   neighbor EVPN-LEAFS next-hop-unchanged
   neighbor EVPN-LEAFS send-community extended
   neighbor 10.1.1.{2 * (k - 1)} peer group SUPER
   neighbor 10.1.2.{2 * (k - 1)} peer group SUPER
   neighbor 10.255.0.1 peer group EVPN-SUPER
   neighbor 10.255.0.2 peer group EVPN-SUPER
"""
    for n in LEAVES:
        ld = LF[f"p{p}l{n}"]
        c += (f"   neighbor interface Ethernet{2 + n} peer-group LEAFS remote-as {ld['asn']}\n"
              f"   neighbor {ld['lo0']} peer group EVPN-LEAFS\n   neighbor {ld['lo0']} remote-as {ld['asn']}\n")
    c += f"""   !
   address-family evpn
      neighbor EVPN-SUPER activate
      neighbor EVPN-LEAFS activate
   !
   address-family ipv4
      neighbor SUPER activate
      neighbor LEAFS activate
      neighbor LEAFS next-hop address-family ipv6 originate
      network {d['lo0']}/32
!
end
"""
    return c


def leaf(name: str) -> str:
    d = LF[name]; p, n = d["pod"], d["n"]
    c = ceos.header(LAB, name, d["mgmt"], GW)
    c += "vrf instance RED\n!\n"
    vl = vlans_of(p)
    c += "".join(f"vlan {v}\n   name RED-{v}\n!\n" for v in vl)
    for j in (1, 2):
        c += f"interface Ethernet{j}\n   description p{p}s{j} (unnumbered)\n   mtu 9214\n   no switchport\n   ipv6 enable\n   ipv6 nd ra interval 5\n!\n"
    hv, _ip, _gw = host_of(p, n)
    c += f"interface Ethernet3\n   description h{p}{n}\n   switchport access vlan {hv}\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\ninterface Loopback1\n   description VTEP\n   ip address {d['vtep']}/32\n!\n"
    c += "".join(f"interface Vlan{v}\n   mtu 9000\n   vrf RED\n   ip address virtual {gw}\n!\n" for v, (gw, _vni) in vl.items())
    c += "interface Vxlan1\n   vxlan source-interface Loopback1\n   vxlan udp-port 4789\n"
    c += "".join(f"   vxlan vlan {v} vni {vni}\n" for v, (_g, vni) in vl.items())
    c += "   vxlan vrf RED vni 50001\n!\nip virtual-router mac-address 00:1c:73:00:00:99\n!\n"
    c += "ip routing\nip routing ipv6 interfaces\n! unnumbered peers are discovered from IPv6 RAs, which need IPv6 routing on\nipv6 unicast-routing\nip routing vrf RED\n!\n"
    sasn = 65000 + 100 * p
    c += f"""router bgp {d['asn']}
   router-id {d['lo0']}
   no bgp default ipv4-unicast
   maximum-paths 8 ecmp 8
   neighbor SPINES peer group
   neighbor SPINES send-community
   neighbor interface Ethernet1 peer-group SPINES remote-as {sasn}
   neighbor interface Ethernet2 peer-group SPINES remote-as {sasn}
   neighbor EVPN peer group
   neighbor EVPN remote-as {sasn}
   neighbor EVPN update-source Loopback0
   neighbor EVPN ebgp-multihop 3
   neighbor EVPN send-community extended
   neighbor 10.255.{p}.1 peer group EVPN
   neighbor 10.255.{p}.2 peer group EVPN
"""
    for v, (_g, vni) in vl.items():
        c += f"   !\n   vlan {v}\n      rd {d['lo0']}:{vni}\n      route-target both {vni}:{vni}\n      redistribute learned\n"
    c += f"""   !
   address-family evpn
      neighbor EVPN activate
   !
   address-family ipv4
      neighbor SPINES activate
      neighbor SPINES next-hop address-family ipv6 originate
      network {d['lo0']}/32
      network {d['vtep']}/32
   !
   vrf RED
      rd {d['lo0']}:50001
      route-target import evpn 50001:50001
      route-target export evpn 50001:50001
      redistribute connected
!
end
"""
    return c


def topology() -> str:
    t = ceos.topo_header(LAB, f"{NET}.0/24",
                         "# 5-stage Clos on cEOS: ss1/ss2 (AS65000) - 3 pods x (2 spines AS65p00 + 4 leaves AS65p0n)\n"
                         "# spine<->leaf links are BGP UNNUMBERED (IPv6 link-local, RFC 5549); ss<->spine numbered /31")
    for nm, d in {**SS, **SP, **LF}.items():
        t += f"    {nm}: {{ kind: arista_ceos, mgmt-ipv4: {d['mgmt']}, startup-config: cfg/{nm}.cfg }}\n"
    for p in PODS:
        for n in LEAVES:
            hv, ip, gw = host_of(p, n)
            t += ceos.host_node(f"h{p}{n}", mg(100 + 10 * p + n), f"single {hv} {ip} {gw}")
    t += "  links:\n"
    for s, sd in SP.items():
        for x in (1, 2):
            t += f'    - endpoints: ["ss{x}:eth{k_of(sd["pod"], sd["j"])}", "{s}:eth{x}"]\n'
    for l, ld in LF.items():
        for j in (1, 2):
            t += f'    - endpoints: ["p{ld["pod"]}s{j}:eth{2 + ld["n"]}", "{l}:eth{j}"]\n'
        t += f'    - endpoints: ["h{ld["pod"]}{ld["n"]}:eth1", "{l}:eth3"]\n'
    return t


if __name__ == "__main__":
    sol, st = LAB_DIR / "configs" / "solution", LAB_DIR / "configs" / "start"
    for nm in SS:
        ceos.write(sol / f"{nm}.cfg", super_spine(nm))
    for nm in SP:
        ceos.write(sol / f"{nm}.cfg", spine(nm))
    for nm in LF:
        ceos.write(sol / f"{nm}.cfg", leaf(nm))
    # Scaffolding (intermediate lab): pods 1-2 and the super-spines' side towards them come pre-built;
    # the learner builds pod 3 and integrates it into the super-spine tier
    BUILT = (1, 2)
    for nm in SS:
        ceos.write(st / f"{nm}.cfg", ceos.prebuilt(super_spine(nm, BUILT), "pods 1-2 attached - you add pod 3"))
    for nm, d in {**SP, **LF}.items():
        if d["pod"] in BUILT:
            ceos.write(st / f"{nm}.cfg", ceos.prebuilt(spine(nm) if nm in SP else leaf(nm), f"pod {d['pod']}"))
        else:
            ceos.write(st / f"{nm}.cfg", ceos.start(LAB, nm, d["mgmt"], GW))
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=arista\nRAM_GB=34\nDESC="5-stage Clos: super-spine, 3 pods, BGP unnumbered (RFC 5549), RT filtering, scale"\n')
    print("generated", LAB, len(SS) + len(SP) + len(LF), "switches,", len(PODS) * len(LEAVES), "hosts")
