# tech-lab

Technical labbing environments and study notes, separated from `home-infra` (production home lab).

**Study targets:** NVIDIA **NCP-AIN** (AI networking / fabric) first, then **NCP-AII** (bring-up, validation, Slurm).

## Repo map
| Path | Content | Where it runs |
|---|---|---|
| `network/` | Leaf-spine curriculum + Containerlab labs (Arista cEOS, Cisco N9Kv, Cumulus VX / NVUE, multivendor), driven by a Socratic tutor — **how to start: [`network/README.md`](network/README.md)** (`/fabric-tutor`) | Labs: **win11-workstation (WSL `Containerlab` distro)** only; tutor theory mode anywhere |
| `docs/images.md` | Virtual switch/NOS image inventory, versions, import commands (binaries stay out of git) | All workstations (binaries on Win11 / NAS) |
| `roce-rccl/` | 2-node Soft-RoCE + RCCL lab on Proxmox CTs 311 (`rccl-a`) & 312 (`rccl-b`), benchmark helper & results | Proxmox node0/node2 (driven from any workstation) |
| `ai-infra/` | Planned Slurm (Stage A), k3s + RDMA (Stage B), RTX 4060 (Stage C), Slinky (Stage D) | Proxmox + win11 (driven from any workstation) |
| `notes/` | NCP-AIN / NCP-AII study notes and lab write-ups | All workstations |

## Relationship to `home-infra`
- `tech-lab` holds lab topologies, benchmarks, scripts, and study notes.
- `home-infra` stays the source of truth for live Proxmox hosts, OPNsense, networking, and workstation baseline provisioning (with minimal host-boundary stubs for CTs 311/312 and planned 3xx guests).
- Clone `tech-lab` as a **sibling** to `home-infra` (`~/tech-lab` beside `~/home-infra`; on Win11 native `Documents\tech-lab` + WSL2 `~/tech-lab`).
