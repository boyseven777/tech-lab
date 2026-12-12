---
summary: cvx-ai-pod — NCP-AIN-style AI pod on NVIDIA Cumulus VX (NVUE): 3-tier rail-optimized compute fabric (2 SUs x 4 rails, SU spines, super-spines), separate front-end fabric, RoCE lossless profile, adaptive routing
last_verified: 2026-12-12
---
# cvx-ai-pod — AI pod: rail-optimized compute + front-end fabric (Cumulus VX)

Start: `/fabric-tutor` or `/lab-up cvx-ai-pod`. ~35 GB RAM (18 VMs), ready in ~4 min. Devices: `lab console <node>` (`cumulus` / `Clab123!`).

## Topology
```
                 ss1      ss2      ss3      ss4               super-spines (AS 65200)
            s1sp1  s1sp2                s2sp1  s2sp2           SU spines (AS 65201 / 65202)
       s1r1 s1r2 s1r3 s1r4         s2r1 s2r2 s2r3 s2r4         rail leaves (AS 652<su><rail>)
       g11 .. g14 (NIC k -> rail k)  g21 .. g24
          \__ eth5 __ fe1 ===== fe2 __ eth5 __/                 front-end fabric (AS 65291 / 65292)
```
| Node | Ports |
|---|---|
| rail leaf s<su>r<k> | swp1-4 → NIC k of servers 1-4 (VLAN 10, SVI 10.<k>.<su>.254/24) · swp5-6 → s<su>sp1/sp2 |
| SU spine s<su>sp<n> | swp1-4 → rail leaves 1-4 · swp5-8 → ss1-4 |
| super-spine ss<m> | swp1-4 → s1sp1, s1sp2, s2sp1, s2sp2 |
| front-end fe<su> | swp1-4 → eth5 of SU servers (VLAN 20, SVI 172.31.<su>.254/24) · swp5-6 ↔ other fe |
| server g<su><j> | eth1-4 = rails 10.<k>.<su>.<j>/24 · eth5 = front-end 172.31.<su>.<j>/24 |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Compute fabric**, BGP unnumbered, 3 tiers | every tier has all its sessions |
| 2 | **ECMP** at both tiers | leaf → 2 SU spines, SU spine → 4 super-spines |
| 3 | **Rail traffic** inside and across SUs, jumbo frames | g11 ↔ g14 (one leaf), g11 ↔ g21 (5 hops), 8900-byte DF ping |
| 4 | **Front-end separation:** storage/mgmt on its own fabric | front-end works across SUs; neither fabric knows the other's prefixes |
| 5 | **RoCE lossless** on every compute switch, *not* on the front-end | `nv show qos roce`: PFC prio 3, ECN, trust (config/show only — VX has no Spectrum ASIC) |
| 6 | **Adaptive routing** on the compute fabric | `nv show router adaptive-routing` on (Spectrum-only behaviour; discuss what it would do) |
| 7 | *Explore:* why separate compute and front-end fabrics, oversubscription per tier, what PFC headroom depends on (cable length, MTU, speed), DCQCN reaction to CNPs, where NVIDIA Air / real Spectrum-X is needed | discussed with the tutor |
