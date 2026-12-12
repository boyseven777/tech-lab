---
summary: ceos-dragonfly — minimal Dragonfly (3 groups x 3 routers, OSPF) on Arista cEOS to compare against the fat-tree/Clos labs: diameter, path diversity, global-link failure
last_verified: 2026-12-12
---
# ceos-dragonfly — Dragonfly vs fat-tree (Arista cEOS)

Start: `/fabric-tutor` or `/lab-up ceos-dragonfly`. ~15 GB RAM, ready in ~1 min. Devices: `lab console <node>`.

## Topology
```
      group 1                 group 2                 group 3
   r11 --- r12 ===========  r21 --- r22            r31 --- r32
     \     /     (global)     \     /                 \     /
      r13 ======================================== (global) ...
                               r23 ============ r32   (one global link per group pair)
```
| Link | Addresses |
|---|---|
| inside group g (full mesh): r<g>1-r<g>2 Et1-Et1, r<g>1-r<g>3 Et2-Et1, r<g>2-r<g>3 Et2-Et2 | 10.0.<g>.0/31, .2/31, .4/31 |
| global g1-g2 r12-r21, g1-g3 r13-r31, g2-g3 r23-r32 (Et3) | 10.0.100.0/31, .2/31, .4/31 |
| router r<g><i> | Lo0 10.255.<g>.<i>, Et4 → host h<g><i> 10.<g>.<i>.10/24 (gateway .1) |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | OSPF p2p everywhere (hosts and loopbacks passive) | every router has its local + global adjacencies |
| 2 | Any-to-any reachability | all host pairs ping |
| 3 | **Diameter:** prove the longest minimal path is local → global → local | traceroute crosses at most 4 routers |
| 4 | **Path diversity:** compare with `ceos-clos3` / `ceos-rail` | explain why a group pair has one path here and N paths in a Clos |
| 5 | *Explore:* what non-minimal (Valiant) routing would do, why HPC uses dragonflies and AI back-ends use fat-trees / rail-optimized Clos, cost per port vs bisection bandwidth | discussed with the tutor |
