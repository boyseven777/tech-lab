#!/usr/bin/env python3
"""Generate ceos-dci: two EVPN-VXLAN sites joined over an IP WAN by EVPN gateways (Multi-Site,
RFC 9014-style domain gateways on Arista cEOS).

Site X in (A=10, B=20):  spine<X> AS 650X0 | leaf<X>1 650X1 | leaf<X>2 650X2 | bgw<X> 650X3
  P2P   spine Et1/2/3 -> leaf1/leaf2/bgw : 10.0.X.{0,2,4}/31 (spine even, peer odd)
  Lo0   spine 10.255.X.1 · leaf1 .11 · leaf2 .12 · bgw .13       Lo1 VTEP leaf1/leaf2/bgw 10.254.X.1{1,2,3}
WAN: wan1 (cEOS, AS 65100, Lo0 10.255.100.1): bgwA Et2 10.0.100.0/31 <-> wan1 Et1 .1 ; bgwB Et2 10.0.100.2/31 <-> wan1 Et2 .3
Only BGW loopbacks cross the WAN (VTEP hiding). EVPN: leaves <-> spine (local domain), bgw <-> spine
(local), bgwA <-> bgwB multihop over the WAN (remote domain); BGWs re-originate with next-hop-self.
VRF RED L3VNI 50001: VLAN 10 10.10.10.0/24 (VNI 10010) stretched (leaf<X>1 + both BGWs);
VLAN 20 10.10.20.0/24 (VNI 10020) site A leafA2 only; VLAN 30 10.10.30.0/24 (VNI 10030) site B leafB2 only.
"""
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402

LAB, NET, GW = "ceos-dci", "172.20.13", "172.20.13.1"
SITES = {"A": 10, "B": 20}
WAN_P2P = {"A": ("10.0.100.0", "10.0.100.1", 1), "B": ("10.0.100.2", "10.0.100.3", 2)}
VLANS = {10: ("10.10.10.1/24", 10010), 20: ("10.10.20.1/24", 10020), 30: ("10.10.30.1/24", 10030)}
SITE_LOCAL_VLAN = {"A": 20, "B": 30}
HOSTS = {"hA1": ("A", 1, 10, "10.10.10.11/24"), "hA2": ("A", 2, 20, "10.10.20.12/24"),
         "hB1": ("B", 1, 10, "10.10.10.21/24"), "hB2": ("B", 2, 30, "10.10.30.22/24")}


def ids(site: str):
    x = SITES[site]
    return {
        f"spine{site}": dict(asn=65000 + x, lo0=f"10.255.{x}.1", mgmt=f"{NET}.{x + 1}"),
        f"leaf{site}1": dict(asn=65000 + x + 1, lo0=f"10.255.{x}.11", vtep=f"10.254.{x}.11", idx=1, mgmt=f"{NET}.{x + 2}"),
        f"leaf{site}2": dict(asn=65000 + x + 2, lo0=f"10.255.{x}.12", vtep=f"10.254.{x}.12", idx=2, mgmt=f"{NET}.{x + 3}"),
        f"bgw{site}": dict(asn=65000 + x + 3, lo0=f"10.255.{x}.13", vtep=f"10.254.{x}.13", idx=3, mgmt=f"{NET}.{x + 4}"),
    }


ALL = {**ids("A"), **ids("B"), "wan1": dict(asn=65100, lo0="10.255.100.1", mgmt=f"{NET}.100")}


def p2p(site: str, idx: int):
    x = SITES[site]
    return f"10.0.{x}.{2 * (idx - 1)}", f"10.0.{x}.{2 * (idx - 1) + 1}"


def vlans_on(name: str, site: str) -> list[int]:
    if name.startswith("bgw"):
        return [10]
    return [10] if name.endswith("1") else [SITE_LOCAL_VLAN[site]]


def spine(site: str) -> str:
    n = f"spine{site}"; d = ALL[n]
    c = ceos.header(LAB, n, d["mgmt"], GW) + ceos.BFD
    peers = ids(site)
    for pn, pd in peers.items():
        if pn == n:
            continue
        mine, _ = p2p(site, pd["idx"])
        c += f"interface Ethernet{pd['idx']}\n   description {pn}\n   mtu 9214\n   no switchport\n   ip address {mine}/31\n!\n"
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
    for pn, pd in peers.items():
        if pn == n:
            continue
        _, peer = p2p(site, pd["idx"])
        c += (f"   neighbor {peer} peer group UNDERLAY\n   neighbor {peer} remote-as {pd['asn']}\n   neighbor {peer} description {pn}\n"
              f"   neighbor {pd['lo0']} peer group EVPN\n   neighbor {pd['lo0']} remote-as {pd['asn']}\n   neighbor {pd['lo0']} description {pn}-evpn\n")
    c += f"   !\n   address-family evpn\n      neighbor EVPN activate\n   !\n   address-family ipv4\n      neighbor UNDERLAY activate\n      network {d['lo0']}/32\n!\nend\n"
    return c


