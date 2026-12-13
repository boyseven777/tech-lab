---
summary: TUTOR-ONLY notes for cvx-clos5 (task-to-check map, subskills, diagnostic questions, misconceptions, faults). Do not show to the learner.
---
# cvx-clos5: tutor notes (spoilers)

## Task → check → subskills
| Task | Check (`lab check …`) | Curriculum subskills |
|---|---|---|
| 1 | `01-underlay` | topology: 5-stage Clos, super-spine role; underlay: BGP unnumbered (RFC 5549), RFC 7938 ASN scheme, BFD, ECMP, MTU |
| 2 | `02-evpn` | overlay: EVPN across tiers, type-3 VTEP discovery, transit EVPN at spines |
| 3 | `03-l2-l3` | overlay: stretched L2VNI, symmetric IRB, VRR anycast gateway |
| 4 | `04-vni-scope` | overlay/security: VNI scope, routed vs bridged reachability, RT import |
| 5 | `05-roce` | qos: lossless RoCE profile (PFC prio 3, ECN) |

## Scaffolding (intermediate lab)
Start configs pre-build pod 1 and the super-spines' side towards it (`tools/gen.py` `BUILT = (1,)`, scripts in `configs/nvue-start/`, exported by `common/cvx-build-solution.sh cvx-clos5 start`). Pod 2 starts with only a hostname. Make the learner explain pod 1 (shared pod-spine ASN, `remote-as external`, why VLAN 110 is pod-local) before building pod 2.

## Diagnostic questions (pick 3–5, easy to hard)
1. Why do both spines of a pod share one ASN, while every leaf has its own? What would a pod-1 route look like if it came back into pod 1 via ss1?
2. p1l1 learns p2l1's loopback. How many equal paths should it have, and through which tiers?
3. With BGP unnumbered, what is the next hop of an IPv4 route on the wire, and how does the kernel forward to it?
4. h12 (VLAN 110) pings h22 (VLAN 210). Which VNI is in the VXLAN header, and which EVPN route type told p1l2 where h22 is?
5. Pod 2 never configures VLAN 110. Why does it still reach h12, and what would change if you stretched VLAN 110 to pod 2?

## Misconceptions to probe
| Misconception | Probe |
|---|---|
| "5-stage = just more spines" | what new failure domains and ASN rules appear at the super-spine tier? |
| "Super-spines need VTEPs or VNIs" | they carry EVPN as transit only. What does `show evpn vni` show on ss1? |
| "Unnumbered means no addressing at all" | link-local IPv6 next hops, RFC 5549. Look at `show ip route 10.255.2.1` |
| "Every VLAN should be stretched everywhere" | pod-local VLANs plus routing scale better. What does pod 2 hold for VLAN 110? |
| "The pod spines must be EVPN route reflectors" | eBGP only here. What does a spine do with EVPN routes it doesn't import? |

## Teaching notes
- `sudo vtysh -c 'show bgp ipv4 unicast summary'`, `show bgp l2vpn evpn summary`, `show evpn vni`, `show evpn vni 10010`, `show ip route vrf RED`.
- AS-path demo: on p1l1 `sudo vtysh -c 'show bgp ipv4 unicast 10.255.2.1'` shows paths `65100 65000 65200 65201`.
- BFD runs in ptmd, not FRR's bfdd: per-neighbor state is in `show bgp neighbors` (LAB-QUIRKS C4).
- NVUE applies are slow on VX (about 10–30 s). Give a fault 30 s before calling it.

## Faults (`lab fault <id>`; random preferred)
| id | Symptom given | Root cause |
|---|---|---|
| `evpn-off-ss` | intra-pod fine, inter-pod L2 and L3 fail, sessions up | l2vpn-evpn address family disabled on both super-spines |
| `mtu-p1s2` | large transfers from pod 1 stall via p1s2 | p1s2 swp1-5 MTU 1500 |
| `vni-p2l1` | h11 ↔ h21 fail, routed fine | p2l1 VLAN 10 → VNI 10011 |
| `l3vni-p2l3` | h23 reaches its own VLAN only | p2l3 VRF RED L3VNI 50009 |
| `roce-off-p1l2` | RoCE retransmits on p1l2 (show only) | p1l2 lost `qos roce mode lossless` |
