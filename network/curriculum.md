---
summary: Leaf-spine curriculum — 8 domains × 3 levels, teaching mode per item (H/C/T), lab mapping, and verified feature-probe results per NOS (cEOS 4.37.0F, N9Kv-lite 10.6.4.M, Cumulus VX 5.12.1). Source for the fabric-tutor skill map.
last_verified: 2026-12-12
---
# Leaf-Spine Curriculum

**Modes:** **H** hands-on (works in Containerlab) · **C** config + show only (NOS accepts it, virtual data plane doesn't act on it) · **T** theory / design exercise · ✗ = NOS rejects it (use another vendor's lab).
Vendor columns come from the probes in [`common/probe/`](common/probe/) — re-run them after an image upgrade.

## Skill map (tutor tree: domain → subskills)
| Domain | Basic | Intermediate | Advanced |
|---|---|---|---|
| **topology** | 2-tier Clos · E-W vs N-S · oversubscription · roles | 3 vs 5-stage · breakout math · OOB / mgmt VRF | rail-optimized · non-blocking · Dragonfly vs fat-tree |
| **underlay** | routed / no-STP · ECMP · /31 · /32 · MTU | eBGP ASN schemes · OSPF/IS-IS + iBGP · BFD | BGP unnumbered (RFC 5549) · BGP PIC · DLB |
| **overlay** | VXLAN basics · flood-and-learn | EVPN RT1–5 · symmetric vs asymmetric IRB · anycast GW | RT6–8 / OISM / TRM · PIM underlay vs IR · BiDir · ARP suppression |
| **redundancy** | single-homed · active-standby · LACP | MLAG/vPC + VXLAN · ESI-LAG | RT-1 mass withdrawal · DF election · split-brain |
| **security** | VRF-Lite · VNI mapping · edge ACLs | RT/RD · route leaking · CoPP | GBP/SGT · MACsec · stateful FW insertion |
| **dci** | L2-stretch risks · L3 WAN handoff | BGW · Inter-AS A/B/C · Multi-Pod vs Multi-Site | Multi-Site / RFC 9014 · WAN BUM suppression · DCI encryption |
| **qos** | DSCP/CoS · queues/buffers · ECMP polarization | outer DSCP copy · deep buffers · ECN | lossless RoCEv2 (PFC+ECN+DCQCN) · packet spraying / flowlet |
| **automation** | CLI verify · VXLAN ping/trace · LLDP | Ansible · Terraform · Containerlab · gNMI | Batfish · SuzieQ · ZTP/POAP · INT |

