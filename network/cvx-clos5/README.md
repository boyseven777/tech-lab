---
summary: cvx-clos5 is a 5-stage Clos on NVIDIA Cumulus VX 5.12.1 (NVUE) with 2 super-spines, 2 pods × (2 spines + 3 leaves) and 6 hosts. Tasks cover BGP unnumbered through both tiers, the RFC 7938 ASN scheme, EVPN across pods, stretched vs pod-local VNIs, symmetric IRB and the RoCE profile.
last_verified: 2026-12-13
---
# cvx-clos5: 5-stage Clos (Cumulus VX / NVUE)

Start with `/fabric-tutor` or with `/lab-up cvx-clos5`.

The lab needs about 30 GB RAM (12 VMs × about 1.9 GB) and is ready in about 4 min. To reach a device, run `lab console <node>` (SSH `cumulus` / `Clab123!`), then use `nv show …`, `nv set …`, `nv config apply` or `sudo vtysh`.

## Topology
```mermaid
flowchart TB
  subgraph SS["Super-spines · AS 65000 · each links to all 4 pod spines"]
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
      p1l1["p1l1 · h11 VLAN 10"] ~~~ p1l2["p1l2 · h12 VLAN 110"] ~~~ p1l3["p1l3 · h13 VLAN 110"]
    end
    P1S -- "every spine to every leaf" --- P1L
  end
  subgraph POD2["Pod 2"]
    direction TB
    subgraph P2S["Pod spines · AS 65200"]
      direction LR
      p2s1 ~~~ p2s2
    end
    subgraph P2L["Leaves"]
      direction LR
      p2l1["p2l1 · h21 VLAN 10"] ~~~ p2l2["p2l2 · h22 VLAN 210"] ~~~ p2l3["p2l3 · h23 VLAN 210"]
    end
    P2S -- "every spine to every leaf" --- P2L
  end
  SS --- P1S
  SS --- P2S
```
| Link | Ports |
|---|---|
| ss1 / ss2 ↔ pod spines | ss swp1-4 → p1s1, p1s2, p2s1, p2s2; pod spine swp1 → ss1, swp2 → ss2 |
| pod spine ↔ leaves | pod spine swp3-5 → leaves 1-3 of its pod; leaf swp1 → spine 1, swp2 → spine 2 |
| leaf ↔ host | leaf swp3 → its host (untagged access port) |

Every fabric link is **BGP unnumbered**: no IPv4 addresses on fabric links.

## Plan (yours to implement)
| Item | Value |
|---|---|
| Loopback (router-id, VTEP) | ss1/ss2 10.255.0.1/.2 · pod spines 10.255.*p*.251/.252 · leaves 10.255.*p*.*k* (e.g. p2l3 = 10.255.2.3) |
| ASN (RFC 7938) | super-spines 65000 · pod *p* spines share 65*p*00 · leaves 65*p*0*k* (p1l1 = 65101, p2l3 = 65203) |
| BGP | `remote-as external` on every swp neighbor, IPv4 unicast + L2VPN-EVPN on the same session, BFD on all sessions |
| MTU | fabric 9216, hosts 9000 |
| Tenant | VRF **RED**, L3VNI 50001 |
| VLANs | VLAN 10 10.10.10.0/24 VNI 10010 on **every** leaf · VLAN 110 10.11.0.0/24 VNI 10110 on **p1l2, p1l3 only** · VLAN 210 10.12.0.0/24 VNI 10210 on **p2l2, p2l3 only** |
| Gateway | VRR anycast .1, MAC 00:00:5e:00:01:01. Each leaf also needs its own SVI address (e.g. .241–.246) |
| RoCE | `nv set qos roce mode lossless` on every leaf |

## Hosts (pre-configured; don't change them)
| Host | Leaf port | IP / GW | VLAN |
|---|---|---|---|
| h11 | p1l1 swp3 | 10.10.10.11/24 → .1 | 10 |
| h12 | p1l2 swp3 | 10.11.0.12/24 → .1 | 110 |
| h13 | p1l3 swp3 | 10.11.0.13/24 → .1 | 110 |
| h21 | p2l1 swp3 | 10.10.10.21/24 → .1 | 10 |
| h22 | p2l2 swp3 | 10.12.0.22/24 → .1 | 210 |
| h23 | p2l3 swp3 | 10.12.0.23/24 → .1 | 210 |

## What's pre-configured (intermediate lab)
This lab is about **growing a 5-stage fabric**, so pod 1 is already running and you add pod 2:

| Pre-configured | You build |
|---|---|
| pod 1: p1s1, p1s2, p1l1–p1l3 with underlay, EVPN, VLANs 10 and 110, VRF RED, RoCE | pod 2: p2s1, p2s2, p2l1–p2l3 (they start with only a hostname) |
| ss1 / ss2 with their swp1-2 sessions to pod 1 | the super-spines' swp3-4 sessions to pod 2 |

Read pod 1 first (`nv config show`, `sudo vtysh -c 'show bgp summary'`): it's your template, and the tutor will ask you to explain it.

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Underlay:** unnumbered eBGP through both tiers, RFC 7938 ASNs, BFD, ECMP, jumbo MTU | super-spines see 4 sessions and pod spines 5, all with BFD; p1l1 reaches p2l1 over both pod spines; 8900-byte DF pings across the core |
| 2 | **EVPN across pods** on the same sessions | super-spines carry EVPN for all 4 pod spines; p1l1 floods VNI 10010 to p2l1's VTEP |
| 3 | **Stretched L2 + symmetric IRB** | h11 ↔ h21 bridged (also with 8900 bytes); h12 ↔ h13 inside pod 1; h12 → h22 and h23 → h11 routed |
| 4 | **VNI scope:** pod-local VLANs stay in their pod | pod 2 has no VNI 10110 yet reaches h12 by a routed host route |
| 5 | **RoCE profile** on every leaf (config + show only) | `nv show qos roce` reports lossless with PFC prio 3 and ECN |
| 6 | *Explore:* why pod spines share an ASN, `allowas-in` vs unique spine ASNs, aggregating loopbacks per pod, EVPN route-server vs transit at the super-spines | discussed with the tutor |

Check your work with `/lab-check <task>` or `lab check all`.
