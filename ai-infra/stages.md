---
summary: Home AI-infra lab roadmap — Stage A Slurm, Stage B k3s + RDMA (Option 2 decided), Stage C RTX 4060, Stage D Slinky. Not built; owner says when
last_verified: 2026-12-05
migrated_from: home-infra/docs/decisions/2026-12-04-lab-slurm-k3s-stages.md (2026-12-12)
---
# AI-Infra Lab Stages: Slurm (A), k3s + RDMA (B), RTX 4060 (C), Slinky (D)

**Status: planned, not started. Build nothing on live hosts until the owner says go.** Discussed 2026-12-03, Stage B option decided 2026-12-04.

> **Host guardrails:** Provisioning guests touches live Proxmox hosts and/or `win11-workstation`. Check `../home-infra/docs/decisions/2026-12-04-lab-slurm-k3s-stages.md` and propose guest specs (IDs 3xx, node, CT vs VM, IP, OS, `local-lvm`, no HA, `onboot: 0`) for owner approval before building.

## Purpose & Study Goals
Practice research-cluster / AI-infra skills: RDMA/RoCE, collectives (NCCL/RCCL), Slurm, and Kubernetes scheduling.
- **Primary:** NVIDIA **NCP-AIN** (fabric, RoCEv2, telemetry).
- **Secondary:** NVIDIA **NCP-AII** (bring-up, validation, Slurm).
Map lab proposals to those exam domains.

## Stages
| Stage | What | Value |
|---|---|---|
| **A — Slurm** | `slurmd` + `munge` on lab CTs 311 `rccl-a` (node2) / 312 `rccl-b` (node0), `gpu:amd` (gfx90c iGPU each). Controller in a **separate** guest (owner preference: not co-hosted on `rccl-a`). | High |
| **B — k3s + RDMA** | k3s workers with Soft-RoCE, **Multus** + **RDMA shared device plugin**; pods get an RDMA device on a secondary network, run `ib_write_bw` between nodes. Stretch: Kueue, PyTorchJob/MPIJob, NetworkPolicy. | High |
| **C — RTX 4060** | `win11-workstation` (RTX 4060 LP, the only NVIDIA GPU): joins Slurm as `gpu:nvidia` (WSL2 w/ systemd + mirrored networking, or native Linux) and/or GPU Operator. Mixed-vendor scheduling yes; one NCCL+RCCL collective across vendors is impossible. | Medium |
| **D — Slinky** | Slurm on k8s (after Stage B). | Low |

Stages A and B are independent.

## Shared Control Plane
One **VM `lab-ctl`** (~2 vCPU / 4 GB): `slurmctld` + `munge` (+ optional `slurmdbd`/MariaDB) **and** the k3s server. No port clash (6817/6819 vs 6443). VM, because k3s server in LXC is fiddly.

## Stage B Decision — Option 2 (2026-12-04)
| Option | Workers | Verdict |
|---|---|---|
| 1 | 2 small VMs with their own `rdma_rxe` | Fallback if k3s-in-LXC fights. Networking-only lab, no GPU in k8s; ~5 GB RAM / ~30 GB disk |
| **2 (chosen)** | 2 **privileged, own-netns CTs** on node0/node2, GPU (`/dev/kfd`, `renderD128`) + `/dev/infiniband` passed in, host `rxe` shared → GPU pods (AMD device plugin) + RDMA + Multus | Lighter: ~1 GB RAM / ~12 GB disk total |
| ✗ | k3s agents inside CTs 311/312 | **No:** those CTs share the host netns — flannel/kube-proxy would rewrite the hypervisor's iptables/routes |

**Option 2 guardrails:** minimal raw LXC config (only `kfd`/`renderD128`/`infiniband` + what k3s needs; **never** `devices.allow: a`), `onboot: 0`, stopped outside lab sessions, no WAN exposure. Workers share the iGPU with CTs 311/312 — don't run Slurm and k8s GPU jobs at the same time.

**Known limit:** `rdma_cm` (`rping`, perftest `-R`) does not work inside pods with Soft-RoCE — `rxe` isn't netns-aware (tested on CT 311). Verbs with a GID index, perftest without `-R`, and NCCL NET/IB work; `hostNetwork: true` pods are the exception.
