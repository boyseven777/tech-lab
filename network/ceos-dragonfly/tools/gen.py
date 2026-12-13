#!/usr/bin/env python3
"""Generate ceos-dragonfly: a minimal Dragonfly (3 groups x 3 routers) on Arista cEOS, OSPF underlay.

  router r<g><i>  (group g, member i)  Lo0 10.255.<g>.<i>   host h<g><i> on Et4, subnet 10.<g>.<i>.0/24 (.1 = router)
  intra-group full mesh: r<g>1-r<g>2 (Et1-Et1, 10.0.<g>.0/31), r<g>1-r<g>3 (Et2-Et1, .2/31), r<g>2-r<g>3 (Et2-Et2, .4/31)
  one global link per group pair (Et3): g1-g2 r12-r21 10.0.100.0/31, g1-g3 r13-r31 .2/31, g2-g3 r23-r32 .4/31
  r11, r22, r33 have no global link. Diameter (minimal routing): local -> global -> local = 3 router hops.
"""
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402

LAB, NET, GW = "ceos-dragonfly", "172.20.15", "172.20.15.1"
G, I = (1, 2, 3), (1, 2, 3)
INTRA = {(1, 2): (1, 1, 0), (1, 3): (2, 1, 2), (2, 3): (2, 2, 4)}   # (a,b): (port on a, port on b, base)
GLOBAL = {(1, 2): ((1, 2), (2, 1), 0), (1, 3): ((1, 3), (3, 1), 2), (2, 3): ((2, 3), (3, 2), 4)}


def links_of(g: int, i: int):
    """(port, my_ip, peer_ip, peer_name) for every fabric link of router r<g><i>."""
    out = []
    for (a, b), (pa, pb, base) in INTRA.items():
        if i == a:
            out.append((pa, f"10.0.{g}.{base}", f"10.0.{g}.{base + 1}", f"r{g}{b}"))
        if i == b:
            out.append((pb, f"10.0.{g}.{base + 1}", f"10.0.{g}.{base}", f"r{g}{a}"))
    for (ga, gb), (ra, rb, base) in GLOBAL.items():
        if (g, i) == ra:
            out.append((3, f"10.0.100.{base}", f"10.0.100.{base + 1}", f"r{rb[0]}{rb[1]}"))
        if (g, i) == rb:
            out.append((3, f"10.0.100.{base + 1}", f"10.0.100.{base}", f"r{ra[0]}{ra[1]}"))
    return sorted(out)


def mgmt(g, i): return f"{NET}.{10 * g + i}"


def router(g: int, i: int, with_global: bool = True) -> str:
    n = f"r{g}{i}"
    c = ceos.header(LAB, n, mgmt(g, i), GW)
    for port, me, _peer, pn in links_of(g, i):
        if port == 3 and not with_global:
            continue
        kind = "global" if port == 3 else "local"
        c += (f"interface Ethernet{port}\n   description {kind} link to {pn}\n   mtu 9214\n   no switchport\n"
              f"   ip address {me}/31\n   ip ospf network point-to-point\n   ip ospf area 0.0.0.0\n!\n")
    c += (f"interface Ethernet4\n   description h{g}{i}\n   mtu 9214\n   no switchport\n   ip address 10.{g}.{i}.1/24\n   ip ospf area 0.0.0.0\n!\n"
          f"interface Loopback0\n   ip address 10.255.{g}.{i}/32\n   ip ospf area 0.0.0.0\n!\nip routing\n!\n"
          f"router ospf 1\n   router-id 10.255.{g}.{i}\n   passive-interface Ethernet4\n   passive-interface Loopback0\n   max-lsa 12000\n!\nend\n")
    return c


def topology() -> str:
    t = ceos.topo_header(LAB, f"{NET}.0/24", "# Dragonfly: 3 groups x 3 routers, full mesh inside a group, one global link per group pair, OSPF")
    for g in G:
        for i in I:
            t += f"    r{g}{i}: {{ kind: arista_ceos, mgmt-ipv4: {mgmt(g, i)}, startup-config: cfg/r{g}{i}.cfg }}\n"
    for g in G:
        for i in I:
            t += ceos.host_node(f"h{g}{i}", f"{NET}.{100 + 10 * g + i}", f"single 0 10.{g}.{i}.10/24 10.{g}.{i}.1")
    t += "  links:\n"
    for g in G:
        for (a, b), (pa, pb, _base) in INTRA.items():
            t += f'    - endpoints: ["r{g}{a}:eth{pa}", "r{g}{b}:eth{pb}"]\n'
    for (_ga, _gb), (ra, rb, _base) in GLOBAL.items():
        t += f'    - endpoints: ["r{ra[0]}{ra[1]}:eth3", "r{rb[0]}{rb[1]}:eth3"]\n'
    for g in G:
        for i in I:
            t += f'    - endpoints: ["h{g}{i}:eth1", "r{g}{i}:eth4"]\n'
    return t


if __name__ == "__main__":
    for g in G:
        for i in I:
            ceos.write(LAB_DIR / "configs" / "solution" / f"r{g}{i}.cfg", router(g, i))
            # Scaffolding (intermediate lab): every group works on its own (local links, hosts, OSPF);
            # the learner adds the global links that turn three islands into a dragonfly
            ceos.write(LAB_DIR / "configs" / "start" / f"r{g}{i}.cfg",
                       ceos.prebuilt(router(g, i, with_global=False), "local group - you add the global links"))
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=arista\nRAM_GB=16\nDESC="Dragonfly vs fat-tree: 3 groups x 3 routers, global links, diameter and path diversity"\n')
    print("generated", LAB)
