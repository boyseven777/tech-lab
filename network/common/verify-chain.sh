#!/bin/bash
# Run verify-lab.sh for several labs one after another, once no other verify run is active.
# Usage: verify-chain.sh <lab>...   Logs: /tmp/verify-<lab>.out, copied to ~/clab-runs/verify-logs/
D=$(dirname "$(readlink -f "$0")")
while pgrep -f "[v]erify-lab.sh" >/dev/null || [ -s ~/clab-runs/.active ]; do sleep 30; done
for L in "$@"; do
  bash "$D/verify-lab.sh" "$L" > /tmp/verify-$L.out 2>&1; echo "$L exit=$?" >> ~/clab-runs/verify-chain.status
  mkdir -p ~/clab-runs/verify-logs; cp /tmp/verify-$L.* ~/clab-runs/verify-logs/ 2>/dev/null
done
echo "chain done $(date)" >> ~/clab-runs/verify-chain.status
