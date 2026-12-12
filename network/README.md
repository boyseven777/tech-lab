---
summary: Containerlab network/fabric topologies — runs on win11-workstation (WSL2 Ubuntu 24.04) only
last_verified: 2026-12-12
---
# network/ — Containerlab Topologies

**Host requirement:** Run on **`win11-workstation` WSL2 Ubuntu 24.04** (128 GB RAM, 16c/32t, KVM). Fedora laptop and MacBook Pro are used only to edit/review topologies here and run NVIDIA Air / Proxmox remote labs.

## Prerequisites on `win11-workstation` (WSL2)
| Component | Purpose |
|---|---|
| Docker Engine (native in WSL2 Ubuntu, not Docker Desktop) | Runs Containerlab switch/host containers |
| `containerlab` | Topology orchestration (`clab deploy` / `clab destroy`) |
| `~/clab-images/` | Local non-git store for NOS tarballs/qcow2s — see [`../docs/images.md`](../docs/images.md) |
| Nested virt (`nestedVirtualization=true` in `~\.wslconfig`) | Required only for VM-based nodes (`cisco_n9kv` / `nvidia_cumulusvx` via `vrnetlab`/`boxen`) |

## Planned topology tracks (one folder per track)
| Folder | Focus | NOS |
|---|---|---|
| `leaf-spine-ceos/` | Fast BGP underlay, EVPN-VXLAN, MLAG, QoS/ECN/PFC CLI drills | Arista `arista_ceos` (`ceos:4.33.2F`+) |
| `leaf-spine-n9kv/` | NX-OS EVPN-VXLAN & multi-vendor interop (heavier, ~10–12 GB/node for 10.x) | Cisco `cisco_n9kv` (`vrnetlab`) |
| `cumulus-nvue/` | NVUE config syntax, BGP unnumbered, rail-optimized fabric + Soft-RoCE hosts | NVIDIA `nvidia_cumulusvx` (`boxen`) — pair with NVIDIA Air for Spectrum-X hardware features |
