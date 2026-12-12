---
summary: ceos-clos3 — 3-stage leaf-spine on Arista cEOS 4.37.0F (8 switches, FRR WAN, nftables firewall, 6 hosts); tasks for underlay, EVPN-VXLAN, MLAG, ESI, north-south and service insertion
last_verified: 2026-12-12
---
# ceos-clos3 — 3-stage leaf-spine (Arista cEOS)

Start: `/fabric-tutor` (the tutor brings this lab up when a topic needs it) or `/lab-up ceos-clos3`.
Devices: `lab console <node>` inside `wsl -d Containerlab`. ~14 GB RAM, ready in ~1 min.

## Topology
```mermaid
flowchart TB
  subgraph SP["Spine layer · AS 65000 · each spine links to every switch below"]
    direction LR
    spine1 ~~~ spine2
  end
  subgraph MLAG["MLAG pair · AS 65101 · shared VTEP 10.255.2.12"]
    direction LR
    leaf1 <-- "peer-link Et3-4" --> leaf2
  end
  subgraph ESI["ESI all-active pair"]
    direction LR
    leaf3 ~~~ leaf4
  end
  subgraph BRD["Border pair"]
    direction LR
    border1 ~~~ border2
  end
  SP --- MLAG
  SP --- ESI
  SP --- BRD
  MLAG -- "LACP" --- h1
  MLAG -- "active-backup" --- h2
  leaf2 --- h6
  ESI -- "LACP" --- h3
  leaf3 --- h5
  leaf4 --- h4
  border1 -- "Et4 inside / Et5 outside" --- fw1["fw1 · nftables"]
  BRD -- "Et3 · dot1q 100 RED / 200 BLUE" --- wan1["wan1 · FRR · AS 65500"]
```
| Link | Local | Peer |
|---|---|---|
| spine1 Et1..Et6 | 10.0.1.0, .2, .4, .6, .8, .10 /31 | leaf1, leaf2, leaf3, leaf4, border1, border2 Et1 = .1, .3, .5, .7, .9, .11 |
| spine2 Et1..Et6 | 10.0.2.0 … .10 /31 | same leaves, Et2 = 10.0.2.1 … .11 |
| leaf1 Et3-4 ↔ leaf2 Et3-4 | MLAG peer-link | — |
| border1 Et3 / border2 Et3 | to wan1, 802.1Q 100 = RED, 200 = BLUE | border1 10.100.1.0/31 · 10.100.2.0/31 — border2 10.100.1.2/31 · 10.100.2.2/31 (wan1 = +1) |
| border1 Et4 / Et5 | fw1 inside (RED) / outside (BLUE) | 10.200.1.0/31 / 10.200.2.0/31 (fw1 = .1) |

## Plan (yours to implement)
| Item | Value |
|---|---|
| Loopback0 (router-id) | spine1/2 10.255.0.1/.2 · leaf1–4 10.255.1.1–.4 · border1/2 10.255.1.5/.6 |
| Loopback1 (VTEP) | leaf1+leaf2 **shared** 10.255.2.12 · leaf3 .3 · leaf4 .4 · border1 .5 · border2 .6 |
| ASN | spines 65000 · leaf1+leaf2 65101 · leaf3 65103 · leaf4 65104 · border1 65105 · border2 65106 |
| MTU | fabric 9214, hosts 9000 |
| Tenants | VRF **RED** L3VNI 50001: VLAN 10 10.10.10.0/24 (VNI 10010), VLAN 20 10.10.20.0/24 (VNI 10020) · VRF **BLUE** L3VNI 50002: VLAN 30 10.20.30.0/24 (VNI 10030) |
| Anycast gateway | .1 in every subnet, virtual MAC 00:1c:73:00:00:99 |
| Management | VRF `MGMT`, already configured — leave it alone |

## Hosts (pre-configured — don't change them)
| Host | Attached | Bond | IP / GW | VLAN |
|---|---|---|---|---|
| h1 | leaf1 Et5 + leaf2 Et5 | LACP | 10.10.10.11/24 → .1 | 10 |
| h2 | leaf1 Et6 + leaf2 Et6 | active-backup | 10.10.20.12/24 → .1 | 20 |
| h6 | leaf2 Et7 | — | 10.20.30.16/24 → .1 | 30 |
| h3 | leaf3 Et5 + leaf4 Et5 | LACP | 10.10.10.13/24 → .1 | 10 |
| h5 | leaf3 Et6 | — | 10.10.20.15/24 → .1 | 20 |
| h4 | leaf4 Et6 | — | 10.20.30.14/24 → .1 | 30 |
| wan1 | border1/2 Et3 | — | RED "internet" 198.51.100.1, BLUE 203.0.113.1, default route per VRF | — |
| fw1 | border1 Et4/Et5 | — | stateful: RED may open icmp, tcp/22, tcp/5201 to BLUE; BLUE may only reply | — |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Underlay:** routed fabric, no STP on fabric links, eBGP per the plan, BFD, ECMP, jumbo MTU | every leaf reaches every other VTEP over both spines; a 9000-byte don't-fragment ping between loopbacks works |
| 2 | **EVPN overlay:** EVPN sessions loopback-to-loopback between every VTEP and both spines | spines show 6 EVPN peers; type-3 routes from every VTEP |
| 3 | **L2VNI:** stretch VLAN 10 between the leaf pairs | h1 ↔ h3 ping; MAC of h3 learned behind a remote VTEP |
| 4 | **Symmetric IRB:** anycast gateways and L3VNIs for RED and BLUE | h1 → h5 and h4 → h6 ping; host/prefix routes arrive over EVPN |
| 5 | **MLAG + VXLAN:** leaf1/leaf2 as an MLAG pair sharing one VTEP | MLAG active, Po to h1 active-full, both leaves source VXLAN from 10.255.2.12 |
| 6 | **ESI all-active:** leaf3/leaf4 multihome h3 without MLAG | type-1 and type-4 routes for the segment, DF elected, h3's bond up on both |
| 7 | **North-south:** VRF-lite handoff from border1/2 to wan1 | RED reaches 198.51.100.1, BLUE reaches 203.0.113.1, neither reaches the other's |
| 8 | **Service insertion:** RED ↔ BLUE only through fw1 | h1 → h4 works through fw1; h4 → h1 is blocked |
| 9 | *Explore:* asymmetric IRB, flood-and-learn with a static flood list, OSPF/IS-IS underlay, DF preference, ACL at the edge, RT-1 mass withdrawal, MLAG split-brain | discussed with the tutor |
