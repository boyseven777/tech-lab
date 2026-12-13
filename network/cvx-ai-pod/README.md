---
summary: cvx-ai-pod — NCP-AIN-style AI pod on NVIDIA Cumulus VX (NVUE): 3-tier rail-optimized compute fabric (2 SUs x 4 rails, SU spines, super-spines), separate front-end fabric, RoCE lossless profile, adaptive routing
last_verified: 2026-12-12
---
# cvx-ai-pod — AI pod: rail-optimized compute + front-end fabric (Cumulus VX)

Start: `/fabric-tutor` or `/lab-up cvx-ai-pod`. ~35 GB RAM (18 VMs), ready in ~4 min. Devices: `lab console <node>` (`cumulus` / `Clab123!`).

## Topology
```mermaid
flowchart TB
  subgraph SS["Super-spines · AS 65200"]
    direction LR
    ss1 ~~~ ss2 ~~~ ss3 ~~~ ss4
  end
  subgraph SU1S["SU1 spines · AS 65201"]
    direction LR
    s1sp1 ~~~ s1sp2
  end
  subgraph SU2S["SU2 spines · AS 65202"]
    direction LR
    s2sp1 ~~~ s2sp2
  end
  subgraph SU1R["SU1 rail leaves · AS 6521k"]
    direction LR
    s1r1 ~~~ s1r2 ~~~ s1r3 ~~~ s1r4
  end
  subgraph SU2R["SU2 rail leaves · AS 6522k"]
    direction LR
    s2r1 ~~~ s2r2 ~~~ s2r3 ~~~ s2r4
  end
  subgraph SU1G["SU1 servers"]
    direction LR
    g11 ~~~ g12 ~~~ g13 ~~~ g14
  end
  subgraph SU2G["SU2 servers"]
    direction LR
    g21 ~~~ g22 ~~~ g23 ~~~ g24
  end
  SS -- "every super-spine to every SU spine" --- SU1S
  SS --- SU2S
  SU1S -- "full mesh" --- SU1R
  SU2S -- "full mesh" --- SU2R
  SU1R -- "rail k ↔ NIC k" --- SU1G
  SU2R -- "rail k ↔ NIC k" --- SU2G
  SU1G -- "eth5" --- fe1["fe1 · front-end · AS 65291"]
  SU2G -- "eth5" --- fe2["fe2 · front-end · AS 65292"]
  fe1 === fe2
```
| Node | Ports |
|---|---|
| rail leaf s<su>r<k> | swp1-4 → NIC k of servers 1-4 (VLAN 10, SVI 10.<k>.<su>.254/24) · swp5-6 → s<su>sp1/sp2 |
| SU spine s<su>sp<n> | swp1-4 → rail leaves 1-4 · swp5-8 → ss1-4 |
| super-spine ss<m> | swp1-4 → s1sp1, s1sp2, s2sp1, s2sp2 |
| front-end fe<su> | swp1-4 → eth5 of SU servers (VLAN 20, SVI 172.31.<su>.254/24) · swp5-6 ↔ other fe |
| server g<su><j> | eth1-4 = rails 10.<k>.<su>.<j>/24 · eth5 = front-end 172.31.<su>.<j>/24 |

## What's pre-configured (advanced lab)
This lab is about **AI-fabric specifics**, so the compute fabric already forwards:

| Pre-configured | You build |
|---|---|
| all 16 compute switches (rail leaves, SU spines, super-spines): links, MTU, BGP unnumbered, BFD, rail subnets | the front-end fabric: fe1 and fe2 (they start with only a hostname) |
| | RoCE lossless on every compute switch and *not* on the front-end; adaptive routing on the compute fabric |

Tasks 1–3 are now read-and-prove tasks: explain and show what the compute fabric does before you change it.

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Read the compute fabric** (pre-configured): BGP unnumbered, 3 tiers, ASN plan | every tier has all its sessions |
| 2 | **ECMP** at both tiers | leaf → 2 SU spines, SU spine → 4 super-spines |
| 3 | **Rail traffic** inside and across SUs, jumbo frames | g11 ↔ g14 (one leaf), g11 ↔ g21 (5 hops), 8900-byte DF ping |
| 4 | **Front-end separation:** storage/mgmt on its own fabric | front-end works across SUs; neither fabric knows the other's prefixes |
| 5 | **RoCE lossless** on every compute switch, *not* on the front-end | `nv show qos roce`: PFC prio 3, ECN, trust (config/show only — VX has no Spectrum ASIC) |
| 6 | **Adaptive routing** on the compute fabric | `nv show router adaptive-routing` on (Spectrum-only behaviour; discuss what it would do) |
| 7 | *Explore:* why separate compute and front-end fabrics, oversubscription per tier, what PFC headroom depends on (cable length, MTU, speed), DCQCN reaction to CNPs, where NVIDIA Air / real Spectrum-X is needed | discussed with the tutor |
