---
summary: ceos-clos5 — 5-stage Clos on Arista cEOS (2 super-spines, 3 pods × 2 spines + 4 leaves, 12 hosts); BGP unnumbered (RFC 5549), ASN schemes, multi-tier EVPN, route-target scope, scale
last_verified: 2026-12-12
---
# ceos-clos5 — 5-stage Clos / super-spine (Arista cEOS)

Start: `/fabric-tutor` or `/lab-up ceos-clos5`. ~34 GB RAM, ready in ~2 min. Devices: `lab console <node>`.

## Topology
```mermaid
flowchart TB
  subgraph SS["Super-spines · AS 65000 · each links to all 6 pod spines (numbered /31)"]
    direction LR
    ss1 ~~~ ss2
  end
  subgraph POD1["Pod 1"]
    direction TB
    subgraph P1S["Pod spines · AS 65100"]
      direction LR
      p1s1 ~~~ p1s2
    end
    subgraph P1L["Leaves"]
      direction LR
      p1l1["p1l1 · h11"] ~~~ p1l2["p1l2 · h12"] ~~~ p1l3["p1l3 · h13"] ~~~ p1l4["p1l4 · h14"]
    end
    P1S -- "unnumbered · every spine to every leaf" --- P1L
  end
  subgraph POD2["Pod 2"]
    direction TB
    subgraph P2S["Pod spines · AS 65200"]
      direction LR
      p2s1 ~~~ p2s2
    end
    subgraph P2L["Leaves"]
      direction LR
      p2l1["p2l1 · h21"] ~~~ p2l2["p2l2 · h22"] ~~~ p2l3["p2l3 · h23"] ~~~ p2l4["p2l4 · h24"]
    end
    P2S -- "unnumbered · every spine to every leaf" --- P2L
  end
  subgraph POD3["Pod 3"]
    direction TB
    subgraph P3S["Pod spines · AS 65300"]
      direction LR
      p3s1 ~~~ p3s2
    end
    subgraph P3L["Leaves"]
      direction LR
      p3l1["p3l1 · h31"] ~~~ p3l2["p3l2 · h32"] ~~~ p3l3["p3l3 · h33"] ~~~ p3l4["p3l4 · h34"]
    end
    P3S -- "unnumbered · every spine to every leaf" --- P3L
  end
  SS --- P1S
  SS --- P2S
  SS --- P3S
```
| Item | Value |
|---|---|
| ss<x> Ethernet<k> ↔ spine Ethernet<x> | 10.1.<x>.<2(k−1)>/31, spine = +1; k = 1..6 = p1s1, p1s2, p2s1, p2s2, p3s1, p3s2 |
| spine Ethernet3..6 ↔ leaf Ethernet1/2 | **no IPv4 addresses** — IPv6 link-local + RFC 5549 |
| Loopback0 | ss 10.255.0.1/.2 · pod p spines 10.255.p.1/.2 · leaves 10.255.p.1n |
| Loopback1 (VTEP) | leaves 10.254.p.1n |
| ASN | ss 65000 · pod p spines 65p00 (shared within the pod) · leaf n of pod p 65p0n |
| VRF RED | L3VNI 50001, anycast GW .1, virtual MAC 00:1c:73:00:00:99 |
| VLAN 10 | 10.10.10.0/24, VNI 10010, on **every** leaf (stretched across pods) |
| Pod VLAN p10 | 10.1p.0.0/24, VNI 10p10, **only** on pod p's leaves |
| Hosts | h<p><n>: leaves 1–2 → VLAN 10 10.10.10.<p><n>; leaves 3–4 → pod VLAN 10.1p.0.<n> |

## What's pre-configured (intermediate lab)
This lab is about **scaling a 5-stage fabric**, so you add a pod to a running one:

| Pre-configured | You build |
|---|---|
| pods 1 and 2: spines and leaves with the unnumbered tier, ASNs, EVPN and VLANs | pod 3: p3s1, p3s2, p3l1–p3l4 (they start management-only) |
| ss1 / ss2 with their links and sessions to pods 1–2 | the super-spines' links and sessions to pod 3 |

Study pods 1–2 first (`show running-config`, `show ip bgp summary`): they're your template, and tasks 1–2 ask you to explain them.

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **5-stage underlay:** read the numbered super-spine tier and the **unnumbered** spine–leaf tier in pods 1–2, then build both for pod 3 | every leaf reaches every VTEP over both pod spines; 9000-byte DF ping across 5 stages |
| 2 | **ASN scheme:** justify shared ASN per pod-spine pair vs unique leaf ASNs | you can explain which paths AS-path loop prevention kills, and why that's wanted |
| 3 | **Multi-tier EVPN** for pod 3: leaf → pod spine → super-spine | remote-pod type-3 routes keep the *original* VTEP as next hop |
| 4 | **Stretch vs route:** VLAN 10 everywhere, pod VLANs routed | h11 ↔ h31 (bridged across pods), h13 ↔ h33 (routed) |
| 5 | **Route-target scope:** pod VLANs stay in their pod | a pod-3 leaf has no MAC-VRF for VNI 10110 |
| 6 | *Scale drill:* add many MACs/hosts on one leaf (`lab exec h11 "macgen 200"`) and measure EVPN state per tier | discuss RT constraint (RFC 4684), route counts, convergence |
| 7 | *Explore:* BGP PIC (`bgp additional-paths install`), oversubscription and breakout math for this fabric | discussed with the tutor |

**cEOS-lab quirk** (handled by `lab up`): RFC 5549 routes go through the software device `fwd0` (MTU 1500 by default), so `lab up` raises it to 9214. Ask the tutor why a real ASIC doesn't care.
