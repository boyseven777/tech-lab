---
summary: Fabric tutor saved state (skill map, misconceptions, labs)
last_session: 2026-12-29
---
# Fabric tutor progress
## Skill map
| Domain | Subskill | Level 0-5 | Last checked | Evidence |
|---|---|---|---|---|
| topology | 2-tier Clos · E-W · roles | 3 (placed) | 2026-12-14 | diag Q1: uniform latency right; leaf-leaf reason muddled |
| topology | oversubscription | 3 (placed) | 2026-12-14 | diag Q7: 1200:600 = 2:1 correct |
| topology | rail-optimized · non-blocking | 2 (placed) | 2026-12-14 | diag Q7: conflated the two |
| underlay | routed / no-STP · ECMP | 4 | 2026-12-28 | ceos-clos3 Task 1a (spine1/2, leaf1, leaf3) built from scratch, verified live: BGP+BFD up, 2-way ECMP, 9000 B DF ping. Predicted leaf1 Et1 failure right for all 3 routes before testing; live state matched |
| underlay | eBGP ASN schemes | 4 | 2026-12-28 | unprompted x2: shared spine ASN -> spine drops leaf-transit path (good, no valley); shared leaf ASN -> leaf drops, fix allowas-in. Missed as-override + 4-byte private ASNs (taught). 12-28 lab: said spine2 drops leaf3's 10.255.0.1 (own ASN in path); confirmed live |
| overlay | VXLAN basics · flood-and-learn | 3 | 2026-12-17 | unprompted x2: silent host -> unknown-unicast flood to VNI flood list; receive-only collector -> persistent flood. Regression: forgot MAC learning uses src MAC (knew it 12-14). Theory cap 3/5 until lab-check |
| overlay | EVPN RT3 (IMET) | 3 | 2026-12-15 | didn't know static flood list origin (taught); then correct: per-VNI flood list excludes leaf w/o VNI; unprompted: RT3 triggered by VLAN<>VNI config, not host presence. 4/5 needs lab-check |
| overlay | EVPN RT2 (MAC/IP) | 3 | 2026-12-18 | cold recall: trigger (GARP -> RT2) + ARP suppression flow right; missed VNI in RT2, said RT2 rides flood list and unicast outer IP/VNI come from RT3 (corrected); re-test RT2 vs RT3 per frame type correct. Theory cap 3/5 |
| overlay | EVPN ARP suppression | 3 | 2026-12-17 | derived local proxy reply from RT2 MAC+IP (1 scaffold Q); unprompted no-RT2 fallback (flood -> reply -> RT2 -> suppress). Mixed RT2 BGP update with flood list once. Theory cap 3/5 |
| redundancy | MLAG/vPC + LACP | 3 (placed) | 2026-12-14 | diag Q3: correct, no ESI-LAG mention |
| security | RT/RD · route leaking | 3 (placed) | 2026-12-14 | diag Q4: import/export leaking correct |
| dci | L2-stretch risks | 2 | 2026-12-19 | L3-only DCI: storm stays in DC1 + trade-off (vMotion, new IP, DNS/MTTR) right unprompted; missed L2-adjacent clusters / shared VIP. Stretched-VLAN controls unknown -> taught (BPDU guard, selective VNIs, BUM rate-limit, ARP/UU suppression, dup-MAC detection, BGW) |
| dci | BGW / Multi-Site | 2 | 2026-12-19 | flood-list counts right unprompted (39 vs 20); containment via BGW choke point/rate-limit missed. Taught 12-19: BGW functions, NX-OS VIP/PIP, placement, DF, sizing, RT4 discovery. DCI-fail Q (BUM-only as asked): DF move right ("inform 1b" imprecise: it withdraws RT4). Fabric-fail Q: black hole for BUM+unicast right; mechanism = withdraw re-originated EVPN routes, missed VIP/PIP withdrawal from DCI underlay + DF -> 1a. One more clean check -> 3 |
| qos | lossless RoCEv2 PFC+ECN | 3 (placed) | 2026-12-14 | diag Q6: strong; ECN<PFC threshold, HOL |
| automation | gNMI streaming | 2 (placed) | 2026-12-14 | diag Q9: frequency only, no push/on-change |
## Misconceptions to revisit
| Date | Subskill | Misconception | Status |
|---|---|---|---|
| 2026-12-14 | topology | Leaf-leaf link is bad because of loops/STP (in a routed fabric the real issue is something else) | open |
| 2026-12-14 | topology | Rail-optimized = non-blocking | open |
| 2026-12-14 | underlay | Unique spine ASNs preferred; self-contradicting on what spine2 does with leaf1->spine1->leaf2 path | closed 12-28 (spine2 drops the leaf-transit path, applied to a live failure; unique-ASN preference not re-asked) |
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
| 2026-12-19 | dci | "BGW represents DC2 as one entity" = storm containment (real reason: single choke point for BUM rate-limit / selective VNIs) | taught, re-test |
| 2026-12-19 | dci | Isolated BGW only withdraws EVPN routes (key step: withdraw VIP/PIP from DCI underlay, else ECMP to the VIP still lands on it) | taught, re-test |

