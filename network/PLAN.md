---
summary: Approved build plan for the leaf-spine Containerlab curriculum (cEOS / Cumulus VX / N9Kv / multivendor) driven by the socratic-tutor skill
last_verified: 2026-12-12
status: approved — build in progress (hand over only when the whole catalog is verified)
---
# Leaf-Spine Lab Curriculum — Build Plan

## Decisions (owner, 2026-12-12)
| # | Decision |
|---|---|
| 1 | Curriculum = owner's 8-domain × 3-level matrix (below); every item marked **H** hands-on · **C** config/show only · **T** theory/design · **P** probe first, result recorded in `curriculum.md` |
| 2 | **One tutor session** (`socratic-tutor`) drives everything; labs are spun up/paused on demand by repo skills; **one lab running at a time** (+ optional add-ons) |
| 3 | When a topic exists on several vendors the tutor **always asks** which vendor lab to use |
| 4 | **Build and verify the whole catalog before hand-over** |
| 5 | Lab host = WSL distro **`Containerlab`** (Debian 12, user `clab`, containerlab 0.83.0, Docker 27.5); `.wslconfig` `memory=112GB`, `swap=16GB` → per-lab ceiling ~100 GB |
| 6 | RoCE: virtual data planes don't run PFC/ECN/DCQCN; lossless is taught as config + show + Linux emulation + theory (real RDMA → Proxmox CTs 311/312 or NVIDIA Air). WSL kernel has no `rdma_rxe` |
| 7 | gNMI, Ansible/Batfish/SuzieQ and ZTP run as lightweight add-on containers |

## Scaffolding by level (owner, 2026-12-13)
Basic labs start from scratch. The harder the lab, the more prerequisite layers its start configs pre-build, so the hands-on work lands on the lab's focus. Pre-built layers become "read and explain" tasks.

| Lab | Level | Pre-configured at start | You build (focus) | Status |
|---|---|---|---|---|
| `ceos-clos3`, `cvx-clos3` | Basic | management only | the whole 3-stage fabric | as built |
| `ceos-clos5` | Intermediate | pods 1–2 complete, super-spines toward pods 1–2 | pod 3 (unnumbered tier, ASN, EVPN, VLANs) and its super-spine integration | ✅ verified (14 pre-built passing, 14 to build) |
| `cvx-clos5` | Intermediate | pod 1 complete, super-spines toward pod 1 | pod 2 and its super-spine integration | ✅ verified (9 pre-built passing, 26 to build) |
| `ceos-dragonfly` | Intermediate | each group's local links and OSPF | global links, inter-group routing, diameter | ✅ verified (6 pre-built passing, 11 to build) |
| `n9k-clos` | Intermediate+ | interfaces, MTU, OSPF underlay, vPC domain / peer-link / keepalive / Po1, QoS | PIM + anycast RP, EVPN with RRs, multicast BUM, IRB, anycast VTEP, TRM, border | ✅ verified (11 pre-built passing, 31 to build) |
| `ceos-dci` | Advanced | both site fabrics, wan1; BGWs as plain site members | WAN handoff, loopback filtering, Multi-Site domains, VTEP hiding, DCI MTU | ✅ verified (6 pre-built passing, 9 to build) |
| `ceos-rail` | Advanced | spines and every leaf's unnumbered underlay | rail server subnets, 8-way ECMP, rail locality, RoCE classification | ✅ verified (8 pre-built passing, 11 to build) |
| `cvx-ai-pod` | Advanced | compute fabric (all 3 tiers) and rail server ports | front-end fabric separation, RoCE lossless, adaptive routing | ✅ verified (20 pre-built passing, 22 to build) |
| `n9k-multisite` | Advanced | both site fabrics | anycast BGWs, DCI core, Multi-Site | ✅ verified (7 pre-built passing, 23 to build) |
| `mv-interop` | Advanced | spine underlay, each vendor's leaf-pair basics | cross-vendor EVPN: RD/RT formats, MLAG / vPC / EVPN-MH interop | ✅ verified (5 pre-built passing, 16 to build) |
| `mv-dci` | Advanced | site A (cEOS) and site B (N9Kv) fabrics | the RFC 9014 / Multi-Site gateway between vendors | ✅ verified (9 pre-built passing, 15 to build) |

## Images (no new downloads needed)
| Image | Build | Container image |
|---|---|---|
| `cEOS64-lab-4.37.0F.tar.xz` | `docker import` | `ceos:4.37.0F` |
| `nexus9300v64-lite.10.6.4.M.qcow2` | srl-labs/vrnetlab `cisco/n9kv` (copy as `n9kv-9300-lite-10.6.4.M.qcow2`) | `vrnetlab/cisco_n9kv:9300-lite-10.6.4.M` |
| `cumulus-linux-5.12.1-vx-amd64-qemu.qcow2` | srl-labs/vrnetlab `nvidia/cumulus-vx` (name already matches) | `vrnetlab/nvidia_cumulus-vx:5.12.1` |

