---
name: lab-fault
description: Inject a hidden break-fix fault into the running Containerlab lab (random or named), tell the owner only the symptom, and later reveal + revert it. Use when the owner asks for a fault / troubleshooting drill / "break something", types /lab-fault, or says "reveal"; also used by fabric-tutor.
---

# lab-fault

| Owner says | Do |
|---|---|
| "give me a fault" / `/lab-fault` | `network/bin/wlab fault random` → relay **only** the `Symptom:` line. Do not read or show `network/<lab>/faults/*.sh`. |
| `/lab-fault <id>` | `network/bin/wlab fault <id>` (ids: `network/bin/wlab fault list`; picking by id spoils which fault it is, so prefer random for learners). |
| "reveal" / `/lab-fault --reveal` | `network/bin/wlab fault --reveal` → shows root cause and reverts it. Then ask the owner to explain why the symptom followed from that cause. |

Rules: one fault at a time (the CLI refuses a second). While a fault is active, `lab-check` failures are expected. Don't hint beyond Socratic questions until the owner asks to reveal or has named the root cause.
