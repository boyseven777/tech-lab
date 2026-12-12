# AGENTS.md — tech-lab

This repo holds the owner's **technical labs and study environments**: Containerlab network/fabric
topologies (Arista cEOS, Cisco N9Kv, Cumulus VX), RoCE/RCCL/RDMA labs, planned Slurm/k3s/GPU labs,
and NVIDIA **NCP-AIN** / **NCP-AII** study notes. It is intentionally separated from `home-infra`
so lab scratchpads stay out of production infrastructure context.

## Start of session
0. **`git pull --ff-only`** before reading docs (multiple workstations push to `main`). If dirty or diverged, stop and tell the owner.
1. Read `README.md` for the repo map, then only the folder for the current lab.

## Boundary with `home-infra`
| Work type | Repo context |
|---|---|
| Pure Containerlab topologies, local configs, study notes | Stay inside **`tech-lab`** only — do **not** read `home-infra`. |
| Touching live home hardware/guests (Proxmox CTs 311/312 `rccl-a`/`rccl-b`, host `rxe0.service`, Stages A–C provisioning, Win11 host networking) | Peek into sibling **`../home-infra`** (`docs/components/guests/rccl-lab.md`, `docs/decisions/2026-12-04-lab-slurm-k3s-stages.md`, `docs/components/proxmox-cluster.md`) and obey **`../home-infra/AGENTS.md`** (confirm before any live change, SG tunnel untouchable). |

## Working rules (matches owner preferences)
| # | Rule |
|---|---|
| 1 | **Tables, not prose.** Short, scannable output. Every plan step has an `Owner` column (`You` / `Me`). |
| 2 | **Confirm before live changes** to Proxmox/home hosts or deleting user files/images. Local lab drafts/topologies in this repo are fine. |
| 3 | **Never commit secrets or large binary images** (`.tar`, `.tar.xz`, `.tgz`, `.qcow2`, `.vmdk`, `.ova`, `.iso`, `clab-*/`). Keep switch images in local `~/clab-images/` (or NAS share), never in git. |
| 4 | **One folder per lab track** (no branches per lab, no timestamped filenames — git history is the timeline). |
| 5 | **Verify, don't assume.** Check live command/lab output before claiming it works. |
| 6 | **Commit = push** once verified (`git pull --rebase` first if `origin/main` moved). |
| 7 | **Commit identity:** repo-local owner author (`boyseven777 (<machine>)`); every agent adds its own `Co-Authored-By:` trailer. |

## Workstation roles
| Machine | Role in `tech-lab` |
|---|---|
| **win11-workstation** (WSL2 Ubuntu 24.04 · 128 GB RAM · RTX 4060 LP) | **Primary lab host** — only host for **Containerlab network labs** (RAM/CPU/KVM) and CUDA/NCCL Stage C labs. |
| **fedora-laptop** (Fedora 44 · 16 GB) | Remote lab control (Proxmox CTs 311/312, Slurm/k3s, NVIDIA Air), edit/review topologies, study notes. **No local Containerlab.** |
| **macbook-pro** (macOS Apple Silicon) | Remote lab control (Proxmox CTs 311/312, Slurm/k3s, NVIDIA Air), edit/review topologies, study notes. **No local Containerlab.** |
