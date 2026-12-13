---
summary: TUTOR-ONLY notes for n9k-multisite (task-to-check map, subskills, diagnostic questions, misconceptions, faults). Do not show to the learner.
---
# n9k-multisite: tutor notes (spoilers)

## Task → check → subskills
| Task | Check (`lab check …`) | Curriculum subskills |
|---|---|---|
| 1 | `01-site-fabric` | underlay: OSPF + iBGP; overlay: RR, ingress replication |
| 2 | `02-dci-underlay` | dci: L3 WAN handoff, VTEP hiding in the underlay, DCI MTU |
| 3 | `03-multisite` | dci: BGW, Multi-Site, anycast BGW, RT rewrite between ASNs |
| 4 | `04-stretch-route` | dci: L2 stretch vs routed; overlay: symmetric IRB across sites |
| 5 | `05-vtep-hiding` | dci: Multi-Site vs Multi-Pod, state and blast radius |

## Scaffolding (advanced lab)
Start configs pre-build both site fabrics and dci1. BGWs start as site members only (`tools/gen.py` `bgw(..., full=False)`). Check 01 passes at the start; 02–05 are the learner's. Ask first why VLAN 10 doesn't reach site B yet, although every EVPN session in each site is up.

## Diagnostic questions (pick 3–5, easy to hard)
1. Why do both BGWs of a site share one VIP, and what still uses their own VTEP (PIP) addresses?
2. Site A uses AS 65011 and site B 65021. With auto route-targets, why would nothing be imported across sites, and what does `rewrite-evpn-rt-asn` change?
3. What does leafA1 see as the next hop for hB1's MAC, and why is that the point of Multi-Site?
4. A BGW loses its DCI link but keeps its fabric link. What should it stop advertising, and which feature makes it do so?
5. How does a broadcast from hA1 reach hB1: which replication happens in site A, across the DCI and in site B?

## Misconceptions to probe
| Misconception | Probe |
|---|---|
| "Multi-Site = one big EVPN domain over a WAN" | count leafA1's NVE peers. Who does it know in site B? |
| "Anycast BGW = vPC for BGWs" | no peer-link, no MLAG state. What keeps the two BGWs consistent? |
| "The DCI core needs EVPN" | dci1 is plain IPv4 BGP. Which sessions carry EVPN across it? |
| "Route-targets are global" | auto RTs embed the ASN; across ASNs they differ |

## Teaching notes
- `show nve peers`, `show nve interface nve1 detail`, `show bgp l2vpn evpn summary`, `show l2route evpn mac all`, `show evpn multisite fabric-tracking`, `show evpn multisite dci-tracking`.
- dci1: `vtysh -c 'show ip route bgp'` shows exactly what crosses the DCI.
- N9Kv needs 1–2 min after BGW changes (NVE hold timers, `delay-restore 30`). Give it time before calling a fault.

## Faults (`lab fault <id>`; random preferred)
| id | Symptom given | Root cause |
|---|---|---|
| `rt-asn-siteB` | each site fine, nothing crosses; sessions up | site B BGWs lost `rewrite-evpn-rt-asn` |
| `leak-bgwA1` | provider complains about site-internal prefixes | bgwA1 redistributes all connected into the DCI |
| `vip-bgwB2` | site B BGWs disagree; some flows via bgwB2 fail | bgwB2 loopback100 = 10.254.20.101 |
| `mtu-dci-a1` | large transfers stall via bgwA1's DCI link | dci1 eth1 MTU 1500 |
