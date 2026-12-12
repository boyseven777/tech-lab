---
summary: Virtual switch / NOS image inventory, NAS storage location, SHA-256 checksums, Containerlab import recipes, and RoCEv2 labbing notes
last_verified: 2026-12-12
---
# Virtual NOS & Lab Images

Binaries are **never committed to git** (GitHub blocks files > 100 MB; `.gitignore` excludes `images/*` and image extensions).

## Canonical image store (Home NAS — CephFS Media share) + Deco USB backup
| Store | OS / Host | Path |
|---|---|---|
| **Primary (NAS / CephFS)** | SMB share | `//10.10.10.101/media/studies/lab-images/` |
| | Windows (`win11-workstation`) | `M:\studies\lab-images\` |
| | Fedora (`fedora-laptop`) | `/mnt/media/studies/lab-images/` |
| | macOS (`macbook-pro`) | `/Volumes/media/studies/lab-images/` |
| **Backup mirror (Deco USB)** | SMB share | `//10.10.10.254/G/Studies/lab-images/` |
| | Windows (`win11-workstation`) | `K:\Studies\lab-images\` |
| | Fedora (`fedora-laptop`) | `/mnt/deco/Studies/lab-images/` |
| | macOS (`macbook-pro`) | `/Volumes/10.10.10.254/Studies/lab-images/` |
| **WSL2 working cache** | `win11-workstation` WSL2 | `~/clab-images/` (copy locally before `docker import` / `vrnetlab` — don't run Containerlab off SMB or `/mnt/c`) |

## Stored images (all SHA-256 verified on CephFS, 2026-12-12)
| File | Size | SHA-256 | Containerlab kind | Role & Notes |
|---|---|---|---|---|
| **`cEOS64-lab-4.37.0F.tar.xz`** | 633 MB | `9D8414948210C0F3C814A6BC57B45452ED676DBD4B6789913935C24979A738D8` | `arista_ceos` | **Primary Arista.** Native x86_64 container (~0.5–1 GB RAM/node), BGP/EVPN-VXLAN/MLAG/QoS/ECN/PFC CLI. |
| `cEOS64-lab-4.33.2F.tar.xz` | 571 MB | `796EF21FFB41BC6AA3C5DCE57977EB5F48408B4816162709F383C738420660C7` | `arista_ceos` | **Fallback Arista** (kept as known-stable fallback in case `.0F` hits a quirk; safe to drop later). |
| **`nexus9300v64-lite.10.6.4.M.qcow2`** | 2.49 GiB | `276A13B1F17F9EDB452F6F1F6B841DE948CE2103C6B6EBCE0217335C8A97ED9A` | `cisco_n9kv` (`vrnetlab`) | **Primary Cisco NX-OS.** ~8 GB RAM/node, faster boot; includes BGP EVPN, VXLAN, OSPF/IS-IS, vPC, DME/gRPC. Needs UEFI `OVMF` in `vrnetlab`. |
| `nexus9300v64.10.6.4.M.qcow2` | 2.78 GiB | `9729B87ABD6738FD768D7AA9A66E4B4C54BB415C22F60D9232BAD35D67F1DA61` | `cisco_n9kv` (`vrnetlab`) | **Full Cisco NX-OS fallback.** ~10–12 GB RAM/node, slower boot; use only if a lab needs enterprise/telemetry RPMs omitted from `-lite`. |
| `nexus9300v.9.3.9.qcow2` | 1.84 GiB | `4D3E1ED2D105803F5118459974D2A760C280D7FACE95C16EEA4A09B2F7702312` | `cisco_n9kv` (`vrnetlab`) | **Legacy/EOL (9.3.x)** — candidate to remove unless needed for older CCIE DCv3.1 workbooks. |
| **`cumulus-linux-5.12.1-vx-amd64-qemu.qcow2`** | 1.16 GiB | `EF7D16CE3AF5800A6E27942566D053BDC3422B2B4C4F78A22055EC193843D6B6` | `nvidia_cumulusvx` (`vrnetlab`) | **Primary NVIDIA Cumulus.** Current Spectrum-X / NCP-AIN NVUE schema, RoCE shared buffer pool, OpenTelemetry, compressed QCOW2 (6 GiB virtual disk). |

## Not transferred (still in `win11` `Downloads`)
| File | Size | Recommendation |
|---|---|---|
| `cumulus-linux-5.4.0-vx-amd64-qemu.qcow2` | 5.82 GiB | **Discard** — early-2023 release, older NVUE schema, uncompressed 5.82 GiB image superseded by `5.12.1` (1.16 GiB). |

## Containerlab import recipes (Win11 WSL2)

### Arista cEOS (`arista_ceos`)
Copy from NAS (`M:\studies\lab-images\`) into WSL2 `~/clab-images/` (from Windows PowerShell: `Copy-Item M:\studies\lab-images\cEOS64-lab-4.37.0F.tar.xz \\wsl$\Ubuntu-24.04\home\aso\clab-images\`), then inside WSL2:
```bash
docker import ~/clab-images/cEOS64-lab-4.37.0F.tar.xz ceos:4.37.0F
```

### Cisco Nexus 9300v (`cisco_n9kv` via `vrnetlab`)
- Requires KVM (`/dev/kvm`) in WSL2 (`nestedVirtualization=true` in `~\.wslconfig`).
- Build container image with [srl-labs/vrnetlab](https://github.com/srl-labs/vrnetlab) (`cisco/n9kv/`): drop `nexus9300v64-lite.10.6.4.M.qcow2` into `n9kv/` and run `make docker-image` (uses UEFI `OVMF`).
- Allocate **8 GB RAM / 2–4 vCPU** per `-lite` node (10–12 GB for full).

### NVIDIA Cumulus VX (`nvidia_cumulusvx` via `vrnetlab`) & RoCEv2 reality check
- Package `cumulus-linux-5.12.1-vx-amd64-qemu.qcow2` using [srl-labs/vrnetlab](https://github.com/srl-labs/vrnetlab) (`nvidia/cumulusvx/`), requires nested virtualization (`/dev/kvm`), accessed via SSH (`cumulus` / `Clab123!`) or NVUE REST API (`8765`).

| Tool | Use for | Hard limitation |
|---|---|---|
| **Cumulus VX 5.12.1 in Containerlab** (`nvidia_cumulusvx`) | Offline BGP unnumbered, EVPN-VXLAN, rail-optimized leaf-spine, **NVUE** (`nv set`/`nv show`), and **PFC/ECN/DSCP config syntax** (pair with Linux `rdma_rxe` Soft-RoCE host containers). | **No Spectrum-X ASIC** — cannot test real lossless PFC/ECN/DCQCN congestion, adaptive routing, or WJH telemetry. |
| **NVIDIA Air** (hosted digital twin) | **NCP-AIN** Spectrum-X topologies, NVUE, NetQ, WJH telemetry, guided RoCEv2 labs. | Cloud-hosted / session-based. |
