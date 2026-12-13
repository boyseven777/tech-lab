---
summary: Every non-obvious tweak needed to make the Containerlab leaf-spine labs work on win11-workstation (WSL host, Arista cEOS, Cisco N9Kv, NVIDIA Cumulus VX) — symptom, root cause, fix, and where the fix lives
last_verified: 2026-12-12
---
# Lab quirks & workarounds

Read this before changing `network/bin/lab`, `network/common/` or any lab generator. Every row was hit while
building the labs (2026-12-12) and is fixed in the file named in the last column — don't "simplify" it away.
"Observed" = measured in the lab; "inferred" = best explanation of what we observed.

## Why `fwd0` is touched (cEOS)
| Question | Answer |
|---|---|
| What is `fwd0`? | A Linux pseudo-interface inside every cEOS container. cEOS-lab has no ASIC: EOS programs its routes into the container's Linux kernel and the kernel (plus EOS software agents) forwards packets. |
| When is it used? | For **IPv4 routes whose next hop is an IPv6 link-local address** — exactly what BGP unnumbered / RFC 5549 produces. Observed: `ip route get 10.255.3.14` on a leaf → `via 127.254.254.1 dev fwd0`, while numbered routes point straight at `ethN`. Inferred: the kernel route can't express "IPv4 via fe80::…%Et1" the way EOS needs, so EOS steers these routes into `fwd0` and its software forwarding agent sends them out the right Ethernet port. |
| What broke? | `fwd0` is created with **MTU 1500**. Every packet on an unnumbered path larger than 1500 bytes failed: `ping … size 9000 df-bit` → `local error: message too long, mtu=1500`, and host-to-host **VXLAN over unnumbered links died above ~1450-byte payloads** (1400 OK, 1500 lost). Numbered fabrics (`ceos-clos3`, `ceos-dci`) never use `fwd0` and were fine. |
| Fix | `ip link set fwd0 mtu 9214` in every cEOS container after boot → 8900-byte payloads pass across 5 stages. Done by `lab up` for all cEOS nodes (harmless on numbered labs). A containerlab `exec:` did not survive ~40 parallel boots (Docker API errors), hence the post-ready loop. |
| Does real EOS care? | No — on hardware the ASIC forwards RFC 5549 routes; this is a cEOS-lab software-data-plane artefact. Good tutor question. |

## WSL host (`win11-workstation`, distro `Containerlab`)
| # | Symptom | Root cause | Fix | Where |
|---|---|---|---|---|
| H1 | Only 62 GB usable; big labs impossible | WSL default = 50 % of host RAM | `memory=112GB`, `swap=16GB` in `C:\Users\Adrian\.wslconfig` (backup `.wslconfig.bak-2026-12-12`) → 110 GB visible | `.wslconfig` |
| H2 | Whole lab dies ~10–60 s after the last command; all cEOS `Exited (255)`, journald "uncleanly shut down" | WSL stops an idle distro (and Docker with it) when no `wsl.exe` session is attached — containers don't count as activity | Hidden Windows-side `wsl.exe -d Containerlab --exec common/clab-keepalive` (a `sleep infinity` with a pidfile) started by `lab up`, killed by `lab pause` | `common/lib.sh` `keepalive_start/stop`, `common/clab-keepalive` |
| H3 | N9Kv `QemuBroken: Unable to connect to qemu monitor`; `qemu: CPU model 'host' requires KVM` | `/dev/kvm` missing after `wsl --shutdown`: `kvm_amd` module not auto-loaded | `/etc/modules-load.d/kvm.conf` = `kvm_amd`; created group `kvm` (your `wsl.conf` boot command `chown root:kvm` was failing with "invalid group"), `clab` added to it | distro `/etc` |
| H4 | `$VAR` / `/mnt/c/...` arguments vanish or become `C:/Program Files/Git/mnt/...` | Git Bash path conversion, and `wsl -- cmd` re-parses through a shell | `MSYS_NO_PATHCONV=1` + `wsl.exe --exec`; wrapper `network/bin/wlab` does both | `bin/wlab` |
| H5 | — | Containerlab runtime dirs on `/mnt/c` are slow and break permissions | Repo stays on Windows (`/mnt/c/...`), runtime copied to `~/clab-runs/<lab>/` (ext4) | `bin/lab` `cmd_up` |
| H6 | `pkill -f "containerlab deploy"` killed my own shell (exit 9) | pattern matched the `bash -c` command line itself | use `pkill -f "[c]ontainerlab deploy"`; `kill` without `-9` is ignored by a stuck deploy | — |
| H7 | — | Distro lacked tools | `apt install sshpass rsync python3 python3-yaml expect` | distro |
| H8 | MACsec / real RDMA not possible | WSL kernel 6.18: no `CONFIG_MACSEC`, no `CONFIG_INFINIBAND`/`rdma_rxe` (has bonding, VRF, ESP/XFRM, netem, RED, DCTCP) | MACsec = config/theory; RDMA → `../roce-rccl/` CTs or NVIDIA Air | `curriculum.md` |
| H9 | `docker ps --format '{{index .Labels "x"}}'` errors → `lab pause` saved nothing, readiness wait skipped | in `docker ps` output `.Labels` is a string, not a map | `{{.Label "x"}}` | `common/lib.sh` `lab_nodes` |