## Labs
| Lab | Saved work | Last task | Notes |
|---|---|---|---|
| `ceos-clos3` | yes (12-29) | Task 2a: Step A done, Step B in progress | Only spine1, spine2, leaf1, leaf3 are in use; leaf2, leaf4, border1/2 still blank. Step A (EVPN sessions, verified live 12-29): 2 established per spine, next-hop-unchanged on spines (also on leaves, harmless). The packaged checks need all 8 switches, so grade slices with `wlab exec` |
## Next session
- **Resume here (12-29):** `/lab-up ceos-clos3` (resume), then finish **Task 2a Step B** (stretch VLAN 10 leaf1 <-> leaf3). Task values: Et5 in an LACP port-channel, access VLAN 10; VXLAN source Loopback1; VLAN 10 = VNI 10010; RD `<Lo0>:10010`; RT `10010:10010` both ways; advertise learned MACs. Saved state: leaf1 has VLAN 10 on Et5 + Vxlan1 with the VNI mapping; leaf3 has VLAN 10 on Et5 only. Left: LACP on both, Vxlan1 on leaf3, the EVPN VLAN 10 instance on both. Done when: other VTEP in each flood list, h1 pings h3, h3 MAC behind `10.255.2.3` on leaf1.
- **Pending overlay question (not answered):** if the spines rewrote the next hop, h3's RT2 would reach leaf1 with next hop `10.255.0.1` (spine1 Lo0); what does leaf1 do with an h1 -> h3 frame, and what happens to it? No level changes for the overlay until Step B passes and this is answered.
- **Pending BGW question (not answered):** Arista model, one gateway per site; leaf 3 `10.1.0.3`, GW1 `10.1.0.100`, GW2 `10.2.0.100`, leaf 25 `10.2.0.25`; known unicast Host A -> Host B in VNI 10010: give outer source/destination IP for each VXLAN tunnel.
- Next session host: **win11-workstation** (lab mode). State saved there 2026-12-29.
- Overlay (VXLAN, RT2, RT3, ARP suppression) is at the 3/5 theory cap: lab evidence on win11 to go higher (ask vendor each time).
- Covered 2026-12-19: L3-only DCI contains a storm, costs vMotion / IP-keeping failover / L2 clusters; stretched-VLAN controls (BPDU guard + storm control at access, selective VNI stretch, DCI BUM rate-limit, ARP + unknown-unicast suppression, dup-MAC detection, Multi-Site BGW); BGW intro.
- 2026-12-20: vendor policy in curriculum.md "Vendor policy": goals = IMC onboarding + NCP-AIN; Arista primary, Cumulus second; mandatory Arista+Cumulus pairs = MLAG, telemetry; **Cisco optional only** (theory comparisons, n9k labs only on request); Junos dropped entirely. SONiC assessed (worth adding: IMC HPC role names Arista EOS + SONiC; community `sonic-vm` preferred) — **probe deferred by owner ("not yet")**; don't download or build until asked.
- Owner decision 2026-12-19 was all theory first, labs afterwards; owner started a lab on 2026-12-27, so follow their lead on the mix.
- Covered later 12-19 (win11): BGW functions, NX-OS VIP vs PIP, placement (border leaf / border spine, anycast vs vPC BGW), DF per VNI, sizing (ASIC VXLAN-to-VXLAN, table scale, buffers, optics), RT4 discovery via spine RR, Cisco Multi-Site vs Arista RFC 9014 gateway kept distinct (owner flagged earlier mixing).
- Theory next: the pending BGW question above, then Arista RFC 9014 gateway specifics (domains, per-domain RD/RT, re-origination, D-PATH, I-ES redundancy), Inter-AS A/B/C, then the unassessed-diagnostic list.
- Teaching style: direct feedback (quote the wrong phrase, give the correct fact, no riddles, define every term in a question). Every scenario: table of host -> leaf, VLAN/VNI/subnet, ASNs, routes held, every assumption. Rendered diagrams (show_widget SVG) when they help, never ASCII. Keep expected answers out of anything visible. Offer a pause after ~1 h of dense Q&A. **Grade only what the question asked** (12-19: owner objected to being marked down for unicast on a BUM-scoped question); if a broader answer is wanted, ask for it explicitly. **Keep vendor implementations separate** (Cisco Multi-Site vs Arista RFC 9014 etc.): never merge them into one generic table.
- Mode: theory-then-lab loops; H items capped at 3/5 without lab-check.
- Diagnostic unassessed: 3/5-stage, breakout, OOB, Dragonfly, OSPF/IS-IS, BFD, RFC 5549, PIC, DLB, EVPN RT1/RT5/IRB/anycast GW, OISM/PIM, ESI-LAG, DF, VRF-Lite, CoPP, MACsec, Inter-AS, ECN detail, Ansible/Batfish/ZTP.
