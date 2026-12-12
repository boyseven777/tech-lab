---
name: lab-check
description: Grade the owner's work on the running Containerlab lab by running that lab's check scripts against live device state and reporting pass/fail with evidence. Use when the owner says "check my work", types /lab-check <task>, or fabric-tutor needs evidence before raising a skill level.
---

# lab-check

| Step | Do |
|---|---|
| 1 | Task id: given, or the current task from fabric-tutor (map via the lab's `TUTOR.md` task→check table). Unknown → `ls network/<lab>/checks/` and ask. |
| 2 | Run `network/bin/wlab check <task-id>` (or `all`). |
| 3 | Report a table: check · PASS/FAIL. For FAILs show **only the symptom-level evidence** (e.g. "spine1 sees 4/6 sessions Established") — not the fix, and not the check script itself. |
| 4 | In a tutoring session, hand FAILs back as Socratic questions ("spine1 shows leaf4 Idle — what would you look at first?"), never the answer. |
| 5 | A pass is evidence for socratic-tutor's level rules only when the owner did the work themselves (not after `load the solution`). |
