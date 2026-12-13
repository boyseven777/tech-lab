---
name: lab-pause
description: Pause the running Containerlab lab - save every device's running config to notes/progress/work/<lab>/, destroy the lab, stop the WSL keepalive, and commit + push the saved work. Use when the owner says pause / stop the lab / shut it down / take a break, types /lab-pause, or fabric-tutor needs to switch labs.
---

# lab-pause

| Step | Do |
|---|---|
| 1 | `network/bin/wlab status`. No lab running → say so and stop. Owner wants only a short break (and the lab is N9Kv-heavy) → offer `network/bin/wlab hold` instead: configs saved, lab frozen, back in seconds with `wlab unhold` (RAM stays in use; a held lab is still "running" for `lab up`). `wlab pause` on a held lab thaws it first. |
| 2 | `--discard` (or owner said "discard my changes") → confirm once, then `network/bin/wlab pause --discard`. Otherwise `network/bin/wlab pause` (saves configs first). |
| 3 | List what was saved: `git status --short notes/progress/work/`. Linux host changes are not saved (hosts are fixed infrastructure). |
| 4 | Commit + push: `git pull --rebase`, `git add notes/progress/`, message `Lab pause: <lab> work saved`, repo-local author, your Co-Authored-By trailer (AGENTS.md rules 6–7). |
| 5 | Tell the owner: resume any time with `/lab-up <lab>` or `/fabric-tutor` (saved work is restored automatically). |

If called from fabric-tutor, return to it so it can write the skill-map progress in the same commit.
