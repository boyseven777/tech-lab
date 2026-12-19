---
summary: Leaf-spine Containerlab curriculum (cEOS / Cumulus VX / N9Kv / multivendor) — how to invoke the Socratic tutor, spin labs up/down, pause/resume, and where progress is kept
last_verified: 2026-12-12
status: build in progress — see PLAN.md; commands below are the interface being built and are verified lab-by-lab before hand-over
---
# network/ — Leaf-Spine Curriculum & Containerlab Labs

Learn leaf-spine fabric design and operations (basic → intermediate → advanced, 8 domains, 3 vendors + multivendor)
with **one Socratic tutor session** that spins the right lab up when a topic needs hands-on work and tears it down
when you pause. Build plan and decisions: [`PLAN.md`](PLAN.md). Topic matrix and feasibility marks: [`curriculum.md`](curriculum.md).
Every workaround that makes the virtual labs work (WSL keepalive, KVM, cEOS `fwd0`/UTF-8/MGMT VRF, Cumulus RMAC/timers, N9Kv naming…): [`LAB-QUIRKS.md`](LAB-QUIRKS.md).

## 1. Where it runs
| Machine | Can do |
|---|---|
| **win11-workstation** — WSL distro **`Containerlab`** (Debian 12, user `clab`, containerlab 0.83.0, Docker 27.5, `/dev/kvm`, 110 GB RAM via `.wslconfig` `memory=112GB` `swap=16GB`) | Everything: tutor **and** labs |
| fedora-laptop / macbook-pro | Tutor in **theory-only mode** (diagnostics, design exercises, quizzes, progress sync). `lab-up` refuses here — no local Containerlab |

## 2. One-time prerequisites
| # | Check | Owner |
|---|---|---|
| 1 | Claude Code started from this repo (`Documents\tech-lab`) so the repo skills in `.claude/skills/` load | You |
| 2 | `socratic-tutor` plugin installed (`/plugin` → shows `socratic-tutor`) | You (done) |
| 3 | Images built in the `Containerlab` distro: `ceos:4.37.0F`, `vrnetlab/cisco_n9kv:9300-lite-10.6.4.M`, `vrnetlab/nvidia_cumulus-vx:5.12.1`, `labhost:latest` — see [`../docs/images.md`](../docs/images.md) | Me |
| 4 | `git pull --ff-only` at session start (progress file syncs across workstations) | Tutor does it |

## 3. Starting a tutoring session
Say any of these in Claude Code (or type the slash command):

| You type | What happens |
|---|---|
| `/fabric-tutor` or "tutor me on leaf-spine" | Resumes from your saved skill map; first time ever → short diagnostic (3–5 questions, one at a time) to place you per domain |
| `/fabric-tutor <domain> [basic\|intermediate\|advanced]` e.g. `/fabric-tutor overlay intermediate` | Jumps to that branch of the skill map (still diagnoses it first if it has never been assessed) |
| `/fabric-tutor review` | Spaced-review drill across everything you've already reached level ≥ 3 on |
| `/fabric-tutor exam [domain]` | Final mixed assessment (one question per subskill + an integrative problem) |
| `/fabric-tutor theory` | Never spin up labs this session (forced on fedora/macbook) |

Domains: `topology · underlay · overlay · redundancy · security · dci · qos · automation`.

