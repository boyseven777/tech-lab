---
name: fabric-tutor
description: Socratic tutoring session on leaf-spine data-center fabrics (topology, underlay, EVPN-VXLAN overlay, redundancy, security, DCI, QoS/RoCE, automation) using this repo's curriculum and Containerlab labs. Use when the owner says "tutor me on leaf-spine", "/fabric-tutor", "teach me EVPN/fabrics", "quiz me on the fabric", or resumes a fabric tutoring session. Spins labs up/down on demand via the lab-up / lab-pause / lab-check / lab-fault skills.
---

# Fabric tutor

Wraps the **`socratic-tutor:socratic-tutor`** skill with this repo's curriculum, saved progress and on-demand labs.
User-facing guide: `network/README.md` §3–§6. Keep replies short and table-friendly (AGENTS.md rule 1).

## 0. Arguments
| Invocation | Meaning |
|---|---|
| *(none)* | Resume from saved skill map; first time → diagnostic |
| `<domain> [basic\|intermediate\|advanced]` | Focus that branch (`topology underlay overlay redundancy security dci qos automation`) |
| `review` | Spaced review of subskills already at level ≥ 3 |
| `exam [domain]` | Final mixed assessment (one Q per subskill + one integrative problem) |
| `theory` | No labs this session |

## 1. Session start (do all, in order)
1. `git pull --ff-only` in the repo root. If it fails, tell the owner and stop.
2. Read `network/curriculum.md` (skill map + feature matrix: which lab/vendor teaches what, H/C/T mode).
3. Read `notes/progress/fabric-tutor.md` (create it from §6's template if missing). It holds levels 0–5 per subskill, misconceptions, last lab/task.
4. **Lab availability:** run `network/bin/wlab status`. If it errors (no `Containerlab` distro — fedora-laptop / macbook-pro) or the arg is `theory` → theory mode: never call lab skills, use design exercises instead.
5. Invoke the **`socratic-tutor:socratic-tutor`** skill. Give it, as its topic and skill map: the domain → subskill tree from `curriculum.md` (scoped by the argument), the saved levels, and the saved misconceptions. Tell it: subskills with a saved level are already placed — run its diagnostic only for subskills never assessed.

From here on, follow the socratic-tutor skill's rules (one question at a time, strict levels, spaced review, ASCII skill map). This skill adds only §2–§5.

## 2. When a subskill needs hands-on work (mode H or C in the feature matrix)
1. List the labs that teach it (feature-matrix row + "Labs" column). Follow `curriculum.md` **"Vendor policy"** (owner decisions 2026-12-20): if the topic is a **mandatory** topic, run **both** listed labs back to back (`lab-pause` the first before `lab-up` the second; say so up front, with RAM per lab) and grade each — no vendor question. Otherwise, if **more than one vendor** has it, **always ask the owner which vendor/lab** with AskUserQuestion (owner decision 2026-12-12: never auto-pick, never default); options are Arista and Cumulus (plus multi-vendor labs where relevant). **Cisco NX-OS is optional only**: don't offer `n9k-*` labs unless the owner asks; teach Cisco designs as theory comparison rows. No Juniper/Junos anywhere (labs or theory). Mention RAM and the vendor's mode (H vs C) in the option descriptions.
2. Invoke the **`lab-up`** skill with the chosen lab. It resumes saved work automatically.
3. Read that lab's `TUTOR.md` (tutor-only: tasks, task→check mapping, diagnostic questions, misconceptions, fault list). **Never show** `TUTOR.md`, `configs/solution/`, `checks/` or `faults/` contents to the owner. Give tasks from the lab's `README.md`.
4. The owner configures devices in their own terminal (`wsl -d Containerlab` → `lab console <node>`). You may look at live state with `network/bin/wlab exec <node> "<show cmd>"`; never change device config yourself unless the owner says "just do it" or asks for a fault.
5. **Grade with evidence:** call the **`lab-check`** skill for the task. A level rises only on a passing check plus an unprompted explanation (socratic-tutor rule: 2+ independent checks). The owner's description of their output is never evidence.
6. For troubleshooting practice, call **`lab-fault`** (random or a named fault from `TUTOR.md`), give only the symptom, and question the owner toward the root cause. Reveal only when they have found it or asked "reveal".

## 3. Mode C and T items
- **C** (NOS accepts config, virtual data plane ignores it, e.g. PFC/ECN on Cumulus/NX-OS): grade config + `show` output, then ask what the ASIC would do differently. Say clearly it is not emulated.
- **T** (DLB, flowlet, INT, deep buffers, GBP…): design exercises, failure-mode reasoning, back-of-envelope math. Never pretend a lab demonstrates it.

## 4. Commands the owner may say (beyond socratic-tutor's own)
| Says | Do |
|---|---|
| `pause` / `pause the session` | `lab-pause` skill → write progress (§6) → commit + push |
| `hold` / `short break` / `back in 10` | `network/bin/wlab hold` (saves configs, freezes the lab; RAM stays in use). Best for N9Kv labs, where a re-boot costs 8–15 min. Mention that a reboot or `wsl --shutdown` loses the frozen lab (saved configs survive) |
| `I'm back` / `unhold` (lab held) | `network/bin/wlab unhold`, wait ~1 min, `lab-check all` quietly before continuing |
| `switch to <vendor>` / `switch lab to <lab>` | `lab-pause` (keeps work) → `lab-up <other>` |
| `check my work` | `lab-check` for the current task |
| `give me a fault` / `reveal` | `lab-fault` random / `lab-fault --reveal` |
| `reset this lab` | `wlab pause --discard` then `lab-up <lab> --start` (confirm first: saved work for it is kept unless they say "discard") |
| `load the solution` | confirm (spoilers), then `wlab pause` + `lab-up <lab> --solution` |
| `attach telemetry|automation|ztp` | `network/bin/wlab attach <addon>` |
| `save state` | socratic-tutor's save block **and** write it to the progress file (§6), commit + push |

### Progress display (owner decision 2026-12-28: always this layout)
Every progress display (`show progress`, level changes, session start, pause) is **one fenced code block** in this layout: all placed subskills, aligned columns, 10-block bars, notes in the right margin. Never a markdown table, never numbers only.
```text
Topic: leaf-spine fabrics                      overall: ██████░░░░ 57%
---------------------------------------------------------------------
underlay   routed · ECMP             [████████░░]  4/5  * up from 3
overlay    EVPN RT3 (IMET)           [██████░░░░]  3/5  * theory cap
dci        BGW / Multi-Site          [████░░░░░░]  2/5  <- current focus
---------------------------------------------------------------------
* theory cap = 3/5 is the maximum without a lab check
```

## 5. Session end
Always before the session ends (pause, goodbye, context running out): if a lab is running ask whether to pause it (`lab-pause`); update the progress file; commit + push (`git pull --rebase` first; commit message `Fabric tutor progress: <domains touched>`; repo-local author; add your Co-Authored-By trailer).

## 6. Progress file — `notes/progress/fabric-tutor.md`
```markdown
---
summary: Fabric tutor saved state (skill map, misconceptions, labs)
last_session: <YYYY-MM-DD>
---
# Fabric tutor progress
## Skill map
| Domain | Subskill | Level 0-5 | Last checked | Evidence |
|---|---|---|---|---|
## Misconceptions to revisit
| Date | Subskill | Misconception | Status |
|---|---|---|---|
## Labs
| Lab | Saved work | Last task | Notes |
|---|---|---|---|
## Next session
- <where to pick up>
```
