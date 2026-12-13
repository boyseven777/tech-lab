---
summary: Fabric tutor saved state (skill map, misconceptions, labs)
last_session: 2026-12-14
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
| overlay | VXLAN basics · flood-and-learn | 2 | 2026-12-14 | after primer: unknown-unicast flood + data-plane learning (inner src MAC -> outer src IP) correct; derived HER unprompted (N-1 copies). 3/5 needs lab |
| overlay | EVPN ARP suppression | 0 (placed) | 2026-12-14 | diag Q2: don't know |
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
## Labs
| Lab | Saved work | Last task | Notes |
|---|---|---|---|
## Next session
- Domain order agreed: 1 overlay (VXLAN -> EVPN RT2/RT3 -> ARP suppression), 2 underlay eBGP ASN schemes, 3 dci.
- Resume at pending question (unanswered): with HER, where does leaf1's list of the 99 remote VTEPs come from in pure flood-and-learn, and what breaks operationally when leaf 101 is added? (Leads to EVPN RT3 / IMET.)
- Then: EVPN RT2 (MAC/IP), RT3, ARP suppression theory -> lab (ask vendor; ceos-clos3 / cvx / n9k all teach it).
- Mode: theory-then-lab loops; owner may drill theory remotely (H items capped at 3/5 without lab-check).
- Diagnostic unassessed: 3/5-stage, breakout, OOB, Dragonfly, OSPF/IS-IS, BFD, RFC 5549, PIC, DLB, EVPN RT1-5/IRB/anycast GW, OISM/PIM, ESI-LAG, DF, VRF-Lite, CoPP, MACsec, Inter-AS, ECN detail, Ansible/Batfish/ZTP.
