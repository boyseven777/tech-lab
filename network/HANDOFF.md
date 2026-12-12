# Handoff: leaf-spine lab catalog build (in progress)

Last updated: 2026-12-12 20:15 HKT, by Claude Opus 5.5 (session `f4a54457`).

This file is for any agent picking up the build. Read these first: `../AGENTS.md`, [PLAN.md](PLAN.md) (decisions, catalog, live build-status table, to-dos), [LAB-QUIRKS.md](LAB-QUIRKS.md) (every workaround) and [README.md](README.md) (how the tutor and the `lab` CLI work).

## Ground rules from the owner (don't re-ask)

| Rule | Detail |
|---|---|
| Hand over only when the whole catalog is verified | `verify-lab.sh <lab>` must pass every step |
| One lab at a time | `lab up` refuses while another lab is active (exit 3) |
| Commit only verified labs | `git pull --rebase`, commit, push. Use the trailer `Co-Authored-By: <model> <noreply@anthropic.com>` |
| Never commit images | No `.tar`, `.qcow2`, or `clab-*/`. Images live in `~/clab-images` inside the distro |
| Tutor always asks the vendor | Don't add a "default vendor" |
| Look and UI | Keep the Skins mod. Don't add UI mods |

## Where things run

| Item | Value |
|---|---|
| WSL distro | `Containerlab` (Debian 12, user `clab`, about 110 GB RAM, containerlab 0.83.0) |
| From Windows / Git Bash | `network/bin/wlab <cmd>` (wraps `wsl -d Containerlab --exec`) |
| Inside the distro | `lab <cmd>`, a symlink to `network/bin/lab` |
| Full verification | `wsl -d Containerlab --exec bash /mnt/c/Users/Adrian/Documents/tech-lab/network/common/verify-lab.sh <lab> > /tmp/verify-<lab>.out 2>&1`, then `grep '^###' /tmp/verify-<lab>.out` |
| Verify logs | `/tmp/verify-<lab>.out` (summary), `.log` and `-fault.log` (detail) in the distro. `/tmp` is wiped by `wsl --shutdown`; copies are in `~/clab-runs/verify-logs/` |
| Active lab | `cat ~/clab-runs/.active` (empty means none). Clean up with `lab pause --discard` |
| Dev deploys (bypassing `lab up`) | Run `keepalive_start` first (quirk H2) and set cEOS `fwd0` MTU to 9214 by hand (quirk A-series) |

## Status per lab

| Lab | State | Next action |
|---|---|---|
| `ceos-clos3`, `ceos-dci`, `ceos-rail`, `ceos-dragonfly` | ✅ verified | Committed |
| `cvx-clos3` | Fixed and tested live (20:00): `mtu-spine2` breaks a new check (8900-byte DF ping sourced on each spine), and `vni-leaf3` now applies (unset the old VNI first; it was NVUE-invalid) and recovers | Re-verify running (chain started 20:03) |
| `ceos-clos5` | Fixed and tested live: fault `nhu-missing-ss` replaced by `extcomm-ss` (LAB-QUIRKS A17: cEOS keeps the EVPN next hop on eBGP anyway). Breaks 6 checks and recovers | Re-verify queued in the same chain |
| `cvx-ai-pod` | Fixed: the jumbo check runs `ip route flush cache` first. The stale host PMTU was proven in a netns test (LAB-QUIRKS L5) | Re-verify queued in the same chain |
| `n9k-clos` | Generator and configs only; never deployed; RAM_GB=55 | Deploy after the chain ends (one lab at a time) |
| `n9k-multisite`, `cvx-clos5`, `mv-interop`, `mv-dci` | Not started | Build from the PLAN.md catalog |
| Add-ons `telemetry`, `automation` | Written; `cmd_attach` fixed; untested | `lab attach <addon>` on a running lab |
| Add-on `ztp` | Not started | — |

Chain progress: `cat ~/clab-runs/verify-chain.status`. Results: `grep '^###' ~/clab-runs/verify-logs/verify-<lab>.out`. Expected end: about 21:20 HKT.

## Detached verify chain (running unattended)

`common/verify-chain.sh` was started with `setsid nohup` inside the distro. It started at 18:28 HKT (after the first queue ended) and verifies **cvx-clos3 → ceos-clos5 → ceos-dragonfly → cvx-ai-pod**. The run doesn't depend on any Claude session.

| Item | Where |
|---|---|
| Progress | `cat ~/clab-runs/verify-chain.status` (one `<lab> exit=N` line per lab, then `chain done`) |
| Per-step results | `grep '^###' ~/clab-runs/verify-logs/verify-<lab>.out` |
| Still running? | `pgrep -af '[v]erify-'` |
| Expected end | About 21:00 HKT on 2026-12-12 |

What to do next: commit every lab whose verify shows all PASS, together with the PLAN.md table. Then work on whatever failed, then `n9k-clos`.

## C11 fix (done, not yet verified live)

- `nv config show -o yaml` exports `hashed-password: '*'` for user `cumulus`, which locks SSH when the config is re-applied.
- The line was removed from `cvx-clos3/configs/solution/*.yaml` and `cvx-ai-pod/configs/solution/*.yaml`.
- The export paths now drop it: `common/lib.sh` (`export_config`, used by pause) and `common/cvx-build-solution.sh`.

## Open to-dos (also in PLAN.md)

| # | To-do |
|---|---|
| 1 | `bin/lab` `cmd_attach`: run `bash ./attach.sh` (rsync drops +x). Edit only while no verify run is using `bin/lab` |
| 2 | `curriculum.md`: ECMP entropy = H on cEOS, MACsec = C on cEOS only, Dragonfly = H |
| 3 | `n9k-clos`: README, TUTOR, checks and faults after the first live deploy |
| 4 | After each verify: update the PLAN.md build-status table and LAB-QUIRKS.md, then commit |
| 5 | Final handover to the owner only when every lab passes verification |

## Uncommitted work on this machine

Unverified labs are deliberately not committed. They exist only in this working tree on `win11-workstation`: `ceos-clos5/`, `cvx-clos3/`, `cvx-ai-pod/`, `n9k-clos/`, `common/addons/` and `common/cvx-build-solution.sh`. An agent on another machine won't see them.
