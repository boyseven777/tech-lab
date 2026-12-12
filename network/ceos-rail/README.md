---
summary: ceos-rail — rail-optimized AI back-end fabric on Arista cEOS (2 SUs × 8 rail leaves, 8 spines, 16 GPU servers × 8 NICs); rail locality, 8-way ECMP, RoCEv2 source-port entropy, DSCP classification
last_verified: 2026-12-12
---
# ceos-rail — Rail-optimized AI fabric (Arista cEOS)

Start: `/fabric-tutor` or `/lab-up ceos-rail`. ~40 GB RAM, ready in ~4 min (40 containers, 256 links). Devices: `lab console <node>`.

## Topology
```
   spine1  spine2  spine3  spine4  spine5  spine6  spine7  spine8          (AS 65000, unnumbered to every leaf)
      \______\_______\_______\__ full mesh __/_______/_______/______/
   SU1: s1r1 s1r2 ... s1r8                SU2: s2r1 s2r2 ... s2r8          (rail leaf s<su>r<k>, AS 651<su><k>)
         |  each leaf Et1-8 -> NIC k of servers 1-8 of its SU
   g11..g18 (8 NICs each)                  g21..g28 (8 NICs each)          (GPU-server stand-ins)
```
| Item | Value |
|---|---|
| Rail leaf s<su>r<k> | Lo0 10.255.<su>.<k> · Et1-8 → servers (VLAN 10, SVI 10.<k>.<su>.254/24) · Et9-16 → spine1-8 |
| Spine n | Lo0 10.255.0.<n> · Et<(su−1)·8+k> → s<su>r<k> |
| Server g<su><j> NIC k | eth<k> 10.<k>.<su>.<j>/24, route 10.<k>.0.0/16 via its rail leaf |
| Underlay | eBGP, BGP unnumbered (RFC 5549) leaf ↔ spine, `maximum-paths 8` |
| RoCE marking | servers send RoCEv2-like UDP/4791 with `roce-gen` (DSCP 26 data, 48 CNP) |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Fabric:** every rail leaf unnumbered to all 8 spines | spines show 16 sessions, leaves 8 |
| 2 | **8-way ECMP** between SUs | a rail leaf has 8 next hops to the same rail in the other SU |
| 3 | **Rail locality:** explain and prove which hops each traffic type takes (same rail/same SU, same rail/other SU, *different* rail) | g11 ↔ g18 stays on one leaf; NIC k only talks on rail k |
| 4 | **Cross-SU** traffic with jumbo frames | 8900-byte DF ping g11 → g21 |
| 5 | **ECMP entropy:** RoCEv2 flows (UDP/4791) spread by source port, a single flow never sprays | `lab exec g11 "roce-gen 10.1.2.1 --count 2000 --sport-range 49152-53247"` and read the leaf's uplink counters |
| 6 | **RoCE classification:** trust DSCP on server ports, DSCP 26 → TC 3, 48 → TC 6 | effective map + trust on every server port |
| 7 | *Explore:* oversubscription/non-blocking math for this fabric, why "any-to-any" cross-rail traffic uses NVLink/PXN inside the server instead of the spines, PFC/ECN/DCQCN (config on `cvx-ai-pod`; cEOS-lab rejects PFC/ECN) | discussed with the tutor |
