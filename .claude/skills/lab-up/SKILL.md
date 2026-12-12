---
name: lab-up
description: Deploy one of this repo's Containerlab labs (ceos-*, cvx-*, n9k-*, mv-*) in the WSL Containerlab distro, resuming saved work, and print how to reach the nodes. Use when the owner types /lab-up <lab>, asks to start/spin up/bring up a lab, or when fabric-tutor needs a lab.
---

# lab-up

Runs `network/bin/wlab up …` (wrapper for `network/bin/lab` inside the `Containerlab` distro). Only on **win11-workstation**; elsewhere say labs need win11 and offer theory mode.

| Step | Do |
|---|---|
| 1 | No lab name, or `--list` → `network/bin/wlab list` and show it as a table; ask which (fabric-tutor already asked the vendor question). |
| 2 | `network/bin/wlab status`. If another lab is running, ask: "pause `<other>` (saves its configs) and start `<lab>`?" — on yes run the **lab-pause** skill first. |
| 3 | Mode: default lets the CLI choose (`--resume` when `notes/progress/work/<lab>/` exists, else `--start`). `--solution` only after the owner confirmed spoilers. Add `--with <addons>` if asked. |
| 4 | Run `network/bin/wlab up <lab> [mode] [--with …]` **in the background** (cEOS labs ~1–2 min; N9Kv/Cumulus labs 3–10 min). Wait for the completion notice; don't poll. |
| 5 | Exit 3 = another lab still running (step 2). Other failure → show the last lines it printed and `~/clab-runs/<lab>/deploy.log` tail; don't retry blindly. |
| 6 | On success, give the owner an access table (below) and the lab's `README.md` task list (never `TUTOR.md`). |

## Access table to show
| What | Command (in a Windows Terminal tab) |
|---|---|
| Shell in the lab host | `wsl -d Containerlab` |
| Device CLI | `lab console <node>` (cEOS `Cli`, NX-OS / Cumulus over SSH) |
| One-off show command | `lab exec <node> "show ip bgp summary"` |
| Lab state / RAM | `lab status` |

Credentials (lab-only): cEOS `admin`/`admin` · N9Kv `admin`/`admin` · Cumulus `cumulus`/`Clab123!`.
