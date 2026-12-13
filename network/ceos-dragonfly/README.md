---
summary: ceos-dragonfly — minimal Dragonfly (3 groups x 3 routers, OSPF) on Arista cEOS to compare against the fat-tree/Clos labs: diameter, path diversity, global-link failure
last_verified: 2026-12-12
---
# ceos-dragonfly — Dragonfly vs fat-tree (Arista cEOS)

Start: `/fabric-tutor` or `/lab-up ceos-dragonfly`. ~15 GB RAM, ready in ~1 min. Devices: `lab console <node>`.

## Topology
```mermaid
flowchart LR
  subgraph G1["Group 1"]
    direction TB
    r11["r11 · h11"] --- r12["r12 · h12"]
    r11 --- r13["r13 · h13"]
    r12 --- r13
  end
  subgraph G2["Group 2"]
    direction TB
    r21["r21 · h21"] --- r22["r22 · h22"]
    r21 --- r23["r23 · h23"]
    r22 --- r23
  end
  subgraph G3["Group 3"]
    direction TB
    r31["r31 · h31"] --- r32["r32 · h32"]
    r31 --- r33["r33 · h33"]
    r32 --- r33
  end
  r12 == "global" === r21
  r23 == "global" === r32
  r13 == "global" === r31
```
| Link | Addresses |
|---|---|
| inside group g (full mesh): r<g>1-r<g>2 Et1-Et1, r<g>1-r<g>3 Et2-Et1, r<g>2-r<g>3 Et2-Et2 | 10.0.<g>.0/31, .2/31, .4/31 |
| global g1-g2 r12-r21, g1-g3 r13-r31, g2-g3 r23-r32 (Et3) | 10.0.100.0/31, .2/31, .4/31 |
| router r<g><i> | Lo0 10.255.<g>.<i>, Et4 → host h<g><i> 10.<g>.<i>.10/24 (gateway .1) |

## What's pre-configured (intermediate lab)
This lab is about the **dragonfly topology**, so each group already works on its own:

| Pre-configured | You build |
|---|---|
| inside every group: the local links (Et1-2), host port (Et4), loopback and OSPF | the 3 global links (Et3 on r12, r21, r13, r31, r23, r32) and their OSPF adjacencies |

At the start every group is an island: hosts reach their own group only. Explain why before you add the global links.

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | OSPF p2p everywhere (hosts and loopbacks passive) | every router has its local + global adjacencies |
| 2 | Any-to-any reachability | all host pairs ping |
| 3 | **Diameter:** prove the longest minimal path is local → global → local | traceroute crosses at most 4 routers |
| 4 | **Path diversity:** compare with `ceos-clos3` / `ceos-rail` | explain why a group pair has one path here and N paths in a Clos |
| 5 | *Explore:* what non-minimal (Valiant) routing would do, why HPC uses dragonflies and AI back-ends use fat-trees / rail-optimized Clos, cost per port vs bisection bandwidth | discussed with the tutor |
