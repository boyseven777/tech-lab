---
summary: 2-node RCCL + Soft-RoCE lab on Proxmox CTs 311 (rccl-a, node2) & 312 (rccl-b, node0) — specs, build recipe, benchmarks, RHEL 9 learnings
last_verified: 2026-12-08
migrated_from: home-infra/docs/components/guests/rccl-lab.md (2026-12-12)
---
# RCCL / Soft-RoCE Lab (CT 311 `rccl-a` + CT 312 `rccl-b`)

> **Live host boundary:** These CTs run on live Proxmox nodes (`node2` and `node0`). Before changing host configs (`rxe0.service`, LXC raw keys, Proxmox storage/HA), read `../home-infra/docs/components/guests/rccl-lab.md` and `../home-infra/docs/components/proxmox-cluster.md`, and confirm with the owner.

## Hosts & Specs
| Item | `rccl-a` | `rccl-b` |
|---|---|---|
| CT / node | 311 / node2 (Ryzen 7 5825U, Barcelo) | 312 / node0 (Ryzen 7 PRO 4750GE, Renoir) |
| Start / stop (from host) | `ssh root@10.10.10.202 pct start 311` | `ssh root@10.10.10.200 pct start 312` |
| Access (when running) | `ssh -p 2222 root@10.10.10.202` | `ssh -p 2222 root@10.10.10.200` |
| GID 1 (`rxe0`) | `::ffff:10.10.10.202` | `::ffff:10.10.10.200` |
| Spec | Debian 13, unprivileged, 4 cores, 4 GB, 16 GB `local-lvm`, `onboot 0`; **stopped when not labbing** | same |
| Pinning / HA / Backup | `local-lvm` only, **no HA**, **not in PBS**, tags `rdma-lab;pinned-node2` / `rdma-lab;pinned-node0` | same |
| Network | **Shares host network namespace** — no own IP; host sshd keeps 22, CT sshd on 2222 | same |
| MPI | `/etc/hosts` `rccl-a`/`rccl-b`, root ed25519 keys cross-authorized, `/root/.ssh/config` → port 2222; hostfile `/root/proof/hosts` | same |
| Helper | `/root/proof/rccl2.sh [test] [args]` (mirror: [`rccl2.sh`](rccl2.sh)) — 1 rank per iGPU, NET/IB over `rxe0`; `NET=socket` for TCP, `NCCL_DEBUG=INFO` passes through | same |

