# Handoff: leaf-spine lab catalog build (in progress)

Last updated: 2026-12-12 17:50 HKT, by Claude Opus 5.5 (session `f4a54457`).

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

| Lab | Verify result | Next action |
|---|---|---|
| `ceos-clos3` | ✅ all steps | Committed `d2217e3` |
| `ceos-dci` | ✅ all steps (start 79 s, solution 126 s, 4 faults, pause/resume) | Committed together with this file |
| `ceos-clos5` | ⚠️ start, solution and pause/resume pass. 3 faults break **no** check: `ipv6-off-p2l3`, `nhu-missing-ss1`, `spine-asn-p3s2` | See "Fix ceos-clos5" below |
| `cvx-clos3` | ❌ "solution converges" failed with 0/N on every SSH check. **Root cause found and fixed** (quirk C11) | Re-verify |
| `ceos-rail` | Queued in background run `bapsep3df` after cvx-clos3 (about 30–40 min) | Read `/tmp/verify-ceos-rail.out`. If the run died, re-run verify |
| `ceos-dragonfly` | Dev checks 17/17, never verified | Run verify |
| `cvx-ai-pod` | Dev checks 29/29, never verified. Its solution YAMLs had the same C11 bug (fixed) | Run verify |
| `n9k-clos` | Generator and configs only (`tools/gen.py`); never deployed; RAM_GB=55 | Deploy, debug, then write checks, faults, README and TUTOR |
| `n9k-multisite`, `cvx-clos5`, `mv-interop`, `mv-dci` | Not started | Build from the PLAN.md catalog |
| Add-ons `telemetry`, `automation` | Written, untested | Test with `lab attach <addon>` after fixing to-do 1 |
| Add-on `ztp` | Not started | — |

## Fix ceos-clos5 (3 weak faults)

| Fault | Likely reason no check fails | Suggested fix |
|---|---|---|
| `ipv6-off-p2l3` | No check covers pod-2 leaf3 (p2l3) | Add a check: p2l3 unnumbered sessions to both spines are up, or loopback reachability from another pod |
| `nhu-missing-ss1` | Missing next-hop-unchanged on super-spine 1 doesn't break reachability after convergence | Check the EVPN/BGP next-hop seen on a remote-pod leaf (it must be the originating VTEP Lo1), or pick a different fault |
| `spine-asn-p3s2` | Check 01 tests spine p3s1, not p3s2 | Extend check 01 to every spine, or point the fault at p3s1 |

The rule (from verify-lab.sh) is that each fault must make at least one check fail and then recover after `--reveal`.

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

Unverified labs are deliberately not committed. They exist only in this working tree on `win11-workstation`: `ceos-clos5/`, `ceos-rail/`, `ceos-dragonfly/`, `cvx-clos3/`, `cvx-ai-pod/`, `n9k-clos/`, `common/addons/` and `common/cvx-build-solution.sh`. An agent on another machine won't see them.