## Arista cEOS 4.37.0F
| # | Symptom | Root cause | Fix | Where |
|---|---|---|---|---|
| A1 | Node never becomes ready; containerlab post-deploy loops on `docker exec -it … Cli`; every command → "Default authorization provider rejects all commands" | Startup config written as **cp1252** (Python default on Windows): an em dash became byte `0x97`; EOS `LoadConfig` is strict UTF-8 → `UnicodeDecodeError` → Sysdb aborts → agents restart forever | Generators write **pure ASCII** (`encoding="ascii"`); `lab up` refuses any non-UTF-8 config (`iconv` check) | `common/gen/ceos.py` `write`, `bin/lab` |
| A2 | Fabric tests "passed"/failed for the wrong reason: ping to a VTEP left via `Management0`, MTU 1500 | containerlab's default cEOS mgmt puts a default route in the **default VRF** | Management in **VRF MGMT** (`management api … vrf MGMT`, `ip route vrf MGMT 0/0`), `CLAB_MGMT_VRF=MGMT` | `common/gen/ceos.py` `header` |
| A3 | Checks run right after boot fail with `Agent:Bgp … is not warm` | BGP agent starts after the CLI | readiness = CLI up **and** `show ip bgp summary` not "not warm" | `common/lib.sh` `node_ready` |
| A4 | `neighbor interface EthernetN …` accepted but no session ever forms | EOS finds unnumbered peers from IPv6 **RAs**, which are only sent with IPv6 routing on | `ipv6 unicast-routing` (+ `ip routing ipv6 interfaces`, `ipv6 enable` on the link) | `ceos-clos5`, `ceos-rail` generators |
| A5 | 1 of 24 unnumbered sessions stuck in `Connect` after boot until the link flapped | boot race: first RA arrives before BGP is ready; next RA ~200 s later | `ipv6 nd ra interval 5` on unnumbered links | same |
| A6 | Jumbo/VXLAN fails over unnumbered links | `fwd0` MTU 1500 (see top) | `fwd0` → 9214 | `bin/lab` |
| A7 | Exported configs start with `> show running-config` | `Cli -c` echoes the command (and a blank line) | stripped with `sed` | `common/lib.sh` `export_config` |
| A8 | `lab check` patterns missed things | `show bfd peers` wraps the State column onto a second block; route legend contains "B E - eBGP" | JSON (`| json` + `jq`) or anchored patterns | checks |
| A9 | Ping between MLAG VTEPs fails at every size | source = **anycast** VTEP 10.255.2.12, shared by both members → reply may land on the other member | test from the unique Loopback0 (also a tutor question) | `ceos-clos3/checks/01-underlay.sh` |
| A10 | EVPN gateway re-originates L2 routes but **no type-5** crosses sites | a VRF with no L3 interface stays inactive on EOS → no EVPN import into it | `Loopback100` in VRF RED on each BGW | `ceos-dci` generator |
| A11 | `qos map dscp 26 to traffic-class 3` never appears in running-config | it equals the EOS default (26→3, 48→6) → no-op | grade the effective map via `show qos maps | json` | `ceos-rail/checks/06-…` |
| A12 | containerlab exits with error on 40-node labs: `node "x" post-deploy: failed CLI configuration` | its post-deploy re-applies the mgmt IP over the CLI and times out under load | ignored by `lab up` when it is the *only* error (mgmt IP is in every startup config); readiness checked afterwards | `bin/lab` `cmd_up` |
| A13 | Not available on cEOS-lab ("not supported on this hardware platform") | software data plane | PFC, PFC watchdog, ECN/WRED, ETS, outer-DSCP propagation, CoPP static classes, hash seed, DLB, segment-security (GBP) → taught on Cumulus/N9Kv (config) or as theory | `curriculum.md` |
| A14 | Works and is useful | software data plane really hashes on L4 ports | RoCEv2-style UDP/4791 with varying source ports spreads over 8/8 spine uplinks; a single flow stays on one | `ceos-rail/checks/05-ecmp-entropy.sh` |
| A15 | A BFD 50 ms × 1 "fault" broke nothing | cEOS keeps up at that rate in the lab | fault dropped | — |
| A16 | `cfgtest` false errors | test node lacks the interfaces the config names, or filtering removed a parent line | test on a node with matching ports; feed the whole file into an aborted config session | `common/probe/cfgtest-ceos.sh` |
| A17 | Removing `neighbor EVPN next-hop-unchanged` from eBGP super-spines changes nothing (the IMET next hop stays the originating VTEP, even after a soft clear) | cEOS keeps the EVPN next hop over eBGP by default; FRR/NX-OS rewrite it. The line stays in the configs because it's portable | the ceos-clos5 fault was replaced by `extcomm-ss` (drop `send-community extended`) | `ceos-clos5/faults/extcomm-ss.sh` |

