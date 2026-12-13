#!/usr/bin/env python3
"""Generate n9k-clos: classic Cisco NX-OS VXLAN EVPN fabric on N9Kv-lite 10.6.4.M.

  spine1/2  Lo0 10.255.0.1/.2, Lo254 anycast RP 10.254.254.1 (PIM anycast-RP), iBGP EVPN + MVPN route reflectors
  leaf1+2   vPC pair (peer-link Eth1/3-4, keepalive Eth1/6 in VRF KEEPALIVE), VTEP Lo1 10.254.1.1/.2 + secondary
            anycast 10.254.1.12, h1 on Po1 (vpc 1, Eth1/5)
  leaf3     single VTEP Lo1 10.254.1.3; Eth1/3 -> h2 (VLAN 10), Eth1/4 -> h3 (VLAN 20)
  border1   VTEP Lo1 10.254.1.5; Eth1/3 -> wan1 (FRR AS 65500) dot1q 100 (RED) / 200 (BLUE)
  Underlay  OSPF area 0 point-to-point /31s (spine<s> Eth1/<i> 10.0.<s>.<2(i-1)>/31, leaf side +1), PIM sparse-mode
  Overlay   iBGP AS 65000, l2vpn evpn + ipv4 mvpn (TRM); BUM via underlay multicast (VNI 10010 -> 239.1.1.10,
            10020 -> 239.1.1.20); L3VNI 50001 (VRF RED) TRM group 225.3.3.3, RP 10.10.99.1 anycast in VRF on each VTEP
  Tenants   VRF RED: VLAN 10 10.10.10.0/24 (VNI 10010), VLAN 20 10.10.20.0/24 (VNI 10020); anycast GW .1,
            MAC 0000.2222.3333; VRF BLUE (border only, WAN demo) L3VNI 50002
  QoS       RoCE classification + network-qos PFC cos 3 + ECN on q3 + PFC watchdog on leaves (config/show only)
"""
import re
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB_DIR.parent / "common"))
from gen import ceos  # noqa: E402  (write/copy_host_script are vendor neutral)

LAB, NET = "n9k-clos", "172.20.17"
IMG = "vrnetlab/cisco_n9kv:9300-lite-10.6.4.M"
# Without a saved boot variable a reloaded N9Kv stops at "loader >" (LAB-QUIRKS N6)
BOOT = "boot nxos bootflash:/nxos64-cs-lite.10.6.4.M.bin\n"
LEAVES = {  # name: (idx on spine, lo0, vtep)
    "leaf1": (1, "10.255.1.1", "10.254.1.1"), "leaf2": (2, "10.255.1.2", "10.254.1.2"),
    "leaf3": (3, "10.255.1.3", "10.254.1.3"), "border1": (4, "10.255.1.5", "10.254.1.5"),
}
SPINES = {"spine1": "10.255.0.1", "spine2": "10.255.0.2"}
MGMT = {"spine1": 11, "spine2": 12, "leaf1": 21, "leaf2": 22, "leaf3": 23, "border1": 31}

FEATURES = """feature bgp
feature ospf
feature pim
feature bfd
feature lacp
feature interface-vlan
feature vn-segment-vlan-based
feature nv overlay
nv overlay evpn
feature grpc
feature ngoam
"""


def p2p(s: int, i: int):
    return f"10.0.{s}.{2 * (i - 1)}", f"10.0.{s}.{2 * (i - 1) + 1}"


def underlay_if(name: str, ip: str, desc: str) -> str:
    return (f"interface {name}\n  description {desc}\n  no switchport\n  mtu 9216\n  ip address {ip}/31\n"
            "  ip ospf network point-to-point\n  ip router ospf UNDERLAY area 0.0.0.0\n  ip pim sparse-mode\n  no shutdown\n!\n")


def spine(name: str) -> str:
    s = int(name[-1]); lo0 = SPINES[name]
    c = f"hostname {name}\n" + BOOT + FEATURES + "!\n"
    c += f"router ospf UNDERLAY\n  router-id {lo0}\n!\n"
    c += ("ip pim rp-address 10.254.254.1 group-list 224.0.0.0/4\n"
          "ip pim anycast-rp 10.254.254.1 10.255.0.1\nip pim anycast-rp 10.254.254.1 10.255.0.2\n!\n")
    for leaf, (i, *_r) in LEAVES.items():
        c += underlay_if(f"Ethernet1/{i}", p2p(s, i)[0], leaf)
    c += (f"interface loopback0\n  ip address {lo0}/32\n  ip router ospf UNDERLAY area 0.0.0.0\n  ip pim sparse-mode\n!\n"
          "interface loopback254\n  description anycast RP\n  ip address 10.254.254.1/32\n  ip router ospf UNDERLAY area 0.0.0.0\n  ip pim sparse-mode\n!\n")
    c += f"router bgp 65000\n  router-id {lo0}\n  template peer VTEPS\n    remote-as 65000\n    update-source loopback0\n"
    c += ("    address-family l2vpn evpn\n      send-community\n      send-community extended\n      route-reflector-client\n"
          "    address-family ipv4 mvpn\n      send-community\n      send-community extended\n      route-reflector-client\n")
    for leaf, (_i, llo0, _v) in LEAVES.items():
        c += f"  neighbor {llo0}\n    inherit peer VTEPS\n    description {leaf}\n"
    return c + "!\n"