def vtep(name: str, site: str) -> str:
    d = ALL[name]; sp = ALL[f"spine{site}"]; bgw = name.startswith("bgw")
    c = ceos.header(LAB, name, d["mgmt"], GW) + ceos.BFD
    c += "vrf instance RED\n!\n"
    vl = vlans_on(name, site)
    c += "".join(f"vlan {v}\n   name RED-{v}\n!\n" for v in vl)
    _, mine = p2p(site, d["idx"])
    c += f"interface Ethernet1\n   description spine{site}\n   mtu 9214\n   no switchport\n   ip address {mine}/31\n!\n"
    if bgw:
        me, wan, _p = WAN_P2P[site]
        c += f"interface Ethernet2\n   description wan1\n   mtu 9214\n   no switchport\n   ip address {me}/31\n!\n"
    else:
        h = [h for h, (s, i, *_r) in HOSTS.items() if s == site and i == d["idx"]][0]
        c += f"interface Ethernet2\n   description {h}\n   switchport access vlan {vl[0]}\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\ninterface Loopback1\n   description VTEP\n   ip address {d['vtep']}/32\n!\n"
    if bgw:  # a VRF with no L3 interface stays inactive on EOS: no EVPN import, no type-5 re-origination
        c += f"interface Loopback100\n   description VRF RED anchor\n   vrf RED\n   ip address 10.255.1{SITES[site]}.13/32\n!\n"
    if not bgw:
        c += "".join(f"interface Vlan{v}\n   mtu 9000\n   vrf RED\n   ip address virtual {VLANS[v][0]}\n!\n" for v in vl)
    c += "interface Vxlan1\n   vxlan source-interface Loopback1\n   vxlan udp-port 4789\n"
    c += "".join(f"   vxlan vlan {v} vni {VLANS[v][1]}\n" for v in vl)
    c += "   vxlan vrf RED vni 50001\n!\nip virtual-router mac-address 00:1c:73:00:00:99\n!\nip routing\nip routing vrf RED\n!\n"
    if bgw:
        c += f"""ip prefix-list OWN-LOOPBACKS seq 10 permit {d['lo0']}/32
ip prefix-list OWN-LOOPBACKS seq 20 permit {d['vtep']}/32
!
route-map ONLY-OWN-LOOPBACKS permit 10
   match ip address prefix-list OWN-LOOPBACKS
!
"""
    c += f"""router bgp {d['asn']}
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
   neighbor {p2p(site, d['idx'])[0]} peer group SPINE
   neighbor {sp['lo0']} peer group EVPN
"""
    if bgw:
        other = "B" if site == "A" else "A"
        ob = ALL[f"bgw{other}"]
        _me, wan, _p = WAN_P2P[site]
        c += f"""   ! --- Multi-Site: WAN underlay carries only BGW loopbacks; site routes stay inside the site
   neighbor SPINE route-map ONLY-OWN-LOOPBACKS out
   neighbor {wan} remote-as 65100
   neighbor {wan} description wan1
   neighbor {wan} bfd
   neighbor {wan} route-map ONLY-OWN-LOOPBACKS out
   ! --- remote EVPN domain: the other site's BGW, multihop across the WAN
   neighbor EVPN-REMOTE peer group
   neighbor EVPN-REMOTE remote-as {ob['asn']}
   neighbor EVPN-REMOTE update-source Loopback0
   neighbor EVPN-REMOTE ebgp-multihop 5
   neighbor EVPN-REMOTE send-community extended
   neighbor {ob['lo0']} peer group EVPN-REMOTE
"""
    for v in vl:
        vni = VLANS[v][1]
        c += f"   !\n   vlan {v}\n      rd {d['lo0']}:{vni}\n      route-target both {vni}:{vni}\n      redistribute learned\n"
        if bgw:
            c += f"      rd evpn domain remote {d['lo0']}:{vni}\n      route-target import export evpn domain remote {vni}:{vni}\n"
    c += "   !\n   address-family evpn\n      neighbor EVPN activate\n"
    if bgw:
        c += (f"      neighbor EVPN-REMOTE activate\n      neighbor EVPN-REMOTE domain remote\n"
              f"      neighbor default next-hop-self received-evpn-routes route-type ip-prefix inter-domain\n"
              f"      domain identifier {d['asn']}:1\n      domain identifier {ALL['bgw' + ('B' if site == 'A' else 'A')]['asn']}:2 remote\n")
    c += "   !\n   address-family ipv4\n      neighbor SPINE activate\n"
    if bgw:
        c += f"      neighbor {WAN_P2P[site][1]} activate\n"
    c += f"      network {d['lo0']}/32\n      network {d['vtep']}/32\n"
    c += f"""   !
   vrf RED
      rd {d['lo0']}:50001
      route-target import evpn 50001:50001
      route-target export evpn 50001:50001
"""
    if bgw:
        c += f"      rd evpn domain remote {d['lo0']}:50001\n      route-target import export evpn domain remote 50001:50001\n"
    else:
        c += "      redistribute connected\n"
    c += "!\nend\n"
    return c