## NVIDIA Cumulus VX 5.12.1 (vrnetlab)
| # | Symptom | Root cause | Fix | Where |
|---|---|---|---|---|
| C1 | Hand-written NVUE YAML is error-prone | schema is large and version-specific | solution = `nv set` scripts applied to a live dev lab, then `nv config show -o yaml` exported as the startup file | `cvx-clos3/tools/build-solution.sh` |
| C2 | — | vrnetlab applies `/config/startup.yaml` (`nv config patch` + apply) after first boot | bind `cfg/<node>.yaml:/config/startup.yaml`; start configs = hostname only | `cvx-clos3/topo.clab.yml` |
| C3 | ~50 % of routed flows into the MLAG pair dropped (RED → WAN failed, BLUE fine) | each MLAG member used its **own router MAC** behind the shared VTEP; remote VTEPs learned only leaf2's → leaf1 dropped traffic addressed to leaf2's RMAC | `nv set system global anycast-mac 44:38:39:FF:00:12` on both members (now also a fault) | `cvx-clos3` generator |
| C4 | EVPN-MH bond members `NO-CARRIER`, ES "non-df", no peer VTEP | ES ports are **protodown** for `startup-delay` (180 s) after boot **and after every config apply** | lab: `evpn multihoming startup-delay 30`, `mlag init-delay 30` | same |
| C5 | `sudo vtysh -c "show bfd peers"` → unknown command, though BFD works | Cumulus runs BFD in `ptmd`, not FRR `bfdd` | read `Status: Up` in `show bgp neighbors` | `cvx-clos3/checks/01-underlay.sh` |
| C6 | `ip route show <prefix>` shows `nhid 110`, no next hops | kernel nexthop groups | use `sudo vtysh -c "show ip route …"` | same |
| C7 | grep with `set -e -o pipefail` killed the build script silently | `grep` exits 1 on no match | `|| true` | `build-solution.sh` |
| C8 | Not available on VX | — | no gNMI server (use OpenTelemetry / NVUE REST :8765), no MACsec; `nv set qos roce mode lossless` applies **with operational state** (PFC prio 3, ECN TC 0,3 ~146 KB–1.43 MB, trust pcp,dscp) but no ASIC acts on it | `curriculum.md` |
| C9 | — | footprint | ~1.9 GB/node (4 GB allocated), ready ~2–3 min; SSH `cumulus` / `Clab123!`, `sudo` without password | `docs/images.md` |
| C10 | Interfaces with gaps (swp1, swp2, swp5) work | vrnetlab maps by index (tap5 ↔ swp5, same MAC) | nothing to do | — |
| C11 | A node booted from an exported config refuses SSH; every check reads 0/N while the fabric is actually up | `nv config show -o yaml` exports `system aaa user cumulus hashed-password: '*'`, which locks the account when the YAML is re-applied | every export drops that line (`grep -v`), so vrnetlab's `Clab123!` stays | `common/lib.sh` `export_config`, `common/cvx-build-solution.sh` |
| C12 | `nv set vrf default router bgp address-family l2vpn-evpn enable off` on a spine changes nothing: EVPN keeps flowing and every check still passes | NVUE keeps the per-neighbor `neighbor swpN address-family l2vpn-evpn enable on`, which still activates EVPN on each session | to turn EVPN off on a switch, disable it per neighbor (`cvx-clos5` fault `evpn-off-ss`) | `cvx-clos5/faults/evpn-off-ss.sh` |