def vtep(name: str) -> str:
    i, lo0, vt = LEAVES[name]
    leaf = name.startswith("leaf"); vpc = name in ("leaf1", "leaf2"); border = name == "border1"
    c = f"hostname {name}\n" + BOOT + FEATURES + "feature ngmvpn\nfeature fabric forwarding\n"
    c += "feature vpc\n" if vpc else ""
    c += "!\nfabric forwarding anycast-gateway-mac 0000.2222.3333\n"
    c += "ip pim rp-address 10.254.254.1 group-list 224.0.0.0/4\nip multicast overlay-spt-only\n!\n"
    c += f"router ospf UNDERLAY\n  router-id {lo0}\n!\n"
    # tenant VRFs, L3VNI VLANs
    vrfs = {"RED": (50001, 3001)}
    if border:
        vrfs["BLUE"] = (50002, 3002)
    for v, (vni, vlan) in vrfs.items():
        c += f"vlan {vlan}\n  name L3VNI-{v}\n  vn-segment {vni}\n!\n"
        c += (f"vrf context {v}\n  vni {vni}\n  ip pim rp-address 10.10.99.1 group-list 224.0.0.0/4\n  rd auto\n"
              "  address-family ipv4 unicast\n    route-target both auto\n    route-target both auto evpn\n    route-target both auto mvpn\n!\n")
    if leaf:
        c += "vlan 10\n  name RED-10\n  vn-segment 10010\n!\n"
        # VLAN 20 lives on leaf3 only, so multicast to h3 must be routed by TRM, not bridged from another leaf
        if name == "leaf3":
            c += "vlan 20\n  name RED-20\n  vn-segment 10020\n!\n"
    # RoCE QoS (config/show only on N9Kv)
    if leaf:
        c += """class-map type qos match-any ROCE
  match dscp 26
class-map type qos match-any CNP
  match dscp 48
policy-map type qos QOS-ROCE-IN
  class ROCE
    set qos-group 3
  class CNP
    set qos-group 7
policy-map type network-qos NQ-ROCE
  class type network-qos c-8q-nq3
    pause pfc-cos 3
    mtu 9216
  class type network-qos c-8q-nq-default
    mtu 9216
policy-map type queuing Q-ROCE-OUT
  class type queuing c-out-8q-q7
    priority level 1
  class type queuing c-out-8q-q3
    bandwidth remaining percent 50
    random-detect minimum-threshold 150 kbytes maximum-threshold 3000 kbytes drop-probability 7 weight 0 ecn
  class type queuing c-out-8q-q-default
    bandwidth remaining percent 50
system qos
  service-policy type network-qos NQ-ROCE
  service-policy type queuing output Q-ROCE-OUT
priority-flow-control watch-dog-interval on
!
"""
    # underlay
    for s in (1, 2):
        c += underlay_if(f"Ethernet1/{s}", p2p(s, i)[1], f"spine{s}")
    c += (f"interface loopback0\n  ip address {lo0}/32\n  ip router ospf UNDERLAY area 0.0.0.0\n  ip pim sparse-mode\n!\n"
          f"interface loopback1\n  description VTEP\n  ip address {vt}/32\n")
    if vpc:
        c += "  ip address 10.254.1.12/32 secondary\n"
    c += "  ip router ospf UNDERLAY area 0.0.0.0\n  ip pim sparse-mode\n!\n"
    for v, (vni, vlan) in vrfs.items():
        c += f"interface Vlan{vlan}\n  no shutdown\n  vrf member {v}\n  ip forward\n  ip pim sparse-mode\n  mtu 9216\n!\n"
        c += f"interface loopback{90 + list(vrfs).index(v)}\n  description TRM anycast RP {v}\n  vrf member {v}\n  ip address 10.10.99.1/32\n  ip pim sparse-mode\n!\n"
    if leaf:
        for v, gw in ((10, "10.10.10.1/24"), (20, "10.10.20.1/24")):
            if v == 20 and name != "leaf3":
                continue
            # N9Kv-lite never punts IGMP from front-panel ports (LAB-QUIRKS N8): a static join stands in for h3
            igmp = "  ip igmp static-oif 226.1.1.1\n" if v == 20 else ""
            c += (f"interface Vlan{v}\n  no shutdown\n  vrf member RED\n  ip address {gw}\n  ip pim sparse-mode\n{igmp}  mtu 9000\n"
                  "  fabric forwarding mode anycast-gateway\n!\n")
    if vpc:
        peer_ka = "10.199.0.1" if name == "leaf1" else "10.199.0.0"
        me_ka = "10.199.0.0" if name == "leaf1" else "10.199.0.1"
        c += f"""vrf context KEEPALIVE
!
interface Ethernet1/6
  description vPC peer-keepalive
  no switchport
  vrf member KEEPALIVE
  ip address {me_ka}/31
  no shutdown
!
vpc domain 10
  peer-switch
  role priority {100 if name == 'leaf1' else 200}
  peer-keepalive destination {peer_ka} source {me_ka} vrf KEEPALIVE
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
  description h1
  switchport
  switchport access vlan 10
  mtu 9216
  service-policy type qos input QOS-ROCE-IN
  priority-flow-control mode on
  vpc 1
!
interface Ethernet1/5
  description h1
  switchport
  switchport access vlan 10
  mtu 9216
  priority-flow-control mode on
  channel-group 1 mode active
  no shutdown
!
"""
    if name == "leaf3":
        for port, (v, h) in {"Ethernet1/3": (10, "h2"), "Ethernet1/4": (20, "h3")}.items():
            c += (f"interface {port}\n  description {h}\n  switchport\n  switchport access vlan {v}\n  mtu 9216\n"
                  "  service-policy type qos input QOS-ROCE-IN\n  priority-flow-control mode on\n  no shutdown\n!\n")
    if border:
        c += "interface Ethernet1/3\n  description wan1\n  no switchport\n  mtu 9216\n  no shutdown\n!\n"
        for sub, (v, me) in {100: ("RED", "10.100.1.0"), 200: ("BLUE", "10.100.2.0")}.items():
            c += f"interface Ethernet1/3.{sub}\n  encapsulation dot1q {sub}\n  vrf member {v}\n  ip address {me}/31\n  no shutdown\n!\n"
    # NVE
    c += "interface nve1\n  no shutdown\n  host-reachability protocol bgp\n  source-interface loopback1\n"
    if vpc:
        c += "  advertise virtual-rmac\n"
    if leaf:
        c += "  member vni 10010\n    mcast-group 239.1.1.10\n"
        if name == "leaf3":
            c += "  member vni 10020\n    mcast-group 239.1.1.20\n"
    for v, (vni, _vlan) in vrfs.items():
        c += f"  member vni {vni} associate-vrf\n    mcast-group 225.3.3.{list(vrfs).index(v) + 3}\n"
    c += "!\n"
    # BGP
    c += f"router bgp 65000\n  router-id {lo0}\n"
    c += "  address-family l2vpn evpn\n" + ("    advertise-pip\n" if vpc else "")
    for slo in SPINES.values():
        c += (f"  neighbor {slo}\n    remote-as 65000\n    update-source loopback0\n"
              "    address-family l2vpn evpn\n      send-community\n      send-community extended\n"
              "    address-family ipv4 mvpn\n      send-community\n      send-community extended\n")
    for v in vrfs:
        c += f"  vrf {v}\n    address-family ipv4 unicast\n      advertise l2vpn evpn\n      redistribute direct route-map ALL\n"
        if border:
            peer = {"RED": "10.100.1.1", "BLUE": "10.100.2.1"}[v]
            c += f"    neighbor {peer}\n      remote-as 65500\n      address-family ipv4 unicast\n"
    if leaf:
        c += "evpn\n  vni 10010 l2\n    rd auto\n    route-target import auto\n    route-target export auto\n"
        if name == "leaf3":
            c += "  vni 10020 l2\n    rd auto\n    route-target import auto\n    route-target export auto\n"
    c += "route-map ALL permit 10\n!\n"
    return c


