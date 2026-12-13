---
summary: TUTOR-ONLY notes for n9k-clos (task-to-check map, subskills, diagnostic questions, misconceptions, faults). Do not show to the learner.
---
# n9k-clos: tutor notes (spoilers)

## Task → check → subskills
| Task | Check (`lab check …`) | Curriculum subskills |
|---|---|---|
| 1 | `01-underlay` | underlay: IGP underlay (OSPF p2p), PIM-SM, anycast RP, MTU |
| 2 | `02-evpn-overlay` | overlay: iBGP + RR vs eBGP, multicast BUM vs ingress replication, RT3 |
| 3 | `03-l2-l3` | overlay: RT2, symmetric IRB, anycast GW, RT5 host routes |
| 4 | `04-vpc` | redundancy: vPC, peer-link vs keepalive, anycast VTEP, PIP vs VIP |
| 5 | `05-north-south` | topology: border role; security: VRF-lite isolation; dci: L3 handoff |
| 6 | `06-trm` | overlay: TRM / MVPN (RT 6–7), tenant RP |
| 7 | `07-qos-roce` | qos: DSCP classification, PFC no-drop class, CNP priority |

## Scaffolding (intermediate+ lab)
`tools/gen.py` `start_of()` filters the solution: it keeps features, boot, OSPF underlay, interfaces, loopbacks (no VTEP secondary), vPC and host ports, and VLANs without vn-segment. It drops PIM, RPs, VNIs, NVE, VRFs, SVIs, BGP, TRM, border sub-interfaces and QoS. At the start OSPF and vPC adjacency are up; everything overlay is the learner's. Ask first why the underlay is OSPF + iBGP here when the cEOS labs used eBGP everywhere.

## Diagnostic questions (pick 3–5, easy to hard)
1. This fabric uses OSPF for the underlay and iBGP for the overlay. Why not eBGP everywhere, as in the cEOS labs? What does the RR design change?
2. A new host ARPs in VLAN 10 on leaf3. Trace that broadcast: which group, which RP, which tree does it travel on?
3. Why do leaf1 and leaf2 need a **secondary** Loopback1 address, and what would `advertise-pip` change for type-5 routes?
4. With the peer-link down, which vPC peer suspends its ports, and why does the keepalive matter for that decision?
5. TRM: h1 sends to 226.1.1.1. Which BGP route types tell leaf1 that leaf3 has a receiver?

## Misconceptions to probe
| Misconception | Probe |
|---|---|
| "Multicast BUM is only an optimisation; ingress replication is the same" | what state lives in the underlay with each? What breaks when the RP is wrong? |
| "The vPC keepalive carries data" | what crosses Eth1/6 vs the peer-link? |
| "Anycast RP and the tenant RP are the same thing" | 10.254.254.1 (underlay, BUM) vs 10.10.99.1 (VRF RED, TRM): who uses which? |
| "The underlay RP only matters for BUM" | the TRM group 225.3.3.3 needs an underlay RP too. With `group-list 239.0.0.0/8` the control plane looks perfect and no packet arrives (LAB-QUIRKS N9) |
| "TRM works, the multicast arrived" | was it routed by TRM, or bridged over a stretched VLAN and routed locally? Look at the (S,G) incoming interface (L3VNI Vlan3001 = TRM) |
| "`next-hop-unchanged` is needed here too" | iBGP RR: what does a reflector do with the next hop by default? |
| "A port-channel takes any member" | NX-OS refuses members whose MTU or PFC differ (LAB-QUIRKS N7) |
| "The boot variable is a real-hardware detail" | a reload here stops at `loader >` without it (LAB-QUIRKS N6) |

## Teaching notes
- `show nve peers`, `show nve vni`, `show l2route evpn mac all`, `show bgp l2vpn evpn`, `show ip mroute vrf RED`, `show bgp ipv4 mvpn`, `show vpc consistency-parameters vpc 1`.
- BUM trace: `show ip mroute 239.1.1.10` on a spine (RP), before and after h2 pings an unknown host.
- VLAN 20 exists only on leaf3 on purpose, so traffic to h3 can't be bridged from another leaf.
- TRM demo: on h3 run `sysctl -w net.ipv4.icmp_echo_ignore_broadcasts=0; ip addr add 226.1.1.1/32 dev eth1 autojoin`, then on h1 `ping -t 8 226.1.1.1`.
- N9Kv data-plane learning after a config change can take 1–2 min (vPC, NVE hold-up timers). Give it time before calling a fault.
- Don't shut the peer-link on N9Kv-lite: the suspended vPC member comes back err-disabled (`BCM API failed`) until a reload (LAB-QUIRKS N10). Discuss peer-link failure instead.
- RoCE: N9Kv has no real queues. Grade on `show policy-map`, `show running-config ipqos`, `show policy-map system type network-qos`.

## Faults (`lab fault <id>`; random preferred)
| id | Symptom given | Root cause |
|---|---|---|
| `rp-mismatch-leaf3` | h2 can't reach h1 in the same VLAN; routing and BGP fine | leaf3 underlay RP (224/4) is 10.254.254.9 |
| `mcast-group-leaf3` | new ARP from leaf3's VLAN 10 doesn't reach other VTEPs | VNI 10010 on group 239.1.1.99 on leaf3 |
| `trm-group-leaf3` | unicast fine, no multicast to h3 on leaf3 | leaf3 L3VNI 50001 on underlay group 225.3.3.9 instead of 225.3.3.3 |
| `wan-asn-border1` | RED lost internet and its default route; BLUE fine | wrong remote-as 65501 for wan1 in VRF RED |
| `keepalive-leaf2` | everything forwards, both peers complain about the keepalive | leaf2 peer-keepalive destination 10.199.0.9 (should be 10.199.0.0) |