## Cisco N9Kv-lite 10.6.4.M (vrnetlab) — labs still being built, findings so far
| # | Symptom | Root cause | Fix | Where |
|---|---|---|---|---|
| N1 | `make docker-image` finds no image | vrnetlab `cisco/n9kv` needs the file named `n9kv-<version>.qcow2` | copy as `n9kv-9300-lite-10.6.4.M.qcow2` (NAS original untouched) → tag `vrnetlab/cisco_n9kv:9300-lite-10.6.4.M` | `docs/images.md` |
| N2 | VM won't start | needs `/dev/kvm` (H3) | — | — |
| N3 | RAM budget | ~8.5 GB/node, also with `QEMU_MEMORY=6144` (vrnetlab default 10 GB) | budget 8.5 GB/node | `curriculum.md` |
| N4 | Not available | — | `feature macsec` absent, `evpn esi multihoming` rejected, BGP PIC backup unsupported for EVPN next hops; PFC/ECN/WRED/PFC-watchdog/CoPP/TRM/Multi-Site/PIM BiDir/gNMI/POAP accepted | `curriculum.md` |
| N5 | One N9Kv stays "unhealthy" with half its config (leaf2 stopped at `policy-map type qos` / `class ROCE`). About an hour later its container **exits** and the VM is gone | vrnetlab types the startup config into the serial console line by line (scrapli). The session can stall on a prompt match: `CRITICAL operation timed out`, later `ScrapliTimeout` crashes the launcher and the container stops. It is intermittent; leaf1 took the identical config | `lab up` gives each N9Kv only `hostname` + `boot nxos` on the console. Once the VM is healthy it pushes the full config (`<node>.full`) over SSH and saves it (`n9k_push_full`; device output in `~/clab-runs/<lab>/push-<node>.log`) | `bin/lab` `cmd_up`, `common/lib.sh` `n9k_push_full` |
| N6 | A reloaded N9Kv stops at `loader >` instead of booting NX-OS | The vrnetlab image boots its bootflash image from the VM's boot menu, so `show boot` says `NXOS variable not set`. Nothing in the startup config tells the loader what to boot after a reload | every generated N9Kv config starts with `boot nxos bootflash:/nxos64-cs-lite.10.6.4.M.bin`. `lab up` also runs `n9k_boot_guard` on every N9Kv: if the next-reload variable is unset (for example in saved learner work), it sets it from the image on the node's own bootflash, then runs `copy running-config startup-config` | `common/lib.sh` `n9k_boot_guard`, `bin/lab` `cmd_up`, `n9k-clos/tools/gen.py` |
| N7 | vPC to h1 down (`Po1(SD)`, no members); h1's LACP partner MAC is all zeros | NX-OS silently refuses `channel-group` when the member doesn't match the port-channel: `Port-channel MTU 1500 doesn't match the interface MTU 9216`, then `port not compatible: [Port priority-flow-control]`. The startup push hides the error. Peer-link MTU can't be set at all (it is jumbo by default) | `mtu 9216` on port-channel1; member Eth1/5 gets `mtu 9216` and `priority-flow-control mode on` **before** `channel-group`. The peer-link gets no MTU lines | `n9k-clos/tools/gen.py` |
| N8 | TRM never sees a receiver: `show ip igmp groups vrf RED` stays empty on the receiver's leaf, IGMP counters stay at 0, and the SVI's queries never reach the host | N9Kv-lite doesn't hand IGMP from front-panel ports to the control plane (on leaf1 and leaf3 alike). IGMP that arrives decapsulated over VXLAN is processed, which made the first TRM test pass for the wrong reason: the group was bridged over a stretched VLAN 20 and routed on leaf1 | VLAN 20 exists only on leaf3, so multicast to h3 really needs TRM; `ip igmp static-oif 226.1.1.1` on leaf3 Vlan20 stands in for h3's join. MVPN, the (S,G) tree and forwarding are all real | `n9k-clos/tools/gen.py` |
| N9 | TRM control plane complete (ngmvpn (S,G) on both ends) but no packets reach the receiver | The L3VNI's underlay group 225.3.3.3 was outside the underlay RP's `group-list 239.0.0.0/8`, so `(*, 225.3.3.3)` had `Incoming: Null, RPF nbr 0.0.0.0` and the spines held no state | underlay RP `group-list 224.0.0.0/4` covers the L2 BUM groups and the TRM group (a good lesson for learners) | `n9k-clos/tools/gen.py` |
| N10 | After the vPC peer-link goes down and comes back, the secondary's vPC member port stays `Internal-Fail errDisabled` (`Error disabled. Reason: BCM API failed`). Bouncing the port or port-channel, or re-adding channel-group, doesn't clear it | N9Kv-lite's emulated ASIC fails to re-program a port that vPC suspended | no peer-link-down fault on N9Kv: `n9k-clos` uses `keepalive-leaf2` instead. A node in this state needs a reload or a redeploy | `n9k-clos/faults/keepalive-leaf2.sh` |

