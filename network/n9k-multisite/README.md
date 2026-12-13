---
summary: n9k-multisite is Cisco NX-OS VXLAN EVPN Multi-Site on N9Kv-lite. Two sites each have a spine route reflector, a leaf and 2 anycast border gateways, and a DCI core joins them. Tasks cover the DCI underlay, anycast BGWs, eBGP EVPN between sites, VTEP hiding and stretched vs routed tenants. Advanced lab: both site fabrics come pre-built.
last_verified: 2026-12-13
---
# n9k-multisite: EVPN Multi-Site with anycast BGWs (N9Kv)

Start with `/fabric-tutor` or with `/lab-up n9k-multisite`.

The lab needs about 72 GB RAM (8 N9Kv) and is ready in about 10–15 min. To reach a device, run `lab console <node>` (`admin` / `admin`). dci1 is FRR: `lab exec dci1 "vtysh -c 'show bgp summary'"`.

## Topology
```mermaid
flowchart TB
  subgraph A["Site A · AS 65011"]
    direction TB
    spineA["spineA · RR"] --- leafA1["leafA1 · hA1 VLAN 10, hA2 VLAN 20"]
    spineA --- BGWA
    subgraph BGWA["Anycast BGWs · VIP 10.254.10.100"]
      direction LR
      bgwA1 ~~~ bgwA2
    end
  end
  subgraph B["Site B · AS 65021"]
    direction TB
    spineB["spineB · RR"] --- leafB1["leafB1 · hB1 VLAN 10, hB2 VLAN 30"]
    spineB --- BGWB
    subgraph BGWB["Anycast BGWs · VIP 10.254.20.100"]
      direction LR
      bgwB1 ~~~ bgwB2
    end
  end
  BGWA -- "Eth1/2 · each BGW" --- dci1["dci1 · DCI core · FRR AS 65100"]
  dci1 -- "Eth1/2 · each BGW" --- BGWB
```
| Link | Addressing |
|---|---|
| spineX Eth1/1, 1/2, 1/3 ↔ leafX1, bgwX1, bgwX2 Eth1/1 | 10.0.X.0, .2, .4 /31 on the spine, +1 on the peer (X = 10 for A, 20 for B) |
| bgwA1, bgwA2, bgwB1, bgwB2 Eth1/2 ↔ dci1 eth1–4 | 10.100.0.0, .2, .4, .6 /31 on the BGW, +1 on dci1 |

## What's pre-configured (advanced lab)
This lab is about **Multi-Site**, so each site already works on its own:

| Pre-configured | You build |
|---|---|
| spines: OSPF, iBGP EVPN route reflector for all 3 VTEPs | the BGWs' Multi-Site role: `evpn multisite border-gateway`, VIP loopback100, NVE `multisite border-gateway interface`, `multisite ingress-replication` |
| leaves: OSPF, VTEP, VLANs/VNIs, VRF RED, anycast gateway, ingress replication, iBGP to the RR | fabric- and DCI-tracking, the DCI underlay (eBGP to dci1, only BGW loopbacks + VIP) |
| BGWs as plain site members: OSPF, loopback0/1, iBGP EVPN to the RR, the DCI port without an address | eBGP EVPN between the sites' BGWs (`peer-type fabric-external`, `rewrite-evpn-rt-asn`), VLAN 10 + VRF RED on the BGWs |
| dci1, the provider: not yours to change | |

## Plan
| Item | Value |
|---|---|
| Site ASN / site-id | A 65011, B 65021 (`evpn multisite border-gateway <site ASN>`) |
| Loopbacks | spine 10.255.X.1 · leaf Lo0 10.255.X.11, VTEP 10.254.X.11 · BGW Lo0 10.255.X.21/.22, VTEP 10.254.X.21/.22 · **VIP** 10.254.X.100 (loopback100, same on both BGWs) |
| DCI | eBGP to dci1 (AS 65100); advertise only Lo0, Lo1 and the VIP |
| Inter-site EVPN | eBGP multihop Lo0 ↔ Lo0, every BGW of A with every BGW of B |
| BUM | ingress replication inside the sites and across the DCI |
| Tenant | VRF RED L3VNI 50001 · VLAN 10 VNI 10010 stretched · VLAN 20 VNI 10020 site A only · VLAN 30 VNI 10030 site B only · anycast GW .1, MAC 0000.2222.3333 |

## Hosts (pre-configured; don't change them)
| Host | Attached | IP / GW | VLAN |
|---|---|---|---|
| hA1 | leafA1 Eth1/2 | 10.10.10.11/24 → .1 | 10 |
| hA2 | leafA1 Eth1/3 | 10.10.20.12/24 → .1 | 20 |
| hB1 | leafB1 Eth1/2 | 10.10.10.21/24 → .1 | 10 |
| hB2 | leafB1 Eth1/3 | 10.10.30.22/24 → .1 | 30 |

## Tasks
| # | Goal | Done when |
|---|---|---|
| 1 | **Read the sites** (pre-configured): OSPF + iBGP RR, ingress replication, why the BGWs are already EVPN clients | you can say what hA1 can reach today and why nothing crosses |
| 2 | **DCI underlay** | dci1 holds both VIPs and the BGW loopbacks, nothing site-internal; jumbo DF ping BGW → remote VIP |
| 3 | **Anycast BGWs + Multi-Site EVPN** | every BGW uses its site VIP and peers EVPN with both remote BGWs |
| 4 | **Stretch and route across sites** | hA1 ↔ hB1 bridged (also with 8900 bytes), hA2 ↔ hB2 routed |
| 5 | **VTEP hiding** | leafA1 never tunnels to a site-B VTEP; hB1's MAC sits behind the local VIP |
| 6 | *Explore:* fabric vs DCI tracking (what happens when a BGW loses its DCI link), BUM across Multi-Site, Multi-Site vs `ceos-dci`'s RFC 9014 gateway | discussed with the tutor |

Check your work with `/lab-check <task>` or `lab check all`.