WAN_FRR = """! wan1 - provider edge (FRR, AS 65500), pre-configured; border1 Ethernet1/3.100 (RED) / .200 (BLUE)
frr defaults datacenter
hostname wan1
log stdout informational
service integrated-vtysh-config
!
router bgp 65500 vrf RED
 no bgp ebgp-requires-policy
 neighbor 10.100.1.0 remote-as 65000
 address-family ipv4 unicast
  network 198.51.100.0/24
  neighbor 10.100.1.0 default-originate
 exit-address-family
exit
!
router bgp 65500 vrf BLUE
 no bgp ebgp-requires-policy
 neighbor 10.100.2.0 remote-as 65000
 address-family ipv4 unicast
  network 203.0.113.0/24
  neighbor 10.100.2.0 default-originate
 exit-address-family
exit
"""


# Scaffolding (intermediate+ lab): the start pre-builds the OSPF underlay, loopbacks, vPC and host ports, so the
# hands-on work is the NX-OS overlay: PIM/anycast RP, VNIs, NVE + multicast BUM, IRB, anycast VTEP, TRM,
# border VRF-lite and RoCE QoS
KEEP = re.compile(r"^(hostname|boot nxos|feature |nv overlay|router ospf|vrf context KEEPALIVE|vpc domain|"
                  r"interface (Ethernet1/[1-6](-4)?|loopback[01]|port-channel1|port-channel10)$|vlan (10|20)$)")