## Linux hosts (`labhost`) and FRR
| # | Note | Where |
|---|---|---|
| L1 | Hosts are fixed infrastructure (bond/IP/routes via `exec` at deploy); `lab pause` saves switch configs only | `common/labhost/host.sh`, lab `hosts/` |
| L2 | `roce-gen` = RoCEv2-shaped UDP/4791 with DSCP 26/48 and source-port ranges (scapy) — classification/entropy tests, not real RDMA | `common/labhost/bin/roce-gen` |
| L3 | `macgen N` = N ARP probes from distinct MACs → N EVPN type-2 routes (scale drill) | `common/labhost/bin/macgen` |
| L4 | FRR WAN routers use Linux VRFs per tenant so the WAN can never leak RED↔BLUE | lab `hosts/wan1/net.sh` |
| L5 | After an MTU fault is reverted, a routed jumbo ping from a host still fails ("message too long, mtu=1500") for about 10 min | The host cached the lower path MTU from the ICMP frag-needed it got during the fault. VXLAN-only paths don't do this, because the ICMP goes to the leaf VTEP | the check runs `ip route flush cache` before the DF ping | `cvx-ai-pod/checks/03-rails.sh` |
| L6 | A check or watcher hangs forever on an SSH call to a VM node that is rebooting | vrnetlab's qemu listens on TCP/22 even while the guest is down, so `ConnectTimeout` never fires and ssh waits for a banner that doesn't come | `_ssh` adds `ServerAliveInterval=10`, `ServerAliveCountMax=3` and a hard `timeout ${SSH_TIMEOUT:-300}` | `common/lib.sh` `_ssh` |
| L7 | In the scaffolded start state, the `ceos-rail` entropy check hung for over an hour | `roce-gen` uses scapy `send()`, which resolves the next hop by ARP for each packet. With no gateway yet (rail subnets not built), 2000 packets × ARP retries take more than an hour | the check runs `timeout 60 roce-gen …` inside the host | `ceos-rail/checks/05-ecmp-entropy.sh` |

## Build-time verification
`network/common/verify-lab.sh <lab>`: start configs boot → solution converges with every check passing → every fault breaks ≥ 1 check and recovers after reveal → pause saves configs → resume restores them and all checks pass. A lab is only committed after this passes.
