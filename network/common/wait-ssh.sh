#!/usr/bin/env bash
# wait-ssh.sh <host> <user> <pass> [timeout-s] — block until `show version` answers over SSH
h=$1 u=$2 p=$3 t=${4:-1500}; end=$((SECONDS + t)); start=$SECONDS
until sshpass -p "$p" ssh -q -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5 "$u@$h" "show version" >/dev/null 2>&1; do
  (( SECONDS < end )) || { echo "timeout waiting for $h"; exit 1; }
  sleep 15
done
echo "$h ready after $((SECONDS - start))s"