## Feature matrix — mode per vendor (probe results 2026-12-12)
| Item | cEOS 4.37.0F | N9Kv-lite 10.6.4.M | Cumulus VX 5.12.1 | Labs |
|---|---|---|---|---|
| eBGP underlay, ECMP, /31, MTU, BFD | H | H | H | all |
| OSPF / IS-IS + iBGP | H | H | H | `n9k-clos`, `ceos-clos3` |
| BGP unnumbered RFC 5549 | H | H (accepted) | H | `cvx-*`, `ceos-clos5` |
| BGP PIC | C (`additional-paths install`) | ✗ for EVPN next hops | T | `ceos-clos5` |
| DLB / adaptive routing | ✗ (unsupported on platform) | T | C (`router adaptive-routing`) | `cvx-ai-pod` |
| VXLAN static flood list (flood-and-learn / HER) | H | H (IR) | H | `ceos-clos3` |
| EVPN RT 1–5, symmetric IRB, anycast GW | H | H | H | all |
| PIM-SM underlay BUM (anycast RP) | C→H* | H | C→H* | `n9k-clos`, `mv-interop` |
| PIM BiDir | C | C | T | `n9k-clos` |
| OISM / TRM (RT 6–8, MVPN) | C (`evpn multicast`) | C→H* (`feature ngmvpn`) | T | `n9k-clos` |
| MLAG / vPC | H | H | H | `ceos-clos3`, `n9k-clos`, `cvx-clos3` |
| ESI-LAG all-active, DF election | H (preference, HRW; modulo = default) | ✗ (no ESI MH on N9Kv) | H* (df-preference) | `ceos-clos3`, `cvx-clos3` |
| Edge ACLs | H* | H | H* | `ceos-clos3` |
| VRF route leaking | H | H | H | `ceos-clos3` |
| CoPP | ✗ (static classes unsupported) | C (`copp profile`) | T | `n9k-clos` |
| GBP / segment security | ✗ (unsupported on platform) | T | T | theory |
| MACsec | C (config accepted, no crypto) | ✗ (`feature macsec` absent) | ✗ | `ceos-dci` (C) |
| Stateful FW service insertion | H (nftables `fw1`) | H | H | `ceos-clos3` |
| EVPN gateway / RFC 9014 domains | H* | H* (Multi-Site BGW) | T | `ceos-dci`, `n9k-multisite`, `mv-dci` |
| Inter-AS option A / C | H | H | H | `ceos-dci` |
| Inter-AS option B (re-origination) | H* (`next-hop-self received-evpn-routes`) | H* (BGW) | T | `ceos-dci` |
| DCI encryption | H (strongSwan IPsec hosts; WSL kernel has ESP/XFRM) | — | — | `ceos-dci` |
| DSCP → TC classification / trust | C | C | C (`nv set qos roce`) | `ceos-rail`, `cvx-ai-pod`, `n9k-clos` |
| PFC no-drop priority | ✗ (unsupported on platform) | C (network-qos `pause pfc-cos 3`) | C, operational state shown | `cvx-ai-pod`, `n9k-clos` |
| ECN / WRED on RoCE queue | ✗ | C | C | `cvx-ai-pod`, `n9k-clos` |
| PFC watchdog | ✗ | C | C | `cvx-ai-pod`, `n9k-clos` |
| ETS / bandwidth guarantee | ✗ | C | C | `cvx-ai-pod`, `n9k-clos` |
| Outer DSCP propagation (VXLAN) | ✗ (unsupported) | T | T | theory |
| ECMP hash seed / polarization | H for entropy (8 flows spread over 8/8 uplinks, 1 flow stays on 1: `ceos-rail` check 05); ✗ for the seed knob | C (`ip load-sharing … rotate`) | C (`forwarding hash-seed`) | `ceos-rail` (observe), `cvx-ai-pod` |
| Dragonfly (all-to-all groups, global links, OSPF areas) | H | not built (RAM) | not built | `ceos-dragonfly` |
| RoCEv2 traffic emulation | H (`roce-gen` UDP/4791 + DSCP from labhost) | H | H | rail labs |
| Packet spraying / flowlet, INT, deep buffers | T | T | T | theory |
| gNMI streaming | H (OpenConfig) | H (`feature grpc`, native DME paths: no OpenConfig models on the lite image) | ✗ (no gNMI server) → OpenTelemetry H* | add-on `telemetry` |
| Ansible | H (`arista.eos`) | H (`cisco.nxos`) | H (`nvidia.nvue`) | add-on `automation` |
| Terraform | T | P (NX-API provider) | T | add-on `automation` |
| Batfish / SuzieQ | H* | H* | H* | add-on `automation` |
| ZTP / POAP | P (add-on `ztp`: DHCP option 67 + HTTP config fetch work; a full ZTP boot is not run) | P (`boot poap enable` accepted; the VM's mgmt is NATed, no DHCP from the lab) | P | add-on `ztp` |
| VXLAN ping / NGOAM | P | C→H* (`feature ngoam`) | P | `n9k-clos` |
| PTP | C | T | C | theory |

`*` = accepted in the probe; data-plane behaviour is verified when the lab that teaches it is built (row updated then).

## Vendor policy (owner decisions 2026-12-20)
Goals: **IMC onboarding** (Arista EOS + SONiC, RoCEv2, gNMI/OpenConfig) and **NCP-AIN** (NVIDIA Cumulus/Spectrum-X). Weighting: **Arista primary**, **Cumulus second**, SONiC once its probe is approved (deferred).

| Rule | Detail |
|---|---|
| Mandatory dual-vendor topics | Where the vendors' **architecture** differs, the tutor runs **both** labs back to back (pause one before starting the other) instead of asking — table below |
| Every other H/C topic | Always ask which vendor; options are Arista and Cumulus (multi-vendor labs where relevant) |
| **Cisco NX-OS: optional only** | Never mandatory, never offered by default. Use `n9k-*` / `mv-*` labs only when the owner asks. Cisco designs (Multi-Site BGW, vPC, TRM, MQC) appear as theory comparison rows. Labs and image are kept |
| **No Juniper/Junos** | Not in labs, not in theory tables |

| Mandatory topic | Why it differs | Labs (in order) |
|---|---|---|
| MLAG + VXLAN | Arista MLAG (shared VTEP loopback, peer-link + heartbeat) vs Cumulus MLAG (`clagd`, peerlink + backup IP, anycast VTEP via NVUE) | `ceos-clos3` + `cvx-clos3` |
| Telemetry data models | Arista gNMI with OpenConfig paths vs Cumulus (no gNMI server → OpenTelemetry) | add-on `telemetry` on each |

| Single-vendor topic (was dual with Cisco) | Lab | Theory comparison |
|---|---|---|
| DCI gateway | `ceos-dci` (Arista RFC 9014) | Cisco Multi-Site BGW (site ID, VIP/PIP, DF per VNI, fabric/DCI tracking) |
| Multicast overlay | Arista OISM config-only (C) | Cisco TRM (separate BGP MVPN AF) |
| RoCE QoS config model | `cvx-ai-pod` (Cumulus `nv set qos roce`, C) | Arista RoCE QoS = config reading (cEOS ✗); Cisco MQC three policy types |

## Measured resources (2026-12-12, WSL 110 GB)
| NOS | RAM / node | Boot to ready |
|---|---|---|
| cEOS 4.37.0F | ~1.5–1.7 GB | ~1–2 min |
| N9Kv-lite 10.6.4.M | ~8.5 GB (even with `QEMU_MEMORY=6144`) | ~2–5 min |
| Cumulus VX 5.12.1 | ~1.8–1.9 GB (vrnetlab default 4 GB allocation) | ~1–2 min |
| labhost / FRR | < 50 MB | seconds |

## Host environment findings
| Finding | Consequence |
|---|---|
| WSL stops an idle distro (and Docker) when no `wsl.exe` session is attached | `lab up` starts a hidden Windows-side keepalive (`common/clab-keepalive`); `lab pause` stops it |
| `kvm_amd` not auto-loaded after `wsl --shutdown` | `/etc/modules-load.d/kvm.conf` in the distro; `kvm` group created so `wsl.conf` boot chown works |
| WSL kernel: no `CONFIG_MACSEC`, no `CONFIG_INFINIBAND`/`rdma_rxe` | MACsec and real RDMA are not hands-on here (RDMA → `../roce-rccl/`, NVIDIA Air) |
| WSL kernel has bonding, VRF, ESP/XFRM, netem, RED, DCTCP | host LACP/active-backup bonds, IPsec DCI, impairment and ECN/DCTCP emulation work |
