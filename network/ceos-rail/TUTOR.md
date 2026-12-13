---
summary: TUTOR-ONLY notes for ceos-rail — task→check map, diagnostic questions, misconceptions, faults. Do not show to the learner.
---
# ceos-rail — tutor notes (spoilers)

## Task → check → subskills
| Task | Check | Subskills |
|---|---|---|
| 1 | `01-fabric` | topology: rail-optimized; underlay: BGP unnumbered |
| 2 | `02-ecmp` | underlay: ECMP; topology: non-blocking |
| 3 | `03-rail-local` | topology: rail-optimized (rail locality, PXN) |
| 4 | `04-cross-su` | underlay: MTU; topology: SU scaling |
| 5 | `05-ecmp-entropy` | qos: ECMP polarization / entropy (H on cEOS — software data plane hashes on L4 ports) |
| 6 | `06-roce-classification` | qos: DSCP/CoS basics, RoCEv2 classes (mode C) |
| 7 | (discussion) | qos: lossless RoCEv2, packet spraying/flowlet (T), DLB (T) |

## Key facts
- Measured while building: 2000 packets with sport 49152–53247 hit all 8 uplinks; a fixed sport stays on one (per-flow hash).
- EOS default DSCP→TC map already sends 26 → 3 and 48 → 6; the explicit `qos map` lines are no-ops (don't appear in running-config).
- Cross-rail traffic (NIC1 → another server's NIC3) is *not* routed by the hosts here: each rail's /16 is pinned to its NIC. In real clusters NCCL's PXN moves data over NVLink to the GPU on the right rail first.

## Scaffolding (advanced lab)
Spines start complete. Leaves start with uplinks, loopback and BGP to the spines (`tools/gen.py` `leaf(..., full=False)`), without `maximum-paths`. Check 01's sessions pass at the start. Rail subnets, ECMP, entropy and DSCP are the learner's. With 16 leaves, insist the learner explains one leaf fully before replicating; ask why rail k's subnet sits only on rail-k leaves.

## Diagnostic questions
1. 8 servers × 8 × 400G NICs per SU, rail leaf with 8 × 400G up: what's the oversubscription? What if you double the SUs?
2. Why does RoCEv2 use a varying UDP source port, and what goes wrong with a single elephant flow per QP?
3. Same rail, different SU: how many hops? Different rail, same SU: why is that rare in practice?
4. What would packet spraying change, and what must the NIC then tolerate?
5. Where does PFC sit relative to ECN in a lossless design, and why is "PFC only" dangerous?

## Misconceptions
| Misconception | Probe |
|---|---|
| "More spines = more bandwidth for one flow" | per-flow hashing: one flow → one link |
| "Rail-optimized means rails never meet" | they meet at the spines (and in the server via NVLink/PXN) |
| "DSCP marking makes traffic lossless" | marking only classifies; lossless needs PFC on that class plus headroom |

## Faults
| id | Symptom | Root cause |
|---|---|---|
| `spine-uplink-s1r1` | SU1 rail 1 throughput uneven | s1r1 lost 4 of 8 uplinks (ECMP 4-way) |
| `maxpaths-s2r1` | SU2 rail 1 piles onto one spine | `maximum-paths 1` |
| `server-subnet-s1r6` | rail 6 cross-SU broken, intra-SU fine | `network 10.6.1.0/24` removed |
| `dscp-trust-s2r4` | no connectivity symptom — classification wrong | `qos trust dscp` removed on server ports |
