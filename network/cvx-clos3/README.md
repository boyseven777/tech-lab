---
summary: cvx-clos3 — 3-stage leaf-spine on NVIDIA Cumulus VX 5.12.1 (NVUE): unnumbered eBGP + EVPN, MLAG, EVPN multihoming / DF, VRR anycast gateways, VRF-lite border, RoCE lossless profile
last_verified: 2026-12-12
---
# cvx-clos3 — 3-stage leaf-spine (Cumulus VX / NVUE)

Start: `/fabric-tutor` or `/lab-up cvx-clos3`. ~16 GB RAM (7 VMs × ~1.9 GB), ready in ~3 min. Devices: `lab console <node>` (SSH `cumulus` / `Clab123!`), then `nv show …`, `nv set …`, `nv config apply`, or `sudo vtysh`.

## Topology
```mermaid
flowchart TB
  subgraph SP["Spines · AS 65199 · unnumbered eBGP (IPv4 + EVPN) to every switch below"]
    direction LR
    spine1 ~~~ spine2
  end
  subgraph MLAG["MLAG pair"]
    direction LR
    leaf1 <-- "peer-link swp3-4" --> leaf2
  end
  subgraph MH["EVPN multihoming pair"]
    direction LR
    leaf3 ~~~ leaf4
  end
  SP --- MLAG
  SP --- MH
  SP --- border1
  MLAG -- "bond" --- h1
  leaf1 --- h3
  MH -- "bond" --- h2
  leaf4 --- h4
  border1 -- "swp3" --- wan1["wan1 · FRR · AS 65500"]
```
| Node | ASN | Loopback | Ports |
|---|---|---|---|
| spine1 / spine2 | 65199 | 10.255.0.1 / .2 | swp1-4 → leaf1-4, swp5 → border1 |
| leaf1 / leaf2 | 65101 / 65102 | 10.255.1.1 / .2 (shared VTEP 10.255.2.12) | swp1-2 spines, swp3-4 peerlink, swp5 → h1 |
| leaf3 / leaf4 | 65103 / 65104 | 10.255.1.3 / .4 | swp1-2 spines, swp5 → h2 (multihomed) |
| leaf1 swp6 / leaf4 swp6 | — | — | h3 (VLAN 20) / h4 (VLAN 30) |
| border1 | 65105 | 10.255.1.5 | swp1-2 spines, swp3 → wan1 (802.1Q 100 = RED 10.100.1.0/31, 200 = BLUE 10.100.2.0/31) |

| Tenant | Value |
|---|---|
| VRF RED, L3VNI 50001 | VLAN 10 10.10.10.0/24 (VNI 10010), VLAN 20 10.10.20.0/24 (VNI 10020) |
| VRF BLUE, L3VNI 50002 | VLAN 30 10.20.30.0/24 (VNI 10030) |
| Gateway | VRR anycast .1, MAC 00:00:5e:00:01:01 (each leaf also has a unique SVI IP .25x) |

## Hosts (pre-configured)
| Host | Attached | IP / GW |
|---|---|---|
| h1 | leaf1 swp5 + leaf2 swp5, LACP | 10.10.10.11 → .1 |
| h2 | leaf3 swp5 + leaf4 swp5, LACP | 10.10.10.12 → .1 |
| h3 | leaf1 swp6 | 10.10.20.13 → .1 |
| h4 | leaf4 swp6 | 10.20.30.14 → .1 |
| wan1 | border1 swp3 | RED internet 198.51.100.1, BLUE 203.0.113.1 |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Unnumbered underlay** with BFD, jumbo MTU | every leaf reaches every loopback over both spines; 8900-byte DF ping h1 → h2 |
| 2 | **EVPN on the same sessions** (no separate overlay peering) | 3 L2VNIs + 2 L3VNIs up on every leaf |
| 3 | **L2VNI + symmetric IRB** with VRR anycast gateways | h1 ↔ h2 bridged, h2 → h3 routed, RED ↛ BLUE |
| 4 | **MLAG** leaf1/leaf2 with a shared VTEP | peer alive, bond dual-connected, both members route behind 10.255.2.12 correctly |
| 5 | **EVPN multihoming** leaf3/leaf4 for h2 | ES up on both, leaf3 elected DF by preference |
| 6 | **North-south** VRF-lite on border1 | RED → 198.51.100.1, BLUE → 203.0.113.1, nothing crosses |
| 7 | **RoCE lossless profile** on the leaves | `nv show qos roce` reports lossless: PFC prio 3, ECN on TC 3, DSCP trust (config/show only — no Spectrum ASIC in VX) |
| 8 | *Explore:* `nv config diff`/`history`/rollback, NVUE REST API on :8765, DF preference changes, RT-1 mass withdrawal | discussed with the tutor |

Lab note: MLAG `init-delay` and EVPN-MH `startup-delay` are cut to 30 s (default 180 s) so the lab is usable quickly. Ask the tutor why production keeps them long.