## Curriculum matrix
| Domain | Basic | Intermediate | Advanced |
|---|---|---|---|
| Topology | 2-tier Clos H · E-W vs N-S H · oversubscription T · roles H | 3 vs 5-stage H · breakout math T · OOB/mgmt VRF H | rail-optimized H · non-blocking T+H · Dragonfly vs fat-tree H(mini)+T |
| Underlay | routed/no-STP, ECMP, /31, /32, MTU H | eBGP ASN schemes H · OSPF/IS-IS+iBGP H · BFD H | BGP unnumbered (RFC 5549) H · BGP PIC P · DLB T (C on Cumulus) |
| Overlay | VXLAN basics H · flood-and-learn H | EVPN RT1–5 H · symmetric vs asymmetric IRB H · anycast GW H | RT6–8 / OISM / TRM P · PIM-SM underlay vs IR H(NX-OS) P(others) · BiDir P · ARP suppression H |
| Redundancy | single-homed H · active-standby bond H · LACP H | MLAG/vPC+VXLAN H · ESI-LAG H (P NX-OS) | RT-1 mass withdrawal H · DF election P · split-brain recovery H |
| Security | VRF-Lite H · VNI mapping H · edge ACLs P | RT/RD H · route leaking H · CoPP C | GBP/SGT T(P) · MACsec C (H Linux) · stateful FW insertion H |
| DCI | L2-stretch risks T+H · L3 WAN handoff H | BGW H/P · Inter-AS A H / B P / C H · Multi-Pod vs Multi-Site H | Multi-Site / RFC 9014 H/P · WAN BUM suppression P · DCI encryption (IPsec) H |
| QoS & TE | DSCP/CoS C+H · queues/buffers C/T · ECMP polarization P | outer DSCP copy C+P · deep buffers T · ECN C + Linux H | lossless RoCEv2 C + emulation H + T · packet spraying/flowlet T |
| Automation | CLI verify H · VXLAN ping/trace P · LLDP H | Ansible H · Terraform (NX-OS) P · Containerlab H · gNMI H | Batfish H · SuzieQ H · ZTP/POAP P · INT T |

## Lab catalog
| Lab | Nodes | ~RAM |
|---|---|---|
| `ceos-clos3` | 2 spine, 4 leaf (MLAG + ESI pair), 2 border, FRR WAN, nftables FW, 6 hosts | 14 GB |
| `ceos-clos5` | 2 super-spine + 3 pods × (2 spine + 4 leaf), scale drill | 30 GB |
| `ceos-dci` | 2 sites × (spine, 2 leaf, 2 BGW), 2 WAN, strongSwan | 18 GB |
| `ceos-rail` | 2 SU × 8 rail leaves + 8 spine, 16 GPU-servers × 8 NICs | 40 GB |
| `ceos-dragonfly` | 3 groups × 3 routers | 14 GB |
| `cvx-clos3` | 2 spine, 4 leaf (MLAG + EVPN-MH), border | 28 GB |
| `cvx-clos5` | 2 super-spine + 2 pods × (2 spine + 3 leaf) | 30 GB |
| `cvx-ai-pod` | 2 SU × (4 rail leaf + 2 spine) + 4 super-spine + 2 front-end leaf | 72 GB |
| `n9k-clos` | 2 spine + 6 leaf (vPC, ESI, single, border pair), FRR WAN | 64 GB |
| `n9k-multisite` | 2 × (spine, 2 leaf, 2 anycast BGW) + DCI core | 72 GB (67 GB measured) |
| `mv-interop` | cEOS + Cumulus spines; cEOS MLAG / N9Kv vPC / Cumulus EVPN-MH leaf pairs | 35 GB |
| `mv-dci` | site A cEOS + site B N9Kv Multi-Site / RFC 9014 + WAN | 34 GB (31 GB measured) |
| add-on `telemetry` | gnmic + Prometheus + Grafana | ~1 GB |
| add-on `automation` | Ansible runner + Batfish + SuzieQ | ~3 GB |
| add-on `ztp` | DHCP + HTTP host | <0.5 GB |

