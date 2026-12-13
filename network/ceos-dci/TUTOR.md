---
summary: TUTOR-ONLY notes for ceos-dci — task→check map, diagnostic questions, misconceptions, faults. Do not show to the learner.
---
# ceos-dci — tutor notes (spoilers)

## Task → check → subskills
| Task | Check | Subskills |
|---|---|---|
| 1 | `01-underlay-wan`, `02-evpn-domains` | underlay/overlay per site |
| 2 | `01-underlay-wan` | dci: L3 WAN handoff; security: route filtering |
| 3 | `02-evpn-domains`, `03-stretch-route` | dci: BGW, Multi-Site / RFC 9014, Inter-AS option B |
| 4 | `04-vtep-hiding` | dci: Multi-Pod vs Multi-Site |
| 5 | `05-dci-mtu` | underlay: MTU across the DCI |
| 6–8 | (discussion) | dci: Multi-Pod, Inter-AS A/B/C, WAN BUM suppression; DCI encryption (MACsec on cEOS = config only; IPsec theory) |

## Key solution facts (Arista EVPN gateway)
- BGW: `address-family evpn` → `neighbor EVPN-REMOTE domain remote`, `domain identifier 65013:1` + `domain identifier 65023:2 remote`, `neighbor default next-hop-self received-evpn-routes route-type ip-prefix inter-domain`.
- Per MAC-VRF: `rd evpn domain remote …` and `route-target import export evpn domain remote …` — L2 routes are re-originated by the BGW (its RD, its VTEP) → VTEP hiding.
- VRF RED on the BGW needs **an L3 interface (Loopback100)**: an interface-less VRF stays inactive on EOS → no EVPN import → no type-5 re-origination (seen while building this lab).
- Underlay route-map `ONLY-OWN-LOOPBACKS` both towards the WAN and towards the spine: the WAN and the other site only ever see BGW loopbacks.

## Scaffolding (advanced lab)
Start configs pre-build both site fabrics and wan1; bgwA/bgwB start as site members only (`tools/gen.py` `bgw_start`). At the start only the site-session line of check 01 passes; the WAN lines of check 01 and checks 02-05 are the learner's work. Use task 1 as a read-and-explain warm-up. Don't let the learner re-type the site fabric.

## Diagnostic questions
1. What exactly does "VTEP hiding" buy you when site B has 200 leaves?
2. A host in site A ARPs for a host in site B on the stretched VLAN. Trace the frame: which VTEPs encapsulate/decapsulate it?
3. Why re-originate with next-hop-self at the BGW instead of keeping the original next hop (Multi-Pod)?
4. Option A vs B vs C: where does the per-VRF state live in each, and which scales worst?
5. The provider link is MTU 1500 but your fabric is 9214. What breaks, what doesn't, and how do you find it?

## Misconceptions
| Misconception | Probe |
|---|---|
| "Stretching L2 between DCs is free with EVPN" | BUM, failure domain, tromboning, split-brain of a stretched subnet |
| "Multi-Site = two fabrics, no shared state" | what *is* still shared (MACs of stretched VLANs, RT design) |
| "DCI encryption = MACsec everywhere" | MACsec is hop-by-hop; over a routed provider network you need IPsec or provider-side encryption |

## Faults
| id | Symptom | Root cause |
|---|---|---|
| `wan-mtu` | cross-site large transfers stall | wan1 Et2 MTU 1500 |
| `domain-remote-bgwB` | BGW session up, nothing crosses | `domain remote` removed on bgwB |
| `rt-remote-bgwA` | routing works, stretch broken | remote-domain RT for VLAN 10 changed |
| `leak-bgwA` | wan1 holds site-A leaf VTEPs | outbound route-maps removed (VTEP hiding broken) |
