#!/usr/bin/env bash
# wait-healthy.sh <clab-lab-name> [timeout-s] — block until no container of the lab is
# "health: starting", then print status, per-container RAM and host RAM.
lab=$1; t=${2:-1200}; end=$((SECONDS + t))
while (( SECONDS < end )); do
  n=$(docker ps --filter "label=containerlab=$lab" --format '{{.Status}}' | grep -c 'health: starting')
  [[ $n == 0 ]] && break
  sleep 15
done
docker ps --filter "label=containerlab=$lab" --format '{{.Names}}: {{.Status}}'
docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' $(docker ps -q --filter "label=containerlab=$lab")
free -g | head -2