def bgw_start(name: str, site: str) -> str:
    """Scaffolded start for a BGW: a plain member of its site (site link, loopbacks, underlay + EVPN to the
    spine). The learner adds the WAN handoff, loopback filtering, Multi-Site domains and VTEP hiding."""
    d = ALL[name]; sp = ALL[f"spine{site}"]; me_site, mine = p2p(site, d["idx"])
    c = ceos.header(LAB, name, d["mgmt"], GW, "start config", "(pre-configured: site member only - you build the gateway)") + ceos.BFD
    c += f"interface Ethernet1\n   description spine{site}\n   mtu 9214\n   no switchport\n   ip address {mine}/31\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\ninterface Loopback1\n   description VTEP\n   ip address {d['vtep']}/32\n!\nip routing\n!\n"
    c += f"""router bgp {d['asn']}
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
   neighbor {me_site} peer group SPINE
   neighbor {sp['lo0']} peer group EVPN
   !
   address-family evpn
      neighbor EVPN activate
   !
   address-family ipv4
      neighbor SPINE activate
      network {d['lo0']}/32
      network {d['vtep']}/32
!
end
"""
    return c


def wan() -> str:
    d = ALL["wan1"]
    c = ceos.header(LAB, "wan1", d["mgmt"], GW) + ceos.BFD
    for s, (bg, me, port) in WAN_P2P.items():
        c += f"interface Ethernet{port}\n   description bgw{s}\n   mtu 9214\n   no switchport\n   ip address {me}/31\n!\n"
    c += f"interface Loopback0\n   ip address {d['lo0']}/32\n!\nip routing\n!\nrouter bgp 65100\n   router-id {d['lo0']}\n   no bgp default ipv4-unicast\n"
    for s, (bg, me, port) in WAN_P2P.items():
        c += f"   neighbor {bg} remote-as {ALL['bgw' + s]['asn']}\n   neighbor {bg} description bgw{s}\n   neighbor {bg} bfd\n"
    c += "   !\n   address-family ipv4\n"
    for s, (bg, *_r) in WAN_P2P.items():
        c += f"      neighbor {bg} activate\n"
    c += "!\nend\n"
    return c


def topology() -> str:
    t = ceos.topo_header(LAB, f"{NET}.0/24", "# Two EVPN sites (spine, 2 leaves, BGW each) joined over wan1 - EVPN Multi-Site / RFC 9014 gateways")
    for n, d in ALL.items():
        t += f"    {n}: {{ kind: arista_ceos, mgmt-ipv4: {d['mgmt']}, startup-config: cfg/{n}.cfg }}\n"
    for h, (s, i, v, ip) in HOSTS.items():
        t += ceos.host_node(h, f"{NET}.{150 + SITES[s] + i}", f"single {v} {ip} {VLANS[v][0].split('/')[0]}")
    t += "  links:\n"
    for s in SITES:
        for pn, pd in ids(s).items():
            if "idx" in pd:
                t += f'    - endpoints: ["spine{s}:eth{pd["idx"]}", "{pn}:eth1"]\n'
        t += f'    - endpoints: ["bgw{s}:eth2", "wan1:eth{WAN_P2P[s][2]}"]\n'
    for h, (s, i, _v, _ip) in HOSTS.items():
        t += f'    - endpoints: ["{h}:eth1", "leaf{s}{i}:eth2"]\n'
    return t


if __name__ == "__main__":
    sol, st = LAB_DIR / "configs" / "solution", LAB_DIR / "configs" / "start"
    for s in SITES:
        ceos.write(sol / f"spine{s}.cfg", spine(s))
        for n in (f"leaf{s}1", f"leaf{s}2", f"bgw{s}"):
            ceos.write(sol / f"{n}.cfg", vtep(n, s))
    ceos.write(sol / "wan1.cfg", wan())
    # Scaffolding (advanced lab): both site fabrics and the provider WAN come pre-built; the BGWs start as
    # plain site members, so the hands-on work is the DCI itself (tasks 2-5)
    for s_ in SITES:
        ceos.write(st / f"spine{s_}.cfg", ceos.prebuilt(spine(s_), "site fabric"))
        for n in (f"leaf{s_}1", f"leaf{s_}2"):
            ceos.write(st / f"{n}.cfg", ceos.prebuilt(vtep(n, s_), "site fabric"))
        ceos.write(st / f"bgw{s_}.cfg", bgw_start(f"bgw{s_}", s_))
    ceos.write(st / "wan1.cfg", ceos.prebuilt(wan(), "provider WAN - not yours to change"))
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=arista\nRAM_GB=18\nDESC="DCI: two EVPN sites, Multi-Site / RFC 9014 gateways, Multi-Pod vs Multi-Site, Inter-AS options"\n')
    print("generated", LAB, len(ALL), "switches")