## Layout
| Path | Content |
|---|---|
| `network/curriculum.md` | Matrix + mode + lab mapping + probe results; tutor skill-map source |
| `network/bin/lab` | CLI: `list · up · pause · resume · check · fault · status` (runs in `Containerlab` distro) |
| `network/common/` | `labhost` Dockerfile, traffic/ECN helpers, add-on stacks |
| `network/<lab>/` | `topo.clab.yml` · `README.md` (tasks) · `TUTOR.md` (tutor-only) · `configs/{start,solution}/` · `checks/` · `faults/` |
| `.claude/skills/{fabric-tutor,lab-up,lab-pause,lab-check,lab-fault}/` | Thin wrappers over `network/bin/lab`; `fabric-tutor` invokes `socratic-tutor` |
| `notes/progress/fabric-tutor.md` + `notes/progress/work/<lab>/` | Saved skill map + learner's saved configs |

## Execution
| # | Step | Owner | Status |
|---|---|---|---|
| 1 | `.wslconfig` 112 GB / 16 GB swap + `wsl --shutdown` | Me | ✅ 110 GB visible |
| 2 | Images → `~/clab-images`, SHA-256, `docker import`, vrnetlab builds, `labhost` + add-on images, measure RAM/node | Me | in progress |
| 3 | Probe every **P** item per NOS → `curriculum.md` | Me | |
| 4 | `lab` CLI, skills, progress file, doc updates (`docs/images.md`, `network/README.md`, AGENTS.md row) | Me | |
| 5 | Build + verify each lab (deploy → solution → checks pass → faults → pause/resume round-trip → destroy) | Me | |
| 6 | Commit + push per verified piece; hand over when the catalog is complete | Me | |

## Build status (live — update as labs are verified)
| Lab | Built | Dev checks | `verify-lab.sh` | Committed |
|---|---|---|---|---|
| `ceos-clos3` | ✅ | ✅ 30/30 | ✅ all steps (start, solution, 7 faults, pause/resume) | ✅ `d2217e3` |
| `ceos-clos5` | ✅ | ✅ | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| `ceos-dci` | ✅ | ✅ | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| `cvx-clos3` | ✅ | ✅ 31/31 | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| `ceos-rail` | ✅ | ✅ (ECMP entropy 8/8 uplinks) | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| `ceos-dragonfly` | ✅ | ✅ 17/17 | ✅ all steps (start, solution, 3 faults, pause/resume) | ✅ |
| `cvx-ai-pod` | ✅ | ✅ 29/29 | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| `n9k-clos` | ✅ | ✅ 42/42 | ✅ all steps (start, solution, 5 faults, pause/resume) | ✅ |
| `cvx-clos5` | ✅ | ✅ 35/35 | ✅ all steps (start, solution, 5 faults, pause/resume) | ✅ |
| `n9k-multisite` | ✅ | ✅ 30/30 | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| `mv-dci` | ✅ | ✅ 24/24 | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| `mv-interop` | ✅ | ✅ 21/21 | ✅ all steps (start, solution, 4 faults, pause/resume) | ✅ |
| add-on `telemetry` | ✅ gnmic → Prometheus → Grafana | ✅ on `mv-dci`: BGP state + interface counters from all 3 cEOS (OpenConfig) and 3 N9Kv (native DME, `feature grpc` set at attach) | n/a (add-on) | ✅ |
| add-on `automation` | ✅ labauto (Ansible) + Batfish + SuzieQ | ✅ on `mv-dci`: Ansible 6/6 switches (EOS + NX-OS), Batfish parses both vendors (A21 limit), SuzieQ polls both, GUI up | n/a (add-on) | ✅ |
| add-on `ztp` | ✅ dnsmasq (cEOS reservations + option 67) + HTTP golden configs | ✅ on `mv-dci`: DHCP offer carries the bootfile URL, cEOS fetches its config over VRF MGMT (level P: vrnetlab VMs can't DHCP on the lab mgmt net) | n/a (add-on) | ✅ |

### Pending to-dos (don't lose)
| # | To-do |
|---|---|
| 1 | ✅ done: `cmd_attach` runs `bash ./attach.sh` |
| 2 | ✅ done: `curriculum.md` has ECMP entropy H, MACsec C on cEOS only, Dragonfly H |
| 3 | ✅ done: `n9k-clos` README, TUTOR, checks and faults |
| 4 | Commit each lab only after `verify-lab.sh` passes; update this table + `LAB-QUIRKS.md` with any new quirk |
| 5 | Dev deploys bypass `lab up`: always `keepalive_start` first (LAB-QUIRKS H2) and raise cEOS `fwd0` MTU by hand |

Workarounds found so far: [`LAB-QUIRKS.md`](LAB-QUIRKS.md). Agent handoff state: [`HANDOFF.md`](HANDOFF.md).
