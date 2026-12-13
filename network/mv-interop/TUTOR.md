---
summary: TUTOR-ONLY notes for mv-interop (task-to-check map, subskills, diagnostic questions, misconceptions, faults). Do not show to the learner.
---
# mv-interop: tutor notes (spoilers)

## Task → check → subskills
| Task | Check (`lab check …`) | Curriculum subskills |
|---|---|---|
| 1 | `01-underlay-pairs` | redundancy: MLAG vs vPC vs ESI-LAG; underlay: eBGP ASN schemes |
| 2 | `02-evpn-sessions` | overlay: EVPN across vendors, multihop sessions, transit spines |
| 3 | `03-l2-interop` | overlay: type-2/3 interop, ingress replication, RT consistency |
| 4 | `04-l3-interop` | overlay: symmetric IRB, L3VNI RT, router-MAC community |
| 5 | `05-gateway` | overlay: distributed anycast gateway across vendors |

## Scaffolding (advanced lab)
Start configs pre-build the spines, every leaf's underlay and Loopback0, and each pair's redundancy (MLAG, vPC, ES), plus host ports and VLANs. Check 01 passes at the start; 02–05 are the learner's. Make the learner set explicit RTs on one vendor first and watch the others not import, before fixing the rest.

## Diagnostic questions (pick 3–5, easy to hard)
1. Each vendor derives auto-RTs as `<ASN>:<VNI>`. With unique leaf ASNs, what does that do to cross-vendor import?
2. The Arista and NX-OS pairs each use one shared VTEP, the Cumulus pair doesn't. How do remote VTEPs load-balance to hcv anyway?
3. Which EVPN route type tells nx1 the gateway MAC behind cv1, and why must all vendors use the same virtual MAC?
4. ARP from hnx for hcv: which VTEPs receive it, and what does each vendor need configured to send and accept it?
5. If NX-OS didn't understand ES routes (type-1/4), what would still work and what would break?

## Misconceptions to probe
| Misconception | Probe |
|---|---|
| "EVPN is a standard, so it just interoperates" | which knobs differ by default: RTs, RDs, router-MAC, ARP suppression, IR? |
| "Auto-RT works everywhere" | only within one ASN, and only if every vendor derives it the same way |
| "Gateway MAC is a local detail" | host mobility between pairs and ARP caches. What happens if one pair differs? |
| "Spines must understand every VNI" | they're transit. What do they do with RTs they don't import? |

## Teaching notes
- Per-vendor views: cEOS `show bgp evpn route-type mac-ip`, NX-OS `show bgp l2vpn evpn`, Cumulus `sudo vtysh -c 'show bgp l2vpn evpn route'`.
- The N9Kv pair boots slowest (about 8–10 min). The lab is usable for cEOS/Cumulus work before it.
- Checks flush host ARP caches first, so BUM must work. Point that out when ingress replication is the issue.

## Faults (`lab fault <id>`; random preferred)
| id | Symptom given | Root cause |
|---|---|---|
| `rt-auto-nx` | hnx can't reach other vendors in VLAN 10; routing fine | nx1/nx2 VNI 10010 back to auto RTs (65103:10010) |
| `gwmac-cv` | Cumulus hosts see a different gateway MAC | cv1/cv2 VRR MAC 00:1c:73:00:00:98 |
| `l3rt-ce` | nothing routes to/from the Arista pair | ce1/ce2 VRF RED RT 50001:50002 |
| `ir-off-nx` | hnx can't resolve ARP across vendors | nx1/nx2 VNI 10010 lost ingress replication |
