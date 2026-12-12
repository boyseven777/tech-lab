---
summary: Virtual switch / NOS image inventory, NAS storage location, SHA-256 checksums, Containerlab import recipes, and RoCEv2 labbing notes
last_verified: 2026-12-12
---
# Virtual NOS & Lab Images

Binaries are **never committed to git** (GitHub blocks files > 100 MB; `.gitignore` excludes `images/*` and image extensions).

## Canonical image store (Home NAS — CephFS Media share)
| OS / Host | Path |
|---|---|
| SMB share | `//10.10.10.101/media/studies/lab-images/` |
| Windows (`win11-workstation`) | `M:\studies\lab-images\` |
| Fedora (`fedora-laptop`) | `/mnt/media/studies/lab-images/` |
| macOS (`macbook-pro`) | `/Volumes/media/studies/lab-images/` |
| WSL2 working cache (`win11-workstation`) | `~/clab-images/` (copy locally before `docker import` / `vrnetlab` — don't run Containerlab off SMB or `/mnt/c`) |

## Stored images (verified 2026-12-12 on `M:\studies\lab-images\`)
| File | Size | SHA-256 | Containerlab kind | Status & Notes |
|---|---|---|---|---|
| `cEOS64-lab-4.33.2F.tar.xz` | 571 MB | `796EF21FFB41BC6AA3C5DCE57977EB5F48408B4816162709F383C738420660C7` | `arista_ceos` | **Ready now.** Fast native x86_64 container (~0.5–1 GB RAM/node), BGP/EVPN-VXLAN/MLAG/QoS/ECN/PFC CLI. Newer **4.35.x / 4.36.x** exist on arista.com if wanted. |
| `nexus9300v.9.3.9.qcow2` | 1.84 GB | `4D3E1ED2D105803F5118459974D2A760C280D7FACE95C16EEA4A09B2F7702312` | `cisco_n9kv` (`vrnetlab`) | **Usable, legacy/EOL (9.3.x).** For modern NX-OS, pull **10.4 / 10.5 / 10.6** `nexus9300v64` `.qcow2` (~10–12 GB RAM + 4 vCPU/node, UEFI `OVMF` in `vrnetlab`). |

## Not migrated (left in `win11` `Downloads` — safe to delete)
| File | Why skipped |
|---|---|
| `cEOSarm-lab-4.34.1F-EFT3.tar` (542 MB) | ARM64 pre-release (`EFT3`); wrong arch for Win11 x86_64. Pull GA `cEOSarm-lab-4.35/4.36` if ever needed on MacBook. |
| `veos-4.29.2F.tgz` (521 MB) | Legacy EVE-NG VM image (4.29.2F); superseded by `cEOS64-lab`. |

## Containerlab import recipes (Win11 WSL2)

### Arista cEOS (`arista_ceos`)
Copy from NAS (`M:\studies\lab-images\`) into WSL2 `~/clab-images/` (from Windows PowerShell: `Copy-Item M:\studies\lab-images\cEOS64-lab-4.33.2F.tar.xz \\wsl$\Ubuntu-24.04\home\aso\clab-images\`), then inside WSL2:
```bash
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
