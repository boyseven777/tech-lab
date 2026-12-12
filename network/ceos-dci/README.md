---
summary: ceos-dci — two EVPN-VXLAN sites on Arista cEOS joined over an IP WAN by EVPN gateways (Multi-Site / RFC 9014); L2 stretch vs routed DCI, VTEP hiding, Inter-AS options, DCI MTU
last_verified: 2026-12-12
---
# ceos-dci — Data-center interconnect (Arista cEOS)

Start: `/fabric-tutor` or `/lab-up ceos-dci`. ~15 GB RAM, ready in ~1 min. Devices: `lab console <node>`.

## Topology
```mermaid
flowchart LR
  subgraph A["Site A · AS 6501x"]
    direction TB
    spineA --- leafA1["leafA1 · hA1 VLAN 10"]
    spineA --- leafA2["leafA2 · hA2 VLAN 20"]
    spineA --- bgwA
  end
  subgraph B["Site B · AS 6502x"]
    direction TB
    spineB --- leafB1["leafB1 · hB1 VLAN 10"]
    spineB --- leafB2["leafB2 · hB2 VLAN 30"]
    spineB --- bgwB
  end
  bgwA -- "Et2" --- wan1["wan1 · AS 65100"]
  wan1 -- "Et2" --- bgwB
```
| Item | Site A | Site B |
|---|---|---|
| ASN spine / leaf1 / leaf2 / BGW | 65010 / 65011 / 65012 / 65013 | 65020 / 65021 / 65022 / 65023 |
| spine Et1-3 → leaf1, leaf2, BGW | 10.0.10.0/31, .2/31, .4/31 (spine even) | 10.0.20.0/31 … |
| Loopback0 spine / leaf1 / leaf2 / BGW | 10.255.10.1 / .11 / .12 / .13 | 10.255.20.1 / .11 / .12 / .13 |
| VTEP Loopback1 leaf1 / leaf2 / BGW | 10.254.10.11 / .12 / .13 | 10.254.20.11 / .12 / .13 |
| BGW Et2 ↔ wan1 | 10.0.100.0/31 (wan1 .1, Et1) | 10.0.100.2/31 (wan1 .3, Et2) |
| VRF RED, L3VNI 50001 | VLAN 10 10.10.10.0/24 (VNI 10010) **stretched** · VLAN 20 10.10.20.0/24 (VNI 10020) site-local | VLAN 10 stretched · VLAN 30 10.10.30.0/24 (VNI 10030) site-local |
| Hosts | hA1 10.10.10.11 · hA2 10.10.20.12 | hB1 10.10.10.21 · hB2 10.10.30.22 |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Per-site fabric:** underlay + EVPN overlay in each site | leaves in a site reach each other; type-3 routes inside the site |
| 2 | **WAN handoff:** BGWs peer with wan1; only the BGWs' own loopbacks may enter the WAN (and come back into the sites) | wan1 holds 4 BGW loopbacks and nothing else |
| 3 | **Multi-Site gateways:** EVPN between bgwA and bgwB as a *remote domain*, re-originating L2 and L3 routes | hA1 ↔ hB1 (stretched), hA2 ↔ hB2 (routed) |
| 4 | **VTEP hiding:** prove a site-A leaf never tunnels to a site-B VTEP | leafA1 sees hB1's MAC behind bgwA |
| 5 | **DCI MTU:** jumbo frames end to end | 8900-byte DF ping hA1 → hB1 |
| 6 | *Explore:* rebuild it as **Multi-Pod** (one EVPN domain, all VTEPs leaked over the WAN) and compare state and blast radius | discussed with the tutor |
| 7 | *Explore:* **Inter-AS option A** (VRF-lite back-to-back between BGWs), **option B** (EVPN between BGWs, next-hop-self = what you built), **option C** (multihop EVPN between the spines, loopbacks leaked) | discussed with the tutor |
| 8 | *Explore:* BUM across the DCI — what does a stretched VLAN flood between sites, and how would you suppress it (ARP suppression, unknown-unicast drop, no stretch at all)? | discussed with the tutor |
