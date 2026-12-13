#!/usr/bin/env python3
"""Generate cvx-clos5 (Cumulus VX 5.12.1 / NVUE): a 5-stage Clos with 2 super-spines and 2 pods.

configs/nvue/<node>.sh is the reference solution as NVUE commands. configs/solution/*.yaml is NOT
hand written: common/cvx-build-solution.sh applies the scripts to a dev deployment and exports
`nv config show -o yaml` (LAB-QUIRKS C1, C11).

Design (RFC 7938 ASN scheme, BGP unnumbered everywhere, IPv4 + L2VPN-EVPN on one session, BFD):
  ss1/ss2     AS 65000, Lo 10.255.0.1/.2      swp1-4 -> p1s1, p1s2, p2s1, p2s2
  pod spines  pod1 AS 65100, pod2 AS 65200 (both spines of a pod share the ASN)
              p<p>s<s> Lo 10.255.<p>.25<s>     swp1 -> ss1, swp2 -> ss2, swp3-5 -> leaves 1-3 of the pod
  leaves      p<p>l<k> AS 65<p>0<k>, Lo/VTEP 10.255.<p>.<k>   swp1 -> pod spine 1, swp2 -> pod spine 2, swp3 -> host
  Tenants     VRF RED L3VNI 50001. VLAN 10 10.10.10.0/24 VNI 10010 on every leaf (stretched across pods);
              VLAN 110 10.11.0.0/24 VNI 10110 on pod-1 leaves 2-3; VLAN 210 10.12.0.0/24 VNI 10210 on pod-2 leaves 2-3.
              VRR anycast gateway .1, MAC 00:00:5e:00:01:01. RoCE lossless profile on every leaf.
"""
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402  (write / copy_host_script / host_node are vendor neutral)

LAB, NET = "cvx-clos5", "172.20.18"
IMG = "vrnetlab/nvidia_cumulus-vx:5.12.1"
PODS = (1, 2)
SS = {"ss1": ("10.255.0.1", 11), "ss2": ("10.255.0.2", 12)}
PSPINES = {f"p{p}s{s}": (p, s, f"10.255.{p}.25{s}", 20 + 10 * (p - 1) + s) for p in PODS for s in (1, 2)}
LEAVES = {f"p{p}l{k}": (p, k, 65000 + 100 * p + k, f"10.255.{p}.{k}", 20 + 10 * (p - 1) + 3 + k)
          for p in PODS for k in (1, 2, 3)}
# VLAN: (subnet, vni, leaves that carry it)
VLANS = {10: ("10.10.10", 10010, [l for l in LEAVES]),
         110: ("10.11.0", 10110, ["p1l2", "p1l3"]),
         210: ("10.12.0", 10210, ["p2l2", "p2l3"])}
HOSTS = {  # name: (vlan, ip, gw, mgmt, leaf)
    "h11": (10, "10.10.10.11/24", "10.10.10.1", 51, "p1l1"),
    "h12": (110, "10.11.0.12/24", "10.11.0.1", 52, "p1l2"),
    "h13": (110, "10.11.0.13/24", "10.11.0.1", 53, "p1l3"),
    "h21": (10, "10.10.10.21/24", "10.10.10.1", 54, "p2l1"),
    "h22": (210, "10.12.0.22/24", "10.12.0.1", 55, "p2l2"),
    "h23": (210, "10.12.0.23/24", "10.12.0.1", 56, "p2l3"),
}


def bgp_common(asn: int, lo: str, ports: str, neighbors) -> list:
    c = [f"nv set interface lo ip address {lo}/32",
         f"nv set interface {ports} type swp", f"nv set interface {ports} link mtu 9216",
         f"nv set router bgp autonomous-system {asn}", f"nv set router bgp router-id {lo}",
         "nv set evpn enable on",
         "nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on",
         "nv set vrf default router bgp address-family l2vpn-evpn enable on"]
    for i in neighbors:
        c += [f"nv set vrf default router bgp neighbor swp{i} remote-as external",
              f"nv set vrf default router bgp neighbor swp{i} bfd enable on",
              f"nv set vrf default router bgp neighbor swp{i} address-family l2vpn-evpn enable on"]
    return c


def nv_ss(name: str, pods=PODS) -> str:
    lo, _m = SS[name]
    n = 2 * len(pods)  # super-spine swp1-2 -> pod 1 spines, swp3-4 -> pod 2 spines
    return "\n".join([f"nv set system hostname {name}"] + bgp_common(65000, lo, f"swp1-{n}", range(1, n + 1))) + "\n"


def nv_pspine(name: str) -> str:
    p, _s, lo, _m = PSPINES[name]
    return "\n".join([f"nv set system hostname {name}"] + bgp_common(65000 + 100 * p, lo, "swp1-5", range(1, 6))) + "\n"


