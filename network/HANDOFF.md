# Handoff: leaf-spine lab catalog build (in progress)

Last updated: 2026-12-12 18:00 HKT, by Claude Opus 5.5 (session `f4a54457`).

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
| `ceos-clos5` | ⚠️ was: 3 faults broke no check. Checks and faults are now fixed (see below) | Re-verify |
| `cvx-clos3` | ❌ "solution converges" failed with 0/N on every SSH check. **Root cause found and fixed** (quirk C11) | Re-verify |
| `ceos-rail` | Queued in background run `bapsep3df` after cvx-clos3 (about 30–40 min) | Read `/tmp/verify-ceos-rail.out`. If the run died, re-run verify |
| `ceos-dragonfly` | Dev checks 17/17, never verified | Run verify |
| `cvx-ai-pod` | Dev checks 29/29, never verified. Its solution YAMLs had the same C11 bug (fixed) | Run verify |
| `n9k-clos` | Generator and configs only (`tools/gen.py`); never deployed; RAM_GB=55 | Deploy, debug, then write checks, faults, README and TUTOR |
| `n9k-multisite`, `cvx-clos5`, `mv-interop`, `mv-dci` | Not started | Build from the PLAN.md catalog |
| Add-ons `telemetry`, `automation` | Written, untested | Test with `lab attach <addon>` after fixing to-do 1 |
| Add-on `ztp` | Not started | — |

## ceos-clos5 fault fixes (done 17:58, not yet verified live)

| Change | Why |
|---|---|
| Check 01 now covers all 6 pod spines (was p1s1, p2s2, p3s1) | Catches `spine-asn-p3s2` |
| Check 03 adds a ping from h11 to h23 (p2l3) | Catches `ipv6-off-p2l3` |
| `ipv6-off-p2l3` also removes `ip routing ipv6 interfaces` | `no ipv6 enable` alone left the sessions up |
| `nhu-missing-ss1` is renamed `nhu-missing-ss` and now hits both super-spines | With one super-spine broken, the other still delivered the correct next hop; the IMET next-hop check now fails |

Next: `verify-lab.sh ceos-clos5`. If `ipv6-off-p2l3` still breaks nothing, replace it with a fault that does.

## Detached verify chain (running unattended)

`common/verify-chain.sh` was started with `setsid nohup` inside the distro. It waits for the current queue (cvx-clos3, then ceos-rail) to finish, then verifies **cvx-clos3 → ceos-clos5 → ceos-dragonfly → cvx-ai-pod**. The run doesn't depend on any Claude session.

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

Unverified labs are deliberately not committed. They exist only in this working tree on `win11-workstation`: `ceos-clos5/`, `ceos-rail/`, `ceos-dragonfly/`, `cvx-clos3/`, `cvx-ai-pod/`, `n9k-clos/`, `common/addons/` and `common/cvx-build-solution.sh`. An agent on another machine won't see them.
