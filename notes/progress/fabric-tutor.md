---
summary: Fabric tutor saved state (skill map, misconceptions, labs)
last_session: 2026-12-19
---
# Fabric tutor progress
## Skill map
| Domain | Subskill | Level 0-5 | Last checked | Evidence |
|---|---|---|---|---|
| topology | 2-tier Clos · E-W · roles | 3 (placed) | 2026-12-14 | diag Q1: uniform latency right; leaf-leaf reason muddled |
| topology | oversubscription | 3 (placed) | 2026-12-14 | diag Q7: 1200:600 = 2:1 correct |
| topology | rail-optimized · non-blocking | 2 (placed) | 2026-12-14 | diag Q7: conflated the two |
| underlay | routed / no-STP · ECMP | 3 (placed) | 2026-12-14 | diag Q1 |
| underlay | eBGP ASN schemes | 3 | 2026-12-17 | unprompted x2: shared spine ASN -> spine drops leaf-transit path (good, no valley); shared leaf ASN -> leaf drops, fix allowas-in. Missed as-override + 4-byte private ASNs (taught). Theory cap 3/5 |
| overlay | VXLAN basics · flood-and-learn | 3 | 2026-12-17 | unprompted x2: silent host -> unknown-unicast flood to VNI flood list; receive-only collector -> persistent flood. Regression: forgot MAC learning uses src MAC (knew it 12-14). Theory cap 3/5 until lab-check |
| overlay | EVPN RT3 (IMET) | 3 | 2026-12-15 | didn't know static flood list origin (taught); then correct: per-VNI flood list excludes leaf w/o VNI; unprompted: RT3 triggered by VLAN<>VNI config, not host presence. 4/5 needs lab-check |
| overlay | EVPN RT2 (MAC/IP) | 3 | 2026-12-18 | cold recall: trigger (GARP -> RT2) + ARP suppression flow right; missed VNI in RT2, said RT2 rides flood list and unicast outer IP/VNI come from RT3 (corrected); re-test RT2 vs RT3 per frame type correct. Theory cap 3/5 |
| overlay | EVPN ARP suppression | 3 | 2026-12-17 | derived local proxy reply from RT2 MAC+IP (1 scaffold Q); unprompted no-RT2 fallback (flood -> reply -> RT2 -> suppress). Mixed RT2 BGP update with flood list once. Theory cap 3/5 |
| redundancy | MLAG/vPC + LACP | 3 (placed) | 2026-12-14 | diag Q3: correct, no ESI-LAG mention |
| security | RT/RD · route leaking | 3 (placed) | 2026-12-14 | diag Q4: import/export leaking correct |
| dci | L2-stretch risks | 2 | 2026-12-19 | L3-only DCI: storm stays in DC1 + trade-off (vMotion, new IP, DNS/MTTR) right unprompted; missed L2-adjacent clusters / shared VIP. Stretched-VLAN controls unknown -> taught (BPDU guard, selective VNIs, BUM rate-limit, ARP/UU suppression, dup-MAC detection, BGW) |
| dci | BGW / Multi-Site | 0 | 2026-12-19 | intro taught 12-19 (separate fabrics, leaves see only local BGW, BGW = choke point); not yet assessed |
| qos | lossless RoCEv2 PFC+ECN | 3 (placed) | 2026-12-14 | diag Q6: strong; ECN<PFC threshold, HOL |
| automation | gNMI streaming | 2 (placed) | 2026-12-14 | diag Q9: frequency only, no push/on-change |
## Misconceptions to revisit
| Date | Subskill | Misconception | Status |
|---|---|---|---|
| 2026-12-14 | topology | Leaf-leaf link is bad because of loops/STP (in a routed fabric the real issue is something else) | open |
| 2026-12-14 | topology | Rail-optimized = non-blocking | open |
| 2026-12-14 | underlay | Unique spine ASNs preferred; self-contradicting on what spine2 does with leaf1->spine1->leaf2 path | corrected 12-17 (own-ASN drop = good), re-test |
| 2026-12-14 | qos | PFC described as "fabric-wide" (precision: hop-by-hop per priority) | open |
| 2026-12-14 | automation | gNMI gives microsecond samples / detects microbursts | open |
| 2026-12-16 | overlay | RT2 "pre-announces" hosts (it's advertised only after local data-plane learning; silent hosts get no RT2) | corrected, re-test |
| 2026-12-16 | overlay | Didn't infer EVPN/RT3+HER from "RT2 withdrawn"; said "host B replies the ARP" for a unicast data frame | improved 12-17 (flood to VNI list unprompted), re-test |
| 2026-12-17 | overlay | Same-leaf senders to an unknown MAC stay local (leaf floods locally AND to all VTEPs) | self-corrected after narrow Q, re-test |
| 2026-12-17 | overlay | Proposed ARP timeout 20 min vs MAC aging 5 min (gap stays open) | taught ARP < MAC aging, re-test |

| 2026-12-17 | overlay | Said RT2 is advertised to the VNI flood list (control vs data plane mix) | repeated in 12-18 cold check, then stated correctly (BGP via spines); re-test |
| 2026-12-17 | underlay | Offered BGP confederation as an ASN-saving fix for shared leaf ASN | taught, re-test |

| 2026-12-18 | overlay | Unicast VXLAN outer dst IP + VNI come from RT3 | corrected same session (RT2 = known unicast, RT3 = BUM), re-test |
| 2026-12-18 | overlay | Flood list only used when RT2/ARP suppression are off | corrected (all BUM uses it), re-test |
| 2026-12-18 | dci | Broadcast storm in a stretched VLAN shows up as an RT2 surge (different RTs) | corrected 12-19 (L3 DCI answer), re-test |

## Labs
| Lab | Saved work | Last task | Notes |
|---|---|---|---|
## Next session
- Next session host: **win11-workstation** (lab mode). Paused on macbook-pro 2026-12-19.
- Overlay (VXLAN, RT2, RT3, ARP suppression) and underlay eBGP ASN schemes are at the 3/5 theory cap: lab-check on win11 to go higher (ask vendor each time).
- Covered 2026-12-19: L3-only DCI contains a storm, costs vMotion / IP-keeping failover / L2 clusters; stretched-VLAN controls (BPDU guard + storm control at access, selective VNI stretch, DCI BUM rate-limit, ARP + unknown-unicast suppression, dup-MAC detection, Multi-Site BGW); BGW intro.
- Resume at pending question (unanswered): DC1 leaves 1-20 + BGW-1a/1b (one anycast VTEP IP), DC2 leaves 21-40 + BGW-2a/2b, VNI 10100 on every leaf, ingress replication. Leaf 3 flood-list entries without BGW vs with BGW, and how the difference contains a DC1 storm.
- Then: more BGW / Multi-Site (DF election between BGWs, re-origination, RFC 9014), then the unassessed-diagnostic list.
- Teaching style: direct feedback (quote the wrong phrase, give the correct fact, no riddles, define every term in a question). Every scenario: table of host -> leaf, VLAN/VNI/subnet, ASNs, routes held, every assumption. Rendered diagrams (show_widget SVG) when they help, never ASCII. Keep expected answers out of anything visible. Offer a pause after ~1 h of dense Q&A.
- Mode: theory-then-lab loops; H items capped at 3/5 without lab-check.
- Diagnostic unassessed: 3/5-stage, breakout, OOB, Dragonfly, OSPF/IS-IS, BFD, RFC 5549, PIC, DLB, EVPN RT1/RT5/IRB/anycast GW, OISM/PIM, ESI-LAG, DF, VRF-Lite, CoPP, MACsec, Inter-AS, ECN detail, Ansible/Batfish/ZTP.
