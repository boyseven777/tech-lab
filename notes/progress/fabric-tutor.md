---
summary: Fabric tutor saved state (skill map, misconceptions, labs)
last_session: 2026-12-16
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
| overlay | EVPN RT3 (IMET) | 3 | 2026-12-15 | didn't know static flood list origin (taught); then correct: per-VNI flood list excludes leaf w/o VNI; unprompted: RT3 triggered by VLAN<>VNI config, not host presence. 4/5 needs lab-check |
| overlay | EVPN RT2 (MAC/IP) | 2 | 2026-12-16 | knew MAC only (fields taught); then correct: next hop->outer dst IP, L2 VNI->VXLAN VNI, MAC->inner dst MAC. Aging scenario: withdraw + unknown-unicast flood right, recovery (local relearn -> new RT2) missing |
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
| 2026-12-16 | overlay | Didn't infer EVPN/RT3+HER from "RT2 withdrawn"; said "host B replies the ARP" for a unicast data frame | open |
## Labs
| Lab | Saved work | Last task | Notes |
|---|---|---|---|
## Next session
- Next session host: **win11-workstation** (lab mode). Owner paused on macbook-pro 2026-12-16 (no Containerlab) and wants to continue topic + lab there.
- Domain order agreed: 1 overlay (VXLAN -> EVPN RT2/RT3 -> ARP suppression), 2 underlay eBGP ASN schemes, 3 dci.
- Covered 2026-12-15: static HER flood list (manual, N^2, silent miss on leaf add) -> EVPN RT3 auto-builds per-VNI flood list.
- Covered 2026-12-16: RT2 anatomy (NLRI vs attributes), RT2 -> VXLAN packet fields, aging (RT2 tied to originating leaf's MAC/ARP timers, remote leaves don't age, RT3 never ages).
- Resume at pending question (unanswered): Host B's MAC aged out on leaf 57, leaf 1 flooded A's unicast; B replies. Which device learns B's MAC first, from what, and what must happen before leaf 1 unicasts to B again? (Expect: leaf 57 learns on access port -> originates RT2 -> leaf 1 installs -> unicast.)
- Then: ARP suppression theory -> lab (ask vendor; ceos-clos3 / cvx / n9k all teach it); lab-check to lift VXLAN + RT3 above 3.
- Teaching style: owner wants rendered diagrams (show_widget SVG / mermaid), never ASCII, only when they help.
- Mode: theory-then-lab loops; owner may drill theory remotely (H items capped at 3/5 without lab-check).
- Diagnostic unassessed: 3/5-stage, breakout, OOB, Dragonfly, OSPF/IS-IS, BFD, RFC 5549, PIC, DLB, EVPN RT1-5/IRB/anycast GW, OISM/PIM, ESI-LAG, DF, VRF-Lite, CoPP, MACsec, Inter-AS, ECN detail, Ansible/Batfish/ZTP.
