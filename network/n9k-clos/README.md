---
summary: n9k-clos is a classic Cisco NX-OS VXLAN EVPN fabric on N9Kv-lite 10.6.4.M (6 switches, FRR WAN, 3 hosts). Tasks cover the OSPF + PIM underlay, iBGP EVPN with spine route reflectors, multicast BUM, vPC with an anycast VTEP, symmetric IRB, TRM, border VRF-lite and RoCE QoS.
last_verified: 2026-12-13
---
# n9k-clos: NX-OS VXLAN EVPN, the "Cisco way" (N9Kv)

Start with `/fabric-tutor` (the tutor brings this lab up when a topic needs it) or with `/lab-up n9k-clos`.

To reach a device, run `lab console <node>` inside `wsl -d Containerlab`. Log in as `admin` / `admin`.

The lab needs about 55 GB RAM. The N9Kv VMs take **10–15 min** to boot; if a console config push hangs, `lab up` re-pushes that node over SSH by itself.

## Topology
```mermaid
flowchart TB
  subgraph SP["Spines · route reflectors + anycast RP · each links to every switch below"]
    direction LR
    spine1 ~~~ spine2
  end
  subgraph VPC["vPC pair · anycast VTEP 10.254.1.12"]
    direction LR
    leaf1 <-- "peer-link Eth1/3-4 · keepalive Eth1/6" --> leaf2
  end
  SP --- VPC
  SP --- leaf3
  SP --- border1
  VPC -- "vPC 1 · LACP" --- h1
  leaf3 -- "Eth1/3" --- h2
  leaf3 -- "Eth1/4" --- h3
  border1 -- "Eth1/3 · dot1q 100 RED / 200 BLUE" --- wan1["wan1 · FRR · AS 65500"]
```
| Link | Addressing |
|---|---|
| spine*s* Eth1/*i* ↔ leaf/border Eth1/*s* | 10.0.*s*.(2·(*i*−1))/31 on the spine, +1 on the leaf. *i* = 1 leaf1, 2 leaf2, 3 leaf3, 4 border1 |
| leaf1 ↔ leaf2 Eth1/3-4 | vPC peer-link (Po10) |
| leaf1 ↔ leaf2 Eth1/6 | vPC keepalive, VRF KEEPALIVE 10.199.0.0/31 |
| border1 Eth1/3 ↔ wan1 | .100 = RED 10.100.1.0/31, .200 = BLUE 10.100.2.0/31 (wan1 = .1) |

## Plan (yours to implement)
| Item | Value |
|---|---|
| Loopback0 (router-id, BGP source) | spine1/2 10.255.0.1/.2 · leaf1–3 10.255.1.1–.3 · border1 10.255.1.5 |
| Loopback1 (VTEP) | leaf1 10.254.1.1, leaf2 .2, both with **secondary 10.254.1.12** (vPC anycast VTEP) · leaf3 .3 · border1 .5 |
| Underlay | OSPF `UNDERLAY` area 0, point-to-point; PIM sparse-mode on every fabric link and loopback |
| Rendezvous point | anycast RP 10.254.254.1 (Loopback254 on both spines, `ip pim anycast-rp`), groups 224.0.0.0/4. It must also cover the TRM group |
| Overlay | iBGP AS 65000, L2VPN EVPN + IPv4 MVPN, both spines are route reflectors |
| BUM | multicast: VNI 10010 → 239.1.1.10, VNI 10020 → 239.1.1.20 |
| Tenants | VRF **RED** L3VNI 50001 (VLAN 3001): VLAN 10 10.10.10.0/24 (VNI 10010), VLAN 20 10.10.20.0/24 (VNI 10020, **leaf3 only**) · VRF **BLUE** L3VNI 50002 (border only) |
| Anycast gateway | .1 in every subnet, `fabric forwarding anycast-gateway-mac 0000.2222.3333` |
| TRM | VRF RED: L3VNI group 225.3.3.3, tenant RP 10.10.99.1 (anycast loopback on every VTEP). N9Kv-lite ignores IGMP from hosts, so h3's membership is configured as `ip igmp static-oif 226.1.1.1` on leaf3 Vlan20 |
| vPC | domain 10, peer-gateway, `advertise virtual-rmac` + `advertise-pip` |
| North-south | border1 eBGP per VRF to wan1 (AS 65500), default route into EVPN |
| RoCE QoS | DSCP 26 → qos-group 3 no-drop (PFC CoS 3), DSCP 48 (CNP) → qos-group 7 |
| MTU | fabric 9216, host-facing 9000 / 9216 |
| Boot | every config keeps `boot nxos bootflash:/nxos64-cs-lite.10.6.4.M.bin`. Without it a reload stops at `loader >` |

## Hosts (pre-configured; don't change them)
| Host | Attached | Bond | IP / GW | VLAN |
|---|---|---|---|---|
| h1 | leaf1 Eth1/5 + leaf2 Eth1/5 | LACP (vPC 1) | 10.10.10.11/24 → .1 | 10 |
| h2 | leaf3 Eth1/3 | — | 10.10.10.13/24 → .1 | 10 |
| h3 | leaf3 Eth1/4 | — | 10.10.20.13/24 → .1 | 20 |
| wan1 | border1 Eth1/3 | — | RED "internet" 198.51.100.1, BLUE 203.0.113.1, default route per VRF | — |

## What's pre-configured (intermediate+ lab)
This lab is about the **NX-OS VXLAN EVPN overlay**, so the plumbing is already done:

| Pre-configured | You build |
|---|---|
| features, boot variable, all fabric interfaces with /31s, MTU, OSPF `UNDERLAY` and loopbacks (VTEP primary address only) | PIM sparse-mode and the anycast RP |
| vPC on leaf1/leaf2: keepalive, domain, peer-link Po10, vPC 1 to h1 | the anycast VTEP (secondary 10.254.1.12), `advertise virtual-rmac`, `advertise-pip` |
| host ports and VLANs 10/20 (without VNIs), border1's physical link to wan1 | VNIs, NVE with multicast groups, VRF RED/BLUE + L3VNIs, anycast gateways, iBGP EVPN/MVPN with the spine RRs, TRM, border VRF-lite, RoCE QoS |

Start by reading it (`show running-config`, `show ip ospf neighbors`, `show vpc brief`): the tutor will ask you to explain why the underlay is OSPF here.

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Underlay:** read the pre-built OSPF p2p underlay, then add PIM sparse-mode and the anycast RP on both spines | 4 OSPF and 4 PIM neighbors per spine; every VTEP sees RP 10.254.254.1; 8972-byte DF ping from each spine to a leaf |
| 2 | **EVPN overlay with RRs + multicast BUM** | spines reflect EVPN for 4 clients; leaf3's L2VNIs are Up on their groups; VTEPs discovered via BGP |
| 3 | **L2VNI + symmetric IRB** | h1 ↔ h2 bridged (also with an 8900-byte payload); h1 → h3 routed; host routes via the anycast VTEP |
| 4 | **vPC + anycast VTEP:** the vPC pair is pre-built; make both peers one VTEP | peer adjacency OK, keepalive alive, vPC 1 up and consistent on both, NVE sourced from secondary 10.254.1.12 |
| 5 | **North-south VRF-lite** | eBGP per VRF up on border1; RED reaches 198.51.100.1 and not 203.0.113.1; leaves get the default route via border1 |
| 6 | **TRM** | a multicast ping from h1 to 226.1.1.1 gets answers from h3; (S,G) built by ngmvpn |
| 7 | **RoCE QoS** (config + show only) | classifier and no-drop network-qos present and attached |
| 8 | *Explore:* ingress replication vs multicast, PIM BiDir, vPC fabric peering, `advertise-pip` on/off, Multi-Site (→ `n9k-multisite`) | discussed with the tutor |

Check your work with `/lab-check <task>` or `lab check all`.