DROP_SUB = re.compile(r"^\s+(ip pim sparse-mode|ip address 10\.254\.1\.12/32 secondary|service-policy .*|vn-segment .*)$")


def start_of(cfg: str) -> str:
    out, keep = [], False
    for line in cfg.splitlines():
        if line == "!" or not line.startswith(" "):
            keep = bool(KEEP.match(line)) if line != "!" else keep
            if line == "!":
                if keep:
                    out.append(line)
                keep = False
                continue
        if keep and not DROP_SUB.match(line):
            out.append(line)
    return "\n".join(out) + "\n"


def topology() -> str:
    t = f"""# {LAB} - GENERATED by tools/gen.py, edit the generator instead
# Cisco NX-OS VXLAN EVPN: OSPF + PIM underlay, iBGP EVPN/MVPN with spine RRs, multicast BUM, TRM, vPC, border VRF-lite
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
    for n, o in MGMT.items():
        t += f"    {n}: {{ kind: cisco_n9kv, mgmt-ipv4: {NET}.{o}, startup-config: cfg/{n}.cfg }}\n"
    t += (f"    wan1:\n      kind: linux\n      image: \"quay.io/frrouting/frr:10.2.1\"\n      mgmt-ipv4: {NET}.41\n"
          "      binds:\n        - hosts/wan1/daemons:/etc/frr/daemons\n        - hosts/wan1/frr.conf:/etc/frr/frr.conf\n"
          "        - hosts/wan1/net.sh:/net.sh:ro\n      exec: [ \"sh /net.sh\" ]\n")
    for h, (mode, ip, gw, m) in {"h1": ("lacp", "10.10.10.11/24", "10.10.10.1", 51), "h2": ("single", "10.10.10.13/24", "10.10.10.1", 52),
                                 "h3": ("single", "10.10.20.13/24", "10.10.20.1", 53)}.items():
        t += ceos.host_node(h, f"{NET}.{m}", f"{mode} 0 {ip} {gw}")
    t += "  links:\n"
    for s in (1, 2):
        for leaf, (i, *_r) in LEAVES.items():
            t += f'    - endpoints: ["spine{s}:eth{i}", "{leaf}:eth{s}"]\n'
    t += ('    - endpoints: ["leaf1:eth3", "leaf2:eth3"]\n    - endpoints: ["leaf1:eth4", "leaf2:eth4"]\n'
          '    - endpoints: ["leaf1:eth6", "leaf2:eth6"]\n'
          '    - endpoints: ["h1:eth1", "leaf1:eth5"]\n    - endpoints: ["h1:eth2", "leaf2:eth5"]\n'
          '    - endpoints: ["h2:eth1", "leaf3:eth3"]\n    - endpoints: ["h3:eth1", "leaf3:eth4"]\n'
          '    - endpoints: ["border1:eth3", "wan1:eth1"]\n')
    return t


if __name__ == "__main__":
    import shutil
    for n in SPINES:
        ceos.write(LAB_DIR / "configs" / "solution" / f"{n}.cfg", spine(n))
    for n in LEAVES:
        ceos.write(LAB_DIR / "configs" / "solution" / f"{n}.cfg", vtep(n))
    for n in MGMT:  # blank start: hostname + boot variable only (vrnetlab/containerlab handle mgmt0 + admin user)
        full = spine(n) if n in SPINES else vtep(n)
        ceos.write(LAB_DIR / "configs" / "start" / f"{n}.cfg", start_of(full))
    ceos.write(LAB_DIR / "topo.clab.yml", topology())
    ceos.copy_host_script(LAB_DIR)
    ceos.write(LAB_DIR / "hosts" / "wan1" / "frr.conf", WAN_FRR)
    shutil.copyfile(LAB_DIR.parent / "cvx-clos3" / "hosts" / "wan1" / "net.sh", LAB_DIR / "hosts" / "wan1" / "net.sh")
    shutil.copyfile(LAB_DIR.parent / "ceos-clos3" / "hosts" / "wan1" / "daemons", LAB_DIR / "hosts" / "wan1" / "daemons")
    ceos.write(LAB_DIR / "lab.env", 'VENDOR=cisco\nRAM_GB=55\nDESC="NX-OS VXLAN EVPN: OSPF+PIM underlay, multicast BUM, TRM, vPC, iBGP RR, border VRF-lite, RoCE QoS"\nREADY_TIMEOUT=1200\n')
    print("generated", LAB)
