---
summary: mv-interop is one EVPN-VXLAN fabric from three vendors. A cEOS spine and a Cumulus spine serve an Arista MLAG pair, an NX-OS vPC pair (N9Kv) and a Cumulus EVPN-MH pair. Tasks cover cross-vendor EVPN sessions, route-target interop, L2/L3 VNIs across vendors and a fabric-wide anycast gateway. Advanced lab: underlay and pair redundancy come pre-built.
last_verified: 2026-12-13
---
# mv-interop: one EVPN fabric, three vendors

Start with `/fabric-tutor` or with `/lab-up mv-interop`.

The lab needs about 32 GB RAM and is ready in about 10 min (the N9Kv pair is the slowest). Log in with `lab console <node>`:

| Vendor | Credentials | Useful commands |
|---|---|---|
| cEOS | `admin` / `admin` | `show bgp evpn summary`, `show vxlan vtep` |
| N9Kv | `admin` / `admin` | `show nve peers`, `show bgp l2vpn evpn summary` |
| Cumulus | `cumulus` / `Clab123!` | `nv show …`, `sudo vtysh` |

## Topology
```mermaid
flowchart TB
  subgraph SP["Spines · AS 65000 · each links to every leaf (numbered /31)"]
    direction LR
    spine1["spine1 · cEOS"] ~~~ spine2["spine2 · Cumulus"]
  end
  subgraph CE["Arista MLAG pair · VTEP 10.254.1.12"]
    direction LR
    ce1 <-- "peer-link Et3-4" --> ce2
  end
  subgraph NX["NX-OS vPC pair · VTEP 10.254.2.12"]
    direction LR
    nx1 <-- "peer-link Eth1/3-4 · keepalive Eth1/6" --> nx2
  end
  subgraph CV["Cumulus EVPN-MH pair · ES on bond1"]
    direction LR
    cv1 ~~~ cv2
  end
  SP --- CE
  SP --- NX
  SP --- CV
  CE -- "LACP" --- hce
  ce1 -- "Et6" --- h20
  NX -- "LACP" --- hnx
  CV -- "LACP" --- hcv
```
| Link | Addressing |
|---|---|
| spine*s* port *i* ↔ leaf uplink *s* | 10.0.*s*.(2(*i*−1))/31 on the spine, +1 on the leaf; *i* = 1 ce1, 2 ce2, 3 nx1, 4 nx2, 5 cv1, 6 cv2 |
| leaf uplinks | cEOS Et1/Et2 · N9Kv Eth1/1-2 · Cumulus swp1/swp2 |

## What's pre-configured (advanced lab)
This lab is about **making three vendors agree on one overlay**:

| Pre-configured | You build |
|---|---|
| both spines, complete: underlay plus EVPN transit to every leaf | each leaf's VTEP: Arista Lo1 + Vxlan1, NX-OS loopback1 (with the vPC anycast secondary) + nve1, Cumulus `nve vxlan` |
| every leaf's numbered eBGP underlay and Loopback0 | EVPN sessions from every leaf to both spine loopbacks |
| Arista MLAG, NX-OS vPC, Cumulus EVPN-MH segment, host ports, VLANs 10/20 (no VNIs) | VNIs with **explicit** route-targets, VRF RED + L3VNI 50001, anycast gateways with one shared MAC |

## Plan
| Item | Value |
|---|---|
| ASNs | spines 65000 · ce1 65101, ce2 65102, nx1 65103, nx2 65104, cv1 65105, cv2 65106 |
| VTEPs | Arista pair shares Lo1 10.254.1.12 · NX-OS 10.254.2.3/.4 + secondary 10.254.2.12 · Cumulus = lo 10.255.1.5/.6 |
| Route-targets | VNI:VNI everywhere (10010:10010, 10020:10020, 50001:50001). Auto-RTs differ per vendor and ASN |
| Tenant | VRF RED L3VNI 50001 · VLAN 10 10.10.10.0/24 VNI 10010 · VLAN 20 10.10.20.0/24 VNI 10020 |
| Gateway | .1 in every subnet, **one** virtual MAC 00:1c:73:00:00:99 on all vendors |
| BUM | ingress replication (type-3) everywhere |

## Hosts (pre-configured; don't change them)
| Host | Attached | IP / GW | VLAN |
|---|---|---|---|
| hce | ce1 Et5 + ce2 Et5 (LACP, MLAG) | 10.10.10.11/24 → .1 | 10 |
| hnx | nx1 Eth1/5 + nx2 Eth1/5 (LACP, vPC) | 10.10.10.12/24 → .1 | 10 |
| hcv | cv1 swp5 + cv2 swp5 (LACP, EVPN-MH) | 10.10.10.13/24 → .1 | 10 |
| h20 | ce1 Et6 | 10.10.20.14/24 → .1 | 20 |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Read the fabric** (pre-configured): underlay and each vendor's pair redundancy | you can compare MLAG, vPC and EVPN-MH in one sentence each |
| 2 | **Cross-vendor EVPN** | both spines see 6 EVPN peers; every vendor sees the other vendors' VTEPs |
| 3 | **L2 interop** | hce, hnx and hcv reach each other in VLAN 10 (ARP flushed, so BUM must work), also with 8900 bytes |
| 4 | **L3 interop** | every pair routes to h20 over L3VNI 50001 |
| 5 | **One gateway** | every host resolves 10.10.10.1 to 00:1c:73:00:00:99 |
| 6 | *Explore:* compare each vendor's auto-RT and RD format, how NX-OS and Arista treat the Cumulus ES routes (type-1/4), asymmetric vs symmetric IRB defaults | discussed with the tutor |

Check your work with `/lab-check <task>` or `lab check all`.
