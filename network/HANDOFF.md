# Handoff: leaf-spine lab catalog build (complete)

Last updated: 2026-12-13 19:10 HKT, by Claude Opus 5.5 (session `f4a54457`).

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
| When everything is done | Owner asked (2026-12-13): put the PC to sleep after the last commit (`rundll32.exe powrprof.dll,SetSuspendState 0,1,0` from PowerShell) |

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

Owner rule (2026-12-13): **scaffold start configs by level** (PLAN.md "Scaffolding by level"). Basic labs from scratch, harder labs pre-build the prerequisite layers. `verify-lab.sh` checks that the start state leaves work for the learner.

| Item | State |
|---|---|
| All 12 labs | ✅ verified with `verify-lab.sh` (start, start state, solution, every fault, pause/resume) and committed. Per-lab results: PLAN.md build-status table |
| Add-ons `telemetry`, `automation`, `ztp` | ✅ tested on `mv-dci` (cEOS + N9Kv); `ztp` is level P by design |
| `lab hold` / `lab unhold` | ✅ new (owner request 2026-12-13): freeze a lab for a short break. Tested on `mv-dci`: hold 8 s, unhold 0 s, all checks pass 66 s later |

## Re-verifying a lab

`common/verify-chain.sh <labs…>` runs `verify-lab.sh` for each lab, one after another. It waits until no other verify is active. Start it detached inside the distro (`setsid nohup bash …/verify-chain.sh <lab> >/dev/null 2>&1 </dev/null &`). Progress: `cat ~/clab-runs/verify-chain.status`; steps: `grep '^###' /tmp/verify-<lab>.out`. `verify-lab.sh` refuses to run if the learner has saved work for that lab in `notes/progress/work/<lab>/`.

## Open to-dos (also in PLAN.md)

| # | To-do |
|---|---|
| 1 | Any change to a lab: rerun its `verify-lab.sh`, update PLAN.md and LAB-QUIRKS.md, then commit |

## Uncommitted work on this machine

None: everything is committed and pushed.
