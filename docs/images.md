---
summary: Virtual switch / NOS image inventory, versions, Containerlab import recipes, and RoCEv2 labbing notes
last_verified: 2026-12-12
---
# Virtual NOS & Lab Images

Binaries are **never committed to git** (`.gitignore` excludes `images/*` and image extensions). Keep working copies on **`win11-workstation` WSL2** under `~/clab-images/` (avoid running Containerlab directly off `/mnt/c`).

## Current inventory (checked 2026-12-12 in `C:\Users\Adrian\Downloads`)
| File | Size | Arch / Format | Containerlab kind | Status & Recommendation |
|---|---|---|---|---|
| `cEOS64-lab-4.33.2F.tar.xz` | 571 MB | x86_64 container | `arista_ceos` | **Keep — ready now.** Fast native container (~0.5–1 GB RAM/node), BGP/EVPN-VXLAN/MLAG/QoS/ECN/PFC CLI. Newer **4.35.x / 4.36.x** exist on arista.com if newer EOS features are needed. |
| `nexus9300v.9.3.9.qcow2` | 1.84 GB | x86_64 QEMU VM | `cisco_n9kv` (via `vrnetlab`) | **Usable, but legacy/EOL (9.3.x).** If modern NX-OS is needed, pull **10.4 / 10.5 / 10.6** `nexus9300v64` `.qcow2` (~10–12 GB RAM + 4 vCPU/node, UEFI `OVMF` in `vrnetlab`). |
| `cEOSarm-lab-4.34.1F-EFT3.tar` | 542 MB | ARM64 pre-release (`EFT3`) | `arista_ceos` (ARM) | **Delete on Win11.** Wrong arch for x86_64 PC and an old EFT build. |
| `veos-4.29.2F.tgz` | 521 MB | x86_64 VM (EVE-NG era) | — | **Delete.** Superseded by `cEOS64-lab` for Containerlab; EVE-NG is uninstalled. |

## Containerlab import recipes (run inside Win11 WSL2)

### Arista cEOS (`arista_ceos`)
```bash
mkdir -p ~/clab-images
cp /mnt/c/Users/Adrian/Downloads/cEOS64-lab-4.33.2F.tar.xz ~/clab-images/
docker import ~/clab-images/cEOS64-lab-4.33.2F.tar.xz ceos:4.33.2F
```

### Cisco Nexus 9300v (`cisco_n9kv` via `vrnetlab`)
- Requires KVM (`/dev/kvm`) in WSL2 (`nestedVirtualization=true` in `~\.wslconfig`).
- Build container image with [srl-labs/vrnetlab](https://github.com/srl-labs/vrnetlab) (`cisco/n9kv/`): drop the `.qcow2` into `n9kv/` and run `make docker-image`.
- Allocate **10–12 GB RAM / 4 vCPU** per 10.x node (4–8 GB for 9.3.9). With 128 GB RAM on `win11-workstation`, a 2-spine / 4-leaf N9Kv topology fits comfortably, though boot takes 5–10 min vs seconds for `cEOS64`.

### NVIDIA Cumulus VX (`nvidia_cumulusvx`) & RoCEv2 reality check
| Tool | Use for | Hard limitation |
|---|---|---|
| **Cumulus VX in Containerlab** (`nvidia_cumulusvx` via `boxen`, from Cumulus VX 5.x `.qcow2`) | Offline BGP unnumbered, EVPN-VXLAN, rail-optimized leaf-spine, **NVUE** (`nv set`/`nv show`), and **PFC/ECN/DSCP config syntax** (pair with Linux `rdma_rxe` Soft-RoCE host containers). | **No Spectrum-X ASIC** — cannot test real lossless PFC/ECN/DCQCN congestion, adaptive routing, or WJH telemetry. Standalone `.qcow2` downloads moved behind NVIDIA portals. |
| **NVIDIA Air** (hosted digital twin) | **NCP-AIN** Spectrum-X topologies, NVUE, NetQ, WJH telemetry, guided RoCEv2 labs without image sourcing. | Cloud-hosted / session-based. |
