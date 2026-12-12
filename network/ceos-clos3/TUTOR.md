---
summary: TUTOR-ONLY notes for ceos-clos3 — task→check map, subskills, diagnostic questions, misconceptions, faults. Do not show to the learner.
---
# ceos-clos3 — tutor notes (spoilers)

## Task → check → subskills
| Task | Check (`lab check …`) | Curriculum subskills |
|---|---|---|
| 1 | `01-underlay` | underlay: routed/no-STP, ECMP, /31, /32, MTU, eBGP ASN schemes, BFD |
| 2 | `02-evpn-overlay` | overlay: EVPN RT3; underlay vs overlay sessions |
| 3 | `03-l2vni` | overlay: VXLAN basics, EVPN RT2, VNI mapping |
| 4 | `04-l3vni-irb` | overlay: symmetric IRB, anycast GW, RT5; security: VRF-Lite, L3VNI mapping, RT/RD |
| 5 | `05-mlag` | redundancy: LACP, MLAG + VXLAN (anycast VTEP) |
| 6 | `06-esi` | redundancy: ESI-LAG, RT1/RT4, DF election |
| 7 | `07-north-south` | topology: N-S, border role; dci: L3 WAN handoff |
| 8 | `08-fw-insertion` | security: stateful FW insertion, route leaking (via FW vs via RT import) |

## Diagnostic questions (pick 3–5, easy → hard)
1. Why /31s on fabric links, and what breaks if one side uses /30 and the other /31?
2. leaf1 and leaf2 share AS 65101. What does that do to routes the spine reflects between them, and how does the pair still reach each other's loopbacks?
3. With symmetric IRB, which VNI does a packet h1 → h5 carry on the wire, and what MAC is the inner destination?
4. ESI all-active: h3 sends BUM traffic. Which leaf forwards BUM *towards* h3 from the fabric, and what decides that?
5. Why does the border need per-tenant sub-interfaces to the WAN instead of one routed link?

## Misconceptions to probe
| Misconception | Probe |
|---|---|
| "MTU 9214 on the fabric means hosts can send 9214" | VXLAN adds 50 bytes; what's the max host MTU? |
| "Pinging the VTEP address proves the underlay" | leaf1 → 10.255.2.3 sourced from anycast 10.255.2.12 fails at *all* sizes — why? (reply may hash to leaf2) |
| "EVPN type-5 replaces type-2" | when does leaf1 install a /32 host route vs a /24 prefix? |
| "ESI = MLAG without a peer-link, same behaviour" | split-horizon / DF, no peer-link MAC sync, RT-1 mass withdrawal |
| "VRFs can't talk without route leaking" | here they talk through fw1 with plain static routes — what's the difference from RT-import leaking? |
| "eBGP needs `ebgp-multihop` for the underlay too" | which sessions are multihop and why? |

## Teaching notes
- `show bgp evpn route-type …`, `show vxlan address-table`, `show mlag`, `show bgp evpn instance` (DF), `show ip route vrf RED`.
- Mass withdrawal demo: shut `leaf3 Et5` → watch leaf1 `show bgp evpn route-type auto-discovery` lose the per-ES route before the MACs age.
- DF preference demo: `designated-forwarder election algorithm preference 200` on leaf4's ES (modulo is the default; HRW also accepted on cEOS).
- Flood-and-learn variant: remove EVPN for VLAN 10 and use `vxlan vlan 10 flood vtep …` — compare MAC learning in `show vxlan address-table`.
- North-south: wan1 is FRR with VRFs RED/BLUE; `docker exec clab-ceos-clos3-wan1 vtysh -c "show bgp vrf all summary"`.
- fw1 counters: `lab exec fw1 "nft list ruleset"`; drops are logged with prefix `fw1-drop`.

## Faults (`lab fault <id>`; random preferred)
| id | Symptom given | Root cause |
|---|---|---|
| `mtu-leaf3` | big transfers stall, small pings fine | leaf3 Et1-2 MTU 1500 |
| `rt-mismatch-leaf4` | h4 ↔ h6 fail, sessions up | leaf4 VLAN 30 RT 10030:10031 |
| `vni-mismatch-leaf3` | h2 ↔ h5 (same subnet) fail, routing fine | leaf3 VLAN 20 → VNI 10021 |
| `asn-typo-spine1` | leaf4 down to one path | spine1 remote-as for leaf4 wrong |
| `peerlink-down-leaf2` | h1 loss, MLAG disagree | MLAG peer-link shut (split-brain drill) |
| `fw-route-border1` | RED → BLUE broken, WAN fine | static route into fw1 removed |
| `access-vlan-leaf4` | h4 isolated, uplinks healthy | leaf4 Et6 in VLAN 31 |