def nv_leaf(name: str) -> str:
    _p, k, asn, lo, _m = LEAVES[name]
    c = [f"nv set system hostname {name}"] + bgp_common(asn, lo, "swp1-2", (1, 2))
    c += [f"nv set nve vxlan source address {lo}", "nv set nve vxlan arp-nd-suppress on",
          "nv set vrf RED evpn vni 50001", "nv set vrf RED evpn enable on",
          f"nv set vrf RED router bgp autonomous-system {asn}", f"nv set vrf RED router bgp router-id {lo}",
          "nv set vrf RED router bgp address-family ipv4-unicast redistribute connected enable on",
          "nv set vrf RED router bgp address-family ipv4-unicast route-export to-evpn enable on",
          "nv set qos roce mode lossless"]  # RoCE: PFC prio 3 + ECN on TC 3 (config/show only on VX)
    for v, (net, vni, where) in VLANS.items():
        if name not in where:
            continue
        c += [f"nv set bridge domain br_default vlan {v} vni {vni}",
              f"nv set interface vlan{v} ip vrf RED",
              f"nv set interface vlan{v} ip address {net}.{240 + 10 * (_p - 1) + k}/24",
              f"nv set interface vlan{v} ip vrr address {net}.1/24",
              f"nv set interface vlan{v} ip vrr mac-address 00:00:5e:00:01:01",
              f"nv set interface vlan{v} ip vrr state up"]
    host_vlan = next(v for v, _ip, _gw, _m, leaf in HOSTS.values() if leaf == name)
    c += ["nv set interface swp3 type swp", "nv set interface swp3 link mtu 9216",
          f"nv set interface swp3 bridge domain br_default access {host_vlan}"]
    return "\n".join(c) + "\n"


def topology() -> str:
    t = f"""# {LAB} - GENERATED by tools/gen.py, edit the generator instead
# 5-stage Clos on NVIDIA Cumulus VX 5.12.1 (NVUE): 2 super-spines, 2 pods x (2 spines + 3 leaves),
# BGP unnumbered + EVPN on the same sessions, VLAN 10 stretched across pods, pod-local VLANs in VRF RED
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
    for n, m in [(n, v[-1]) for n, v in SS.items()] + [(n, v[-1]) for n, v in PSPINES.items()] + \
            [(n, v[-1]) for n, v in LEAVES.items()]:
        t += f'    {n}: {{ kind: nvidia_cumulusvx, mgmt-ipv4: {NET}.{m}, binds: [ "cfg/{n}.yaml:/config/startup.yaml" ] }}\n'
    for h, (v, ip, gw, m, _leaf) in HOSTS.items():
        t += ceos.host_node(h, f"{NET}.{m}", f"single {v} {ip} {gw}")
    t += "  links:\n"
    for si, ss in enumerate(SS, start=1):
        for i, ps in enumerate(PSPINES, start=1):
            t += f'    - endpoints: ["{ss}:swp{i}", "{ps}:swp{si}"]\n'
    for ps, (p, s, _lo, _m) in PSPINES.items():
        for k in (1, 2, 3):
            t += f'    - endpoints: ["{ps}:swp{2 + k}", "p{p}l{k}:swp{s}"]\n'
    for h, (*_r, leaf) in HOSTS.items():
        t += f'    - endpoints: ["{h}:eth1", "{leaf}:swp3"]\n'
    return t


if __name__ == "__main__":
    for n in SS:
        ceos.write(LAB_DIR / "configs" / "nvue" / f"{n}.sh", nv_ss(n))
    for n in PSPINES:
        ceos.write(LAB_DIR / "configs" / "nvue" / f"{n}.sh", nv_pspine(n))
    for n in LEAVES:
        ceos.write(LAB_DIR / "configs" / "nvue" / f"{n}.sh", nv_leaf(n))
    # Scaffolding (intermediate lab): pod 1 and the super-spines' side towards it come pre-built; the learner
    # builds pod 2. configs/nvue-start/ holds those scripts; `common/cvx-build-solution.sh cvx-clos5 start`
    # exports them to configs/start/*.yaml (an existing export is never overwritten here)
    BUILT = (1,)
    for n in SS:
        ceos.write(LAB_DIR / "configs" / "nvue-start" / f"{n}.sh", nv_ss(n, BUILT))
    for n in PSPINES:
        if PSPINES[n][0] in BUILT:
            ceos.write(LAB_DIR / "configs" / "nvue-start" / f"{n}.sh", nv_pspine(n))
    for n in LEAVES:
        if LEAVES[n][0] in BUILT:
            ceos.write(LAB_DIR / "configs" / "nvue-start" / f"{n}.sh", nv_leaf(n))
    for n in [*SS, *PSPINES, *LEAVES]:  # blank start: hostname only (management is set up by vrnetlab)
        f = LAB_DIR / "configs" / "start" / f"{n}.yaml"
        scaffolded = (LAB_DIR / "configs" / "nvue-start" / f"{n}.sh").exists()
        if not (scaffolded and f.exists() and f.stat().st_size > 200):
            ceos.write(f, f"- set:\n    system:\n      hostname: {n}\n")
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=nvidia\nRAM_GB=30\nDESC="Cumulus NVUE 5-stage: super-spines, 2 pods, BGP unnumbered + EVPN, stretched and pod-local VNIs, RoCE"\n')
    print("generated", LAB)