## Host & CT Configuration Details
| Layer | Detail |
|---|---|
| GPU | `dev0: /dev/kfd,mode=0666`, `dev1: /dev/dri/renderD128,mode=0666` (both iGPUs **gfx90c**, 8 CU, ~31–32 GB GTT). **node0's iGPU is shared with Plex (CT 100)** — avoid long runs during transcodes. |
| Host netns config | `net0` removed; raw keys `lxc.net.0.type: none`, `lxc.mount.auto:` (reset) + `lxc.mount.auto: proc:mixed cgroup:mixed`, `lxc.mount.entry: /sys sys none rbind,ro,create=dir 0 0` (unprivileged CT cannot mount a fresh sysfs in a netns it doesn't own). In CT: `systemd-networkd`, `nftables.service`, `ssh.socket`, `postfix` **disabled**. |
| RDMA (`rxe0`) | Host unit `rxe0.service` on node2 **and node0** (live mirror in `../home-infra/scripts/lab/rxe0-host.service`; reference copy [`rxe0-host.service`](rxe0-host.service)): `modprobe rdma_rxe rdma_ucm; rdma link add rxe0 type rxe netdev vmbr0`. CT: `lxc.cgroup2.devices.allow: c 231:* rwm`, `c 10:263 rwm`, `lxc.mount.entry: /dev/infiniband dev/infiniband none bind,optional,create=dir`, **`lxc.prlimit.memlock: unlimited`** (else `ibv_reg_mr` ENOMEM). |
| Packages (Debian main, no AMD repo) | `rocminfo rocm-smi hipcc libamdhip64-dev librccl-dev` (RCCL 5.4.3 = NCCL 2.13.4, ships gfx900 code objects) + `libopenmpi-dev openmpi-bin` + `rdma-core ibverbs-utils rdmacm-utils perftest` |
| `rccl-tests` build | `github.com/ROCm/rccl-tests` @ `5275aa5` (matches RCCL 2.13), Makefile: `HIPCUFLAGS := -std=c++14 --offload-arch=gfx900`; `make -C src HIPCC=/usr/bin/hipcc MPI=1 MPI_HOME=/usr/lib/x86_64-linux-gnu/openmpi` (do **not** pass `ROCM_PATH=/usr` — `hipcc` then can't find device libs) |
| Env | `HSA_OVERRIDE_GFX_VERSION=9.0.0` for RCCL (gfx900 code); own HIP code can target `--offload-arch=gfx90c` natively |
| Operational caveat | CTs share their node's network (can bind host ports; traffic looks like the node's; cannot alter host net config). Long GPU runs may trip `node-cpu-unusual` on node0/node2 (excluded only from `guest-cpu-saturated`). |

## Benchmark Results
| Test | Result |
|---|---|
| `rocminfo` | `gfx90c` (native) / `gfx900` (override) |
| HIP vector add (16 M floats ×20) | 0 mismatches, ~39 GB/s (≈ DDR4 bandwidth), native and override |
| RCCL `all_reduce`, 1 rank | 8 B–32 MB, 0 errors, ~20 GB/s |
| RCCL 2 ranks, single node | Works (NET/Socket & NET/IB), **but ~1 in 3 runs hangs** when 2 ranks share one iGPU (`-x 1` + fake `NCCL_HOSTID`) — not an `rxe` bug |
| verbs / perftest (`-x 1 -F`) in CT | `ibv_rc_pingpong` 2.9 Gbit/s / 23 µs, `ib_write_bw` 562 MiB/s, `ib_read_lat` 4.7 µs (loopback) |
| `rdma_cm` with CT in **own** netns | ❌ `kernel 7.0.14-pve` `rxe` is not netns-aware (UDP 4791 listener only in init netns) |
| **Host-netns CT** (single node) | ✅ `rping`, `ib_send_bw -R` 561 MiB/s, `ib_write_lat -R` 4.9 µs, `rdma_server`/`rdma_client`, `ib_read_bw` 660 MiB/s, `rc_pingpong` 20.6 µs, HIP 39.8 GB/s, RCCL 1 rank 20 GB/s, 2 ranks NET/IB 8 B–8 MB 0 errors |
| **2 nodes across Deco Wi-Fi backhaul** (2026-12-03) | `rping` ✅ · `ib_send_bw -R` 42 MiB/s · `ib_write_lat` 744 µs avg · RCCL `all_reduce` 8 B–2 MB (rank 0 node2 + rank 1 node0, NET/IB) 0 errors, 3/3 clean · `broadcast` via `rccl2.sh` OK |
| **2 nodes, same Deco unit wired** (2026-12-08) | host ping 0.84 ms avg · `ib_send_bw -R` **109.5 MiB/s** · `ib_write_bw -R` 110.2 MiB/s · `ib_write_lat -R` **74 µs avg** (60 min / 91 p99) · `ib_send_lat -R` 57 µs avg · RCCL `all_reduce` 8 B–32 MB, 0 errors: NET/IB busbw **0.11 GB/s** ≥ 512 KB (avg 0.053), small msgs ~165 µs; NET/Socket ~same (0.12 GB/s at 32 MB). Bottleneck is node0's 1 GbE NIC (node2 is 2.5 GbE); latency dominated by Soft-RoCE + Deco switch. |

## Historical Learnings: RHEL 9.9 VMs 301/302 (2026-11-29 → destroyed 2026-12-03)
| Item | Note |
|---|---|
| RHEL 10 | Ships `# CONFIG_RDMA_RXE is not set` (no Soft-RoCE); RHEL 9 has `rdma_rxe` in `kernel-modules`. |
| RHEL 9 packages | `rdma-core libibverbs-utils librdmacm-utils perftest infiniband-diags` (`qperf` not in RHEL 9 repos). |
| Baseline (2 VMs, same node) | `rc_pingpong` 61.9 µs · send/write/read BW 482/425/475 MiB/s · write/read lat 36.9/74.2 µs (~2× slower than host-netns CT due to virtio hop). |
| Why removed | VMs lack host amdgpu/KFD access (APU iGPU passthrough impractical); CTs 311/312 cover verbs + `rdma_cm` + GPU/RCCL. VMs unregistered via `subscription-manager unregister` before purge. |
