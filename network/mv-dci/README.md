---
summary: mv-dci is a multi-vendor DCI. An Arista cEOS EVPN site and a Cisco NX-OS (N9Kv) EVPN site are joined over an IP WAN by an Arista RFC 9014 domain gateway and a Cisco Multi-Site border gateway. Tasks cover the DCI underlay, cross-vendor gateway peering, explicit route-targets, stretched vs routed tenants and VTEP hiding on both sides. Advanced lab: both site fabrics come pre-built.
last_verified: 2026-12-13
---
# mv-dci: Arista ↔ Cisco EVPN gateways across a DCI

Start with `/fabric-tutor` or with `/lab-up mv-dci`.

The lab needs about 34 GB RAM (3 N9Kv + 3 cEOS) and is ready in about 10–15 min. To reach a device, run `lab console <node>` (`admin` / `admin`). dci1 is FRR: `lab exec dci1 "vtysh -c 'show bgp summary'"`.

## Topology
```mermaid
flowchart LR
  subgraph A["Site A · Arista cEOS · eBGP"]
    direction TB
    spineA["spineA · AS 65010"] --- leafA1["leafA1 · AS 65011<br/>hA1 VLAN 10, hA2 VLAN 20"]
    spineA --- bgwA["bgwA · AS 65013<br/>RFC 9014 domain gateway"]
  end
  subgraph B["Site B · Cisco N9Kv · OSPF + iBGP AS 65021"]
    direction TB
    spineB["spineB · RR"] --- leafB1["leafB1<br/>hB1 VLAN 10, hB2 VLAN 30"]
    spineB --- bgwB["bgwB · Multi-Site BGW<br/>VIP 10.254.20.100"]
  end
  bgwA -- "Et2" --- dci1["dci1 · DCI provider · FRR AS 65100"]
  dci1 -- "Eth1/2" --- bgwB
```
| Link | Addressing |
|---|---|
| spineA Et1, Et2 ↔ leafA1, bgwA Et1 | 10.0.10.0, .2 /31 on the spine, +1 on the peer |
| spineB Eth1/1, 1/2 ↔ leafB1, bgwB Eth1/1 | 10.0.20.0, .2 /31 on the spine, +1 on the peer |
| bgwA Et2 ↔ dci1 eth1 · bgwB Eth1/2 ↔ dci1 eth2 | 10.100.0.0/31, 10.100.0.2/31 on the gateway, +1 on dci1 |

## What's pre-configured (advanced lab)
This lab is about the **gateway between two vendors**, so each site already works on its own:

| Pre-configured | You build |
|---|---|
| site A: eBGP underlay, eBGP EVPN via spineA, leafA1 VTEP with VLAN 10/20, VRF RED, anycast gateway | bgwA: DCI handoff (only its loopbacks), VLAN 10 with its SVI in VRF RED, the remote EVPN domain towards bgwB |
| site B: OSPF, iBGP EVPN with spineB as RR, leafB1 VTEP with VLAN 10/30, VRF RED, anycast gateway | bgwB: Multi-Site role, VIP loopback100, fabric/DCI tracking, DCI handoff, eBGP EVPN to bgwA (`peer-type fabric-external`) |
| both gateways as plain site members (loopbacks, site link, EVPN to their spine) | the route-targets both vendors agree on |
| dci1, the provider: not yours to change | |

## Plan
| Item | Value |
|---|---|
| Loopbacks | Lo0 10.255.X.n · VTEP Lo1 10.254.X.n (X = 10 site A, 20 site B) · bgwA .13 · bgwB .21 · site B VIP 10.254.20.100 |
| DCI | eBGP to dci1 (AS 65100); advertise only gateway Lo0, Lo1 (and bgwB's VIP) |
| Inter-site EVPN | eBGP multihop bgwA Lo0 (AS 65013) ↔ bgwB Lo0 (AS 65021) |
| Route-targets | explicit **VNI:VNI** everywhere (10010:10010, 50001:50001): auto RTs differ between vendors and ASNs |
| Tenant | VRF RED L3VNI 50001 · VLAN 10 VNI 10010 stretched · VLAN 20 VNI 10020 site A only · VLAN 30 VNI 10030 site B only · anycast GW .1, one MAC 00:1c:73:00:00:99 in both sites |

## Hosts (pre-configured; don't change them)
| Host | Attached | IP / GW | VLAN |
|---|---|---|---|
| hA1 | leafA1 Et2 | 10.10.10.11/24 → .1 | 10 |
| hA2 | leafA1 Et3 | 10.10.20.12/24 → .1 | 20 |
| hB1 | leafB1 Eth1/2 | 10.10.10.21/24 → .1 | 10 |
| hB2 | leafB1 Eth1/3 | 10.10.30.22/24 → .1 | 30 |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Read the two sites** (pre-configured): compare how each vendor builds its fabric | you can name the differences (underlay, EVPN design, RT defaults) and say why nothing crosses yet |
| 2 | **DCI underlay** | dci1 holds bgwA's loopbacks and site B's VIP, nothing site-internal; jumbo DF ping bgwA → 10.254.20.100 |
| 3 | **Gateway peering across vendors** | bgwA ↔ bgwB EVPN up with routes both ways; each side has a tunnel to the other gateway |
| 4 | **Stretch and route across sites** | hA1 ↔ hB1 bridged (also with 8900 bytes), hA2 ↔ hB2 routed |
| 5 | **VTEP hiding on both sides** | leafA1 sees only bgwA for site B; leafB1 sees only the VIP for site A |
| 6 | *Explore:* RFC 9014 vs Cisco Multi-Site (what is standard, what is not), what an anycast BGW pair would add in site B, RT design for multi-vendor DCI | discussed with the tutor |

Check your work with `/lab-check <task>` or `lab check all`.