### What the tutor does, step by step
| Step | Tutor action |
|---|---|
| 1 | `git pull`, reads `curriculum.md` + `notes/progress/fabric-tutor.md` (skill map, levels 0–5, misconceptions, last lab) |
| 2 | Hands control to **`socratic-tutor`**: one question at a time, no lecturing; levels raised only after 2+ independent checks |
| 3 | When a subskill is hands-on (**H**/**C** in the matrix) it proposes a lab; if the topic exists on several vendors it **always asks you which vendor** (cEOS / Cumulus / multivendor; NX-OS only if you ask for it), except the **mandatory dual-vendor topics** in [`curriculum.md`](curriculum.md) "Vendor policy" (MLAG, telemetry models), where it runs the Arista and Cumulus labs back to back |
| 4 | Calls **`lab-up`** → preflight (RAM, images, any other lab running → offers to pause it) → deploy → waits healthy → prints an access table |
| 5 | You configure the devices yourself; the tutor grades with **`lab-check`** against **live device output**, never your description |
| 6 | Break-fix drills: tutor silently runs **`lab-fault`**, you diagnose; `lab-fault --reveal` afterwards |
| 7 | You say **"pause"** → **`lab-pause`**: saves your configs, destroys the lab, writes the skill map, commits + pushes |

## 4. Things you can say mid-session
| Say | Effect |
|---|---|
| `show progress` | ASCII skill map with levels |
| `harder` / `easier` | Adjust difficulty |
| `just tell me` | Direct answer for this one question, then back to Socratic mode |
| `save state` | Writes the skill map to `notes/progress/fabric-tutor.md` (lab keeps running) |
| `pause` / `pause the session` | Save configs + destroy lab + save state + commit (see §6) |
| `switch to <vendor>` / `switch lab to <lab>` | Pauses the current lab (your work kept) and brings up the other one |
| `check my work` | Runs `lab-check` for the current task and discusses the result |
| `give me a fault` / `reveal` | Inject a hidden fault / reveal what was broken |
| `reset this lab` | Destroy and redeploy from blank start configs (your saved work for that lab is kept unless you say "discard") |
| `load the solution` | Redeploy with the reference solution (spoilers — tutor confirms first) |
| `attach telemetry` / `attach automation` / `attach ztp` | Adds an add-on stack to the running lab |

## 5. Calling the lab skills directly (no tutor)
| Skill | Usage |
|---|---|
| `/lab-up <lab> [--start\|--resume\|--solution] [--with telemetry,automation,ztp]` | Deploy. Default: `--resume` if you have saved work for that lab, else `--start` (blank: hostname + mgmt only) |
| `/lab-pause [--discard]` | Save running configs → `notes/progress/work/<lab>/`, destroy, commit. `--discard` skips the save |
| `lab hold` / `lab unhold` | Short break: save configs, then freeze the lab in place (`docker pause`); `unhold` thaws it in seconds, BGP/BFD reconverge in ~1 min. RAM stays in use and a reboot loses the frozen lab, so use `pause` for overnight |
| `/lab-check <task-id>` | Run the checks for a task, show pass/fail with the evidence |
| `/lab-fault [<id>\|random] [--reveal]` | Inject a break-fix fault / reveal it |
| `/lab-up --list` | Catalog with RAM, node counts, and which domains each lab covers |

Without Claude (or from Gemini), the same thing via the CLI. Inside the distro (`wsl -d Containerlab`) it is on PATH as `lab`; from Windows Git Bash use the wrapper `network/bin/wlab` (handles path conversion):
```bash
lab list                       # inside the distro
lab up ceos-clos3 --start
lab console leaf1              # interactive device CLI (needs a real terminal)
lab exec leaf1 "show mlag"     # one-off command, any vendor
lab check all
lab hold                       # short break: freeze in place (lab unhold to continue)
lab pause
network/bin/wlab status        # same CLI from Windows / Claude Code
```

## 6. Pause / resume — what is kept where
| Item | Location | In git? |
|---|---|---|
| Skill map, levels, misconceptions, last lab/task | `notes/progress/fabric-tutor.md` | ✅ |
| Your device configs at pause time | `notes/progress/work/<lab>/<node>.cfg` | ✅ (text only) |
| Lab runtime dir (`clab-<lab>/`, generated certs, inventory) | `~/clab-runs/<lab>/` in the `Containerlab` distro — never edit | ❌ |
| Keepalive (hidden `wsl.exe` holding the distro open while a lab runs) | `~/clab-runs/.keepalive.pid` | ❌ |
| Images | `~/clab-images/` in the distro; canonical copies on the NAS | ❌ |

Resume = `/fabric-tutor` (or `/lab-up <lab>`): it redeploys and pushes your saved configs back onto the nodes.
Only one lab runs at a time; add-ons attach to whichever lab is up.

## 7. Lab catalog
| Lab | Vendor | ~RAM | Focus |
|---|---|---|---|
| `ceos-clos3` | Arista | 14 GB | 3-stage Clos, underlay, EVPN, MLAG/ESI, border/WAN, FW insertion, QoS |
| `ceos-clos5` | Arista | 30 GB | Super-spine 5-stage, ASN schemes, RT filtering, scale drill |
| `ceos-dci` | Arista | 18 GB | DCI: BGW, Inter-AS A/B/C, Multi-Pod vs Multi-Site, IPsec |
| `ceos-rail` | Arista | 40 GB | 8-rail AI fabric, non-blocking, RoCE QoS |
| `ceos-dragonfly` | Arista | 14 GB | Dragonfly vs fat-tree |
| `cvx-clos3` | Cumulus | 28 GB | NVUE, BGP unnumbered, MLAG, EVPN-MH / DF |
| `cvx-clos5` | Cumulus | 48 GB | 5-stage on Cumulus |
| `cvx-ai-pod` | Cumulus | 72 GB | NCP-AIN style rail-optimized compute + front-end fabric, `nv set qos roce` |
| `n9k-clos` | NX-OS | 64 GB | OSPF+iBGP, vPC, PIM/BiDir underlay, TRM, POAP |
| `n9k-multisite` | NX-OS | 80 GB | EVPN Multi-Site with anycast BGWs |
| `mv-interop` | Mixed | 35 GB | EVPN/underlay/QoS interop |
| `mv-dci` | Mixed | 45 GB | Multivendor Multi-Site / RFC 9014 |
| add-ons | — | ≤ 4.5 GB | `telemetry` (gnmic/Prometheus/Grafana), `automation` (Ansible/Batfish/SuzieQ), `ztp` |

## 8. Per-lab folder layout
| Path | Content | Learner may read? |
|---|---|---|
| `<lab>/README.md` | Topology diagram, addressing, tasks | ✅ |
| `<lab>/topo.clab.yml` | Containerlab topology | ✅ |
| `<lab>/configs/start/` | Blank start configs | ✅ |
| `<lab>/configs/solution/` | Reference solution | ⚠️ spoilers |
| `<lab>/TUTOR.md` | Subskills, diagnostic questions, misconceptions | ⚠️ tutor-only |
| `<lab>/checks/`, `<lab>/faults/` | Grading checks, break-fix injectors | ⚠️ tutor-only |

## 9. Troubleshooting
| Symptom | Fix |
|---|---|
| `lab-up` says another lab is running | Say "pause" first, or let it offer to pause the other lab |
| `lab-up` refuses: not enough RAM | `wsl -d Containerlab -- free -g`; destroy stray labs (`lab status`); check `.wslconfig` still has `memory=112GB` |
| N9Kv / Cumulus node stuck `starting` | VM nodes take 3–8 min; `docker logs -f clab-<lab>-<node>`; check `/dev/kvm` exists in the distro |
| Tutor doesn't load the skills | Start Claude Code from the repo root; `/skills` should list `fabric-tutor`, `lab-up` … |
| Progress differs between machines | `git pull --ff-only` in the repo; the tutor commits + pushes on every pause |

## 10. Reality limits
Virtual data planes don't implement PFC pause frames, ASIC ECN marking, DCQCN, DLB, flowlet/packet spraying or INT —
those are **C** (config/show) or **T** (theory) in [`curriculum.md`](curriculum.md), with Linux-side emulation where useful.
Real RDMA: [`../roce-rccl/`](../roce-rccl/README.md) (Proxmox CTs 311/312) or NVIDIA Air.
