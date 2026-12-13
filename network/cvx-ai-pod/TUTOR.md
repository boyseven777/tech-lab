---
summary: TUTOR-ONLY notes for cvx-ai-pod. Do not show to the learner.
---
# cvx-ai-pod — tutor notes (spoilers)

| Task | Check | Subskills |
|---|---|---|
| 1 | `01-compute-fabric` | topology: rail-optimized, 3 vs 5-stage; underlay: BGP unnumbered |
| 2 | `02-ecmp` | underlay: ECMP; topology: non-blocking |
| 3 | `03-rails` | topology: rail-optimized; underlay: MTU |
| 4 | `04-front-end` | topology: roles (compute vs front-end), security: separation |
| 5 | `05-roce-lossless` | qos: lossless RoCEv2 (PFC + ECN), DSCP trust — mode C |
| 6 | `06-adaptive-routing` | underlay: DLB / adaptive routing — mode C + T |

## Scaffolding (advanced lab)
Compute switches start with their full fabric minus `COMMON_QOS` (RoCE lossless, adaptive routing); fe1/fe2 start hostname-only (`tools/gen.py` `nv(..., start=True)`, exported by `common/cvx-build-solution.sh cvx-ai-pod start`). Checks 01-03 pass at the start; 04-06 are the learner's. Ask why the front-end must not learn compute prefixes before the learner builds it.

## Diagnostic questions (NCP-AIN flavour)
1. A rail leaf has 4 × 400G down and 2 × 400G up here. Oversubscription? What would a real SU need for non-blocking?
2. Why are storage/checkpoint traffic and NCCL traffic kept on separate fabrics?
3. `nv set qos roce mode lossless` turns on PFC for priority 3. What happens to a PFC pause storm, and what does the watchdog do?
4. ECN marks at ~146 KB, PFC pauses later. Why that order? What does the NIC do with a CNP?
5. Adaptive routing reorders packets. Who must tolerate that, and why is it OK for RoCE on Spectrum-X/BlueField?

## Faults
| id | Symptom | Root cause |
|---|---|---|
| `roce-off-s1r3` | rail 3 SU1 retransmits under load | `qos roce` removed on s1r3 |
| `ss-uplink-s1sp1` | SU1→SU2 via s1sp1 slower | 2 of 4 super-spine sessions removed |
| `mtu-ss3` | large inter-SU transfers stall | ss3 MTU 1500 |
| `fe-svi-fe2` | SU2 storage unreachable, rails fine | fe2 VLAN 20 SVI removed |
