---
summary: ceos-rail — rail-optimized AI back-end fabric on Arista cEOS (2 SUs × 8 rail leaves, 8 spines, 16 GPU servers × 8 NICs); rail locality, 8-way ECMP, RoCEv2 source-port entropy, DSCP classification
last_verified: 2026-12-12
---
# ceos-rail — Rail-optimized AI fabric (Arista cEOS)

Start: `/fabric-tutor` or `/lab-up ceos-rail`. ~40 GB RAM, ready in ~4 min (40 containers, 256 links). Devices: `lab console <node>`.

## Topology
```mermaid
flowchart TB
  subgraph SP["Spines · AS 65000 · unnumbered to every rail leaf"]
    direction LR
    spine1 ~~~ spine2 ~~~ spine3 ~~~ spine4 ~~~ spine5 ~~~ spine6 ~~~ spine7 ~~~ spine8
  end
  subgraph SU1L["SU1 rail leaves · AS 6511k"]
    direction LR
    s1r1 ~~~ s1r2 ~~~ s1r3 ~~~ s1rx["s1r4 … s1r8"]
  end
  subgraph SU2L["SU2 rail leaves · AS 6512k"]
    direction LR
    s2r1 ~~~ s2r2 ~~~ s2r3 ~~~ s2rx["s2r4 … s2r8"]
  end
  subgraph SU1G["SU1 GPU servers · 8 NICs each"]
    direction LR
    g11 ~~~ g12 ~~~ g1x["g13 … g18"]
  end
  subgraph SU2G["SU2 GPU servers · 8 NICs each"]
    direction LR
    g21 ~~~ g22 ~~~ g2x["g23 … g28"]
  end
  SP --- SU1L
  SP --- SU2L
  SU1L -- "rail k ↔ NIC k of every server" --- SU1G
  SU2L -- "rail k ↔ NIC k of every server" --- SU2G
```
| Item | Value |
|---|---|
| Rail leaf s<su>r<k> | Lo0 10.255.<su>.<k> · Et1-8 → servers (VLAN 10, SVI 10.<k>.<su>.254/24) · Et9-16 → spine1-8 |
| Spine n | Lo0 10.255.0.<n> · Et<(su−1)·8+k> → s<su>r<k> |
| Server g<su><j> NIC k | eth<k> 10.<k>.<su>.<j>/24, route 10.<k>.0.0/16 via its rail leaf |
| Underlay | eBGP, BGP unnumbered (RFC 5549) leaf ↔ spine, `maximum-paths 8` |
| RoCE marking | servers send RoCEv2-like UDP/4791 with `roce-gen` (DSCP 26 data, 48 CNP) |

## What's pre-configured (advanced lab)
This lab is about **rail-optimized design**, so the plain Clos underneath is already running:

| Pre-configured | You build |
|---|---|
| all 8 spines, complete | each rail leaf's server side: VLAN 10, server ports Et1-8, the rail subnet SVI 10.*k*.*su*.254/24 and its `network` statement |
| every rail leaf's 8 unnumbered uplinks, loopback and BGP sessions to the spines | 8-way ECMP (`maximum-paths`), the rail-locality analysis, RoCE DSCP trust and maps |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Read the fabric** (pre-configured): every rail leaf unnumbered to all 8 spines; explain the ASN plan | spines show 16 sessions, leaves 8 |
| 2 | **8-way ECMP** between SUs | a rail leaf has 8 next hops to the same rail in the other SU |
| 3 | **Rail locality:** explain and prove which hops each traffic type takes (same rail/same SU, same rail/other SU, *different* rail) | g11 ↔ g18 stays on one leaf; NIC k only talks on rail k |
| 4 | **Cross-SU** traffic with jumbo frames | 8900-byte DF ping g11 → g21 |
| 5 | **ECMP entropy:** RoCEv2 flows (UDP/4791) spread by source port, a single flow never sprays | `lab exec g11 "roce-gen 10.1.2.1 --count 2000 --sport-range 49152-53247"` and read the leaf's uplink counters |
| 6 | **RoCE classification:** trust DSCP on server ports, DSCP 26 → TC 3, 48 → TC 6 | effective map + trust on every server port |
| 7 | *Explore:* oversubscription/non-blocking math for this fabric, why "any-to-any" cross-rail traffic uses NVLink/PXN inside the server instead of the spines, PFC/ECN/DCQCN (config on `cvx-ai-pod`; cEOS-lab rejects PFC/ECN) | discussed with the tutor |
