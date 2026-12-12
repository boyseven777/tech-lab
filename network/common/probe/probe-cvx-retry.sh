#!/usr/bin/env bash
# Retry of the two Cumulus probes that failed on syntax in the first round.
source <(sed -n '/^H=/,/^}/p' "$(dirname "$0")/probe-cvx.sh")
probe "pim-underlay" 'nv set router pim enable on
nv set interface swp1 router pim
nv set vrf default router pim address-family ipv4 rp 10.255.255.1 group-range 239.1.0.0/16'
probe "qos-ecn" 'nv set qos congestion-control default-global traffic-class 3 min-threshold 150000
nv set qos congestion-control default-global traffic-class 3 max-threshold 1500000
nv set qos congestion-control default-global traffic-class 3 probability 100'
