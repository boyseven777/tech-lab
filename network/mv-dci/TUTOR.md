---
summary: TUTOR-ONLY notes for mv-dci (task-to-check map, subskills, diagnostic questions, misconceptions, faults). Do not show to the learner.
---
# mv-dci: tutor notes (spoilers)

## Task → check → subskills
| Task | Check (`lab check …`) | Curriculum subskills |
|---|---|---|
| 1 | `01-site-fabrics` | underlay: eBGP vs OSPF + iBGP; overlay: RR vs eBGP EVPN, RT defaults per vendor |
| 2 | `02-dci-underlay` | dci: L3 WAN handoff, VTEP hiding in the underlay, DCI MTU |
| 3 | `03-gateway-peering` | dci: RFC 9014 domain gateway vs Multi-Site BGW, multi-vendor EVPN interop |
| 4 | `04-stretch-route` | dci: L2 stretch vs routed; overlay: symmetric IRB across vendors |
| 5 | `05-vtep-hiding` | dci: blast radius, state per site |

## Scaffolding (advanced lab)
Start configs pre-build both site fabrics and dci1. Both gateways start as site members only (`tools/gen.py` `bgw_a(full=False)`, `bgw_b(full=False)`). Check 01 passes at the start; 02–05 are the learner's. Open with task 1: let the learner compare the two pre-built sites before touching a gateway.

## Diagnostic questions (pick 3–5, easy to hard)
1. Site A runs eBGP EVPN through the spine, site B iBGP with a route reflector. Does the gateway care? Why not?
2. NX-OS auto RTs are ASN:VNI. What would the Cisco side import from the Arista side if you left them on auto?
3. What next hop does leafA1 see for hB1's MAC, and what does leafB1 see for hA1's MAC? Why are they different kinds of address (a VTEP vs a VIP)?
4. What does bgwA's `domain remote` actually change in how it handles a route from bgwB?
5. RFC 9014 is a standard and Cisco Multi-Site predates it. Which parts interoperate here and which would not (D-PATH, anycast BGWs on the Arista side)?

## Misconceptions to probe
| Misconception | Probe |
|---|---|
| "Different vendors can't share EVPN routes" | the EVPN NLRI is standard. What actually broke in your first attempt? |
| "Multi-Site and RFC 9014 are the same thing" | where does each re-originate routes and with which next hop? |
| "Auto route-targets are portable" | compare `show bgp evpn` RT on each side with auto vs explicit |
| "The DCI provider needs EVPN" | dci1 is plain IPv4 BGP |

## Teaching notes
- Arista: `show bgp evpn summary`, `show bgp evpn route-type mac-ip`, `show vxlan vtep`, `show vxlan address-table`.
- Cisco: `show nve peers`, `show nve interface nve1 detail`, `show bgp l2vpn evpn summary`, `show l2route evpn mac all`.
- dci1: `vtysh -c 'show ip route bgp'` shows exactly what crosses the DCI.
- Interop findings worth showing (LAB-QUIRKS A19): `show bgp l2vpn evpn 10.10.10.11` on bgwB shows the Arista D-PATH attribute (type 0x24) as "Unrecognized", and without a VLAN 10 SVI on bgwA its MAC-IP routes arrive L2-only (no RT 50001, no router MAC). Ask why hB2 → hA1 would then fail while hA1 ↔ hB1 still works.
- N9Kv needs 1–2 min after BGW changes (NVE hold timers, `delay-restore 30`). Give it time before calling a fault.

## Faults (`lab fault <id>`; random preferred)
| id | Symptom given | Root cause |
|---|---|---|
| `rt-auto-bgwB` | hA1 ↔ hB1 (stretched VLAN 10) broken; sessions up | bgwB VNI 10010 back on auto RTs (65021:10010) |
| `domain-remote-bgwA` | gateway session up, nothing crosses | bgwA lost `neighbor EVPN-REMOTE domain remote` |
| `leak-bgwA` | provider table holds site-A leaf VTEPs | bgwA's outbound route-map to dci1 removed |
| `mtu-dci` | large transfers between sites stall | dci1 eth2 (to bgwB) MTU 1500 |
