---
summary: TUTOR-ONLY notes for cvx-clos3 — task→check map, diagnostic questions, misconceptions, faults. Do not show to the learner.
---
# cvx-clos3 — tutor notes (spoilers)

## Task → check → subskills
| Task | Check | Subskills |
|---|---|---|
| 1 | `01-underlay` | underlay: BGP unnumbered RFC 5549, BFD, ECMP, MTU |
| 2 | `02-evpn` | overlay: EVPN on underlay sessions vs separate overlay peering |
| 3 | `03-l2-l3` | overlay: L2VNI, symmetric IRB, anycast GW (VRR); security: VRF-Lite isolation |
| 4 | `04-mlag` | redundancy: MLAG + VXLAN, shared VTEP, **shared router MAC** |
| 5 | `05-evpn-mh` | redundancy: ESI-LAG, DF election (preference), RT-1/RT-4 |
| 6 | `06-north-south` | dci: L3 WAN handoff; topology: N-S |
| 7 | `07-roce-qos` | qos: lossless RoCEv2 profile (PFC + ECN), DSCP trust — mode C |

## Key solution facts
- Cumulus style: one unnumbered eBGP session per link carries IPv4 **and** L2VPN-EVPN; spines share AS 65199.
- MLAG + EVPN symmetric IRB needs `nv set system global anycast-mac …` on both members. Without it each member uses its own RMAC behind the shared VTEP and remote VTEPs learn only one → ~half the routed flows into the pair are dropped (seen while building this lab).
- EVPN-MH: `evpn multihoming enable on`, ES `local-id` + `mac-address` identical on both leaves, `evpn multihoming uplink on` on fabric ports; ES bonds stay protodown for `startup-delay` (lab 30 s).
- `nv set qos roce mode lossless` = PFC on switch-priority 3, ECN on TC 0,3 (min ~146 KB / max ~1.43 MB), trust pcp,dscp.

## Diagnostic questions
1. What does the BGP OPEN/UPDATE look like on an unnumbered link — which address is the next hop for 10.255.1.4/32?
2. Why can Cumulus run EVPN on the underlay sessions while the cEOS lab uses separate loopback sessions? Trade-offs?
3. Two MLAG members share one VTEP IP. What else must they share for routed traffic to work, and why?
4. In EVPN-MH, which leaf forwards BUM towards h2, and what changes if leaf3's DF preference drops below leaf4's?
5. PFC on priority 3 is "lossless". What does the switch need per port (headroom) and what does ECN add on top?

## Misconceptions
| Misconception | Probe |
|---|---|
| "Unnumbered means no next hop" | `show ip route 10.255.1.4` — what's the gateway? |
| "VRR = VRRP" | is there an election? who answers ARP for .1? |
| "PFC alone makes RoCE work at scale" | head-of-line blocking, PFC storms, why ECN/DCQCN is preferred |
| "EVPN-MH is just MLAG without a peer link" | split-horizon, DF, mass withdrawal, no peer-link MAC sync |

## Faults
| id | Symptom | Root cause |
|---|---|---|
| `rmac-leaf2` | ~half the routed flows from the MLAG pair die | leaf2 anycast-mac removed (RMAC mismatch behind the shared VTEP) |
| `ebgp-swp2-leaf3` | leaf3 down to one spine | BGP neighbor swp2 removed |
| `vni-leaf3` | h1 ↔ h2 bridged loss, routing fine | leaf3 VLAN 10 → VNI 10011 |
| `mtu-spine2` | large transfers stall via spine2 | spine2 MTU 1500 |
