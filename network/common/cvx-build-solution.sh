#!/usr/bin/env bash
# cvx-build-solution.sh <lab> [start] — (re)build network/<lab>/configs/solution/*.yaml for a Cumulus VX lab
# (with "start": build the scaffolded configs/start/*.yaml from configs/nvue-start/<node>.sh; nodes without a
# start script keep their hostname-only start file):
# deploy the lab with its blank start configs in ~/clab-runs/dev-<lab>, apply configs/nvue/<node>.sh on every
# Cumulus node, `nv config apply`, and export `nv config show -o yaml` (so the YAML is exactly what NVUE produced).
# Run inside the Containerlab distro. Leaves the dev lab running (destroy it afterwards). LAB-QUIRKS.md C1.
set -euo pipefail
L=${1:?lab}; MODE=${2:-solution}
NET_DIR="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
LAB_DIR="$NET_DIR/$L"
source "$NET_DIR/common/lib.sh"
keepalive_start
R=$HOME/clab-runs/dev-$L
SRC=nvue; DST=solution; [[ $MODE == start ]] && { SRC=nvue-start; DST=start; }
mkdir -p "$R" "$LAB_DIR/configs/$DST"
rsync -a --delete --exclude 'clab-*' "$LAB_DIR/" "$R/"; mkdir -p "$R/cfg"; cp "$LAB_DIR"/configs/start/* "$R/cfg/"
cd "$R"; containerlab deploy -t topo.clab.yml --reconfigure >deploy.log 2>&1 || { tail -20 deploy.log; exit 1; }
active_lab() { echo "$L"; }
build_one() {
  local n=$1 c; c=$(cname "$n")
  [[ -f $LAB_DIR/configs/$SRC/$n.sh ]] || { echo "$n: no $SRC script - keeping its start file"; return 0; }
  until node_ready "$n"; do sleep 10; done
  local out; out=$(_ssh "$CVX_USER" "$CVX_PASS" "$c" "bash -s" <"$LAB_DIR/configs/$SRC/$n.sh" 2>&1) || true
  grep -iE "error|invalid" <<<"$out" | sed "s/^/$n: /" | head -5 || true
  _ssh "$CVX_USER" "$CVX_PASS" "$c" "nv config apply -y" 2>&1 | tail -1 | sed "s/^/$n: /" || true
  _ssh "$CVX_USER" "$CVX_PASS" "$c" "nv config show -o yaml" | grep -v "hashed-password: '\*'" >"$LAB_DIR/configs/$DST/$n.yaml"
  echo "$n: exported $(wc -l <"$LAB_DIR/configs/$DST/$n.yaml") lines to $DST"
}
pids=()
for n in $(lab_nodes "$L"); do
  [[ $(node_kind "$n") == nvidia_cumulusvx ]] || continue
  build_one "$n" & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p" || true; done
