---
summary: TUTOR-ONLY notes for ceos-clos5 — task→check map, diagnostic questions, misconceptions, faults. Do not show to the learner.
---
# ceos-clos5 — tutor notes (spoilers)

## Task → check → subskills
| Task | Check | Subskills |
|---|---|---|
| 1 | `01-underlay` | topology: 3 vs 5-stage; underlay: BGP unnumbered RFC 5549, ECMP, MTU |
| 2 | (discussion) | underlay: eBGP ASN schemes |
| 3 | `02-evpn-overlay` | overlay: EVPN across tiers, next-hop-unchanged, extended communities |
| 4 | `03-stretch-and-route` | overlay: L2VNI vs L3VNI, symmetric IRB |
| 5 | `04-rt-scope` | security: RT/RD; scale: RT scope |
| 6–7 | (discussion) | topology: oversubscription, breakout; underlay: BGP PIC |

## Key solution facts
- Unnumbered on EOS needs `ipv6 enable` on the link, `ip routing ipv6 interfaces`, **`ipv6 unicast-routing`** (peers are found from RAs), `neighbor interface EthernetN peer-group X remote-as N`, and `neighbor X next-hop address-family ipv6 originate` under `address-family ipv4`. `ipv6 nd ra interval 5` avoids a boot race where the first RA arrives before BGP is ready (peer never created until the next RA).
- Spines in a pod share an ASN: routes from p1s1 reflected by ss1 back into pod 1 via p1s2 are dropped (AS loop) — that's the point: no valley paths.
- EVPN: `next-hop-unchanged` at both spine tiers is the portable, vendor-neutral config (FRR/NX-OS rewrite the next hop on eBGP without it). cEOS keeps the EVPN next hop on eBGP even without it, so on this lab removing it changes nothing: a good "why is this line here?" question. Extended communities (RTs) must be sent at every tier.

## Scaffolding (intermediate lab)
Start configs pre-build pods 1–2 and the super-spines' side towards them (`tools/gen.py` `BUILT = (1, 2)`). Pod 3 starts management-only. Checks that only touch pods 1–2 pass from the start; everything involving pod 3 is the learner's work. Make the learner explain pod 1's config (ASN sharing, unnumbered sessions, next-hop-unchanged) before typing pod 3. Pod 3 is pattern replication with understanding, not copy-paste: ask "why this ASN?" for each pod-3 device.

## Diagnostic questions
1. Count the paths from p1l1 to p3l4's VTEP. Where does ECMP fan out and where does it collapse?
2. What does RFC 5549 change in the BGP UPDATE, and what does the data plane do with an IPv6 next hop for an IPv4 prefix?
3. Why share the ASN across the two spines of a pod but not across leaves?
4. A pod-3 leaf has no VLAN 110. Does it still receive type-2/type-3 routes for VNI 10110? What decides whether they're kept?
5. 16 leaves × 48 × 25G down, 8 × 100G up: oversubscription per leaf? What changes at the super-spine tier?

## Misconceptions
| Misconception | Probe |
|---|---|
| "Unnumbered = no IP at all, so no loopbacks needed" | what's the BGP router-id / VTEP source then? |
| "Super-spines must run EVPN with route reflection" | they're eBGP route servers with next-hop-unchanged — what would RR change? |
| "RT filtering is automatic" | import policy vs RT constraint (RFC 4684) — which saves memory on the *sender*? |

## Faults
| id | Symptom | Root cause |
|---|---|---|
| `extcomm-ss` | every inter-pod flow fails, sessions up, prefixes exchanged | both super-spines lost `send-community extended` (no RTs) |
| `ipv6-off-p2l3` | h23 unreachable, links up/up | `no ipv6 enable` on Et1-2 plus `no ip routing ipv6 interfaces` |
| `maxpaths-p1l1` | all inter-pod traffic via one spine | maximum-paths 1 |
| `spine-asn-p3s2` | pod 3 down to one path | p3s2 remote-as 65399 for leaves |
