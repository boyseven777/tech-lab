---
summary: Fabric tutor saved state (skill map, misconceptions, labs)
last_session: 2026-12-17
---
# Fabric tutor progress
## Skill map
| Domain | Subskill | Level 0-5 | Last checked | Evidence |
|---|---|---|---|---|
| topology | 2-tier Clos · E-W · roles | 3 (placed) | 2026-12-14 | diag Q1: uniform latency right; leaf-leaf reason muddled |
| topology | oversubscription | 3 (placed) | 2026-12-14 | diag Q7: 1200:600 = 2:1 correct |
| topology | rail-optimized · non-blocking | 2 (placed) | 2026-12-14 | diag Q7: conflated the two |
| underlay | routed / no-STP · ECMP | 3 (placed) | 2026-12-14 | diag Q1 |
| underlay | eBGP ASN schemes | 1 (placed) | 2026-12-14 | diag Q8: chose unique spine ASNs, described shared-ASN drop |
| overlay | VXLAN basics · flood-and-learn | 3 | 2026-12-17 | unprompted x2: silent host -> unknown-unicast flood to VNI flood list; receive-only collector -> persistent flood. Regression: forgot MAC learning uses src MAC (knew it 12-14). Theory cap 3/5 until lab-check |
| overlay | EVPN RT3 (IMET) | 3 | 2026-12-15 | didn't know static flood list origin (taught); then correct: per-VNI flood list excludes leaf w/o VNI; unprompted: RT3 triggered by VLAN<>VNI config, not host presence. 4/5 needs lab-check |
| overlay | EVPN RT2 (MAC/IP) | 2 | 2026-12-17 | src-MAC learning trigger re-taught 12-17; same-leaf sender floods fabric-wide only after narrow Q; TCP keeps MAC fresh (right) but mechanism not stated; ARP<MAC-aging rule taught, not yet recalled |
| overlay | EVPN ARP suppression | 0 (placed) | 2026-12-14 | diag Q2: don't know (owner already linked RT2 MAC+IP -> ARP suppression unprompted 2026-12-16) |
| redundancy | MLAG/vPC + LACP | 3 (placed) | 2026-12-14 | diag Q3: correct, no ESI-LAG mention |
| security | RT/RD · route leaking | 3 (placed) | 2026-12-14 | diag Q4: import/export leaking correct |
| dci | L2-stretch risks | 1 (placed) | 2026-12-14 | diag Q5: answered bandwidth only |
| dci | BGW / Multi-Site | 0 (placed) | 2026-12-14 | diag Q5: don't know |
| qos | lossless RoCEv2 PFC+ECN | 3 (placed) | 2026-12-14 | diag Q6: strong; ECN<PFC threshold, HOL |
| automation | gNMI streaming | 2 (placed) | 2026-12-14 | diag Q9: frequency only, no push/on-change |
## Misconceptions to revisit
| Date | Subskill | Misconception | Status |
|---|---|---|---|
| 2026-12-14 | topology | Leaf-leaf link is bad because of loops/STP (in a routed fabric the real issue is something else) | open |
| 2026-12-14 | topology | Rail-optimized = non-blocking | open |
| 2026-12-14 | underlay | Unique spine ASNs preferred; self-contradicting on what spine2 does with leaf1->spine1->leaf2 path | open |
| 2026-12-14 | qos | PFC described as "fabric-wide" (precision: hop-by-hop per priority) | open |
| 2026-12-14 | automation | gNMI gives microsecond samples / detects microbursts | open |
| 2026-12-16 | overlay | RT2 "pre-announces" hosts (it's advertised only after local data-plane learning; silent hosts get no RT2) | corrected, re-test |
| 2026-12-16 | overlay | Didn't infer EVPN/RT3+HER from "RT2 withdrawn"; said "host B replies the ARP" for a unicast data frame | improved 12-17 (flood to VNI list unprompted), re-test |
| 2026-12-17 | overlay | Same-leaf senders to an unknown MAC stay local (leaf floods locally AND to all VTEPs) | self-corrected after narrow Q, re-test |
| 2026-12-17 | overlay | Proposed ARP timeout 20 min vs MAC aging 5 min (gap stays open) | taught ARP < MAC aging, re-test |

## Labs
| Lab | Saved work | Last task | Notes |
|---|---|---|---|
## Next session
- Next session host: **win11-workstation** (lab mode). Paused on macbook-pro 2026-12-17.
- Domain order agreed: 1 overlay (VXLAN -> EVPN RT2/RT3 -> ARP suppression), 2 underlay eBGP ASN schemes, 3 dci.
- Covered 2026-12-15: static HER flood list -> EVPN RT3 auto-builds per-VNI flood list.
- Covered 2026-12-16: RT2 anatomy, RT2 -> VXLAN packet fields, aging (RT2 tied to originating leaf's MAC timer, RT3 never ages).
- Covered 2026-12-17: learning only from src MAC (dst = lookup); silent / receive-only hosts -> persistent unknown-unicast flood (N-1 HER copies, incl. same-leaf senders); ARP vs MAC-aging timer mismatch is a classic L2 issue, EVPN makes it fabric-wide via RT2 withdraw; rule ARP timeout < MAC aging + trade-offs (more ARP floods vs bigger/staler MAC tables).
- Resume at pending question (unanswered): senders' ARP 4 h, leaf MAC aging raised to 5 h, collector sent one ARP reply at hour 0 then nothing. Walk hours 0-5: any flooding? What does the collector send, when?
- Then probe: in a continuous TCP session, which packet keeps the receiver's MAC fresh on its leaf?
- Then: ARP suppression theory (bridge: lower ARP timers = more ARP floods) -> lab on win11 (ask vendor; ceos-clos3 / cvx / n9k); lab-check to lift VXLAN + RT3 above 3.
- Teaching style: rendered diagrams (show_widget SVG), never ASCII, only when they help. Keep expected answers out of anything visible (no cat of this file, no hints in task list / next-step box, no "Expect:" lines here). Concede fair points plainly; don't nitpick wording the question didn't ask for.
- Mode: theory-then-lab loops; H items capped at 3/5 without lab-check.
- Diagnostic unassessed: 3/5-stage, breakout, OOB, Dragonfly, OSPF/IS-IS, BFD, RFC 5549, PIC, DLB, EVPN RT1-5/IRB/anycast GW, OISM/PIM, ESI-LAG, DF, VRF-Lite, CoPP, MACsec, Inter-AS, ECN detail, Ansible/Batfish/ZTP.
