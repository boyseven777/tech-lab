---
summary: TUTOR-ONLY notes for ceos-dragonfly. Do not show to the learner.
---
# ceos-dragonfly — tutor notes (spoilers)

| Task | Check | Subskills |
|---|---|---|
| 1 | `01-adjacency` | underlay: OSPF + p2p |
| 2 | `02-reachability` | — |
| 3 | `03-diameter` | topology: Dragonfly vs fat-tree (diameter) |
| 4 | `04-path-diversity` | topology: non-blocking engineering, path diversity |

## Diagnostic questions
1. Count the cables: dragonfly vs a 2-tier Clos connecting the same 9 routers' hosts. What does each buy?
2. Group 1 sends heavily to group 3. Which single link saturates first, and what would Valiant routing do about it?
3. Why do AI training fabrics prefer fat-tree / rail-optimized Clos over dragonfly despite the cost?

## Faults
| id | Symptom | Root cause |
|---|---|---|
| `global-g1g3-down` | g1 → g3 slower, detours via g2 | r13 Et3 shut (only g1-g3 global link) |
| `area-r22` | r22 loses a link's routing | Et1 in area 0.0.0.1 |
| `passive-global-r12` | g1 ↔ g2 detours via g3 | OSPF passive on the g1-g2 global link |
