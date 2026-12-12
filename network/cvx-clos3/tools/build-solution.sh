#!/usr/bin/env bash
# build-solution.sh — (re)build configs/solution/*.yaml: deploy cvx-clos3 with blank start configs in a
# dev dir, apply configs/nvue/<node>.sh to every switch, `nv config apply`, export `nv config show -o yaml`.
# Run inside the Containerlab distro. Leaves the dev lab running for testing (destroy it afterwards).
set -euo pipefail
LAB_DIR="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
source "$LAB_DIR/../common/lib.sh"
R=$HOME/clab-runs/dev-cvx-clos3
mkdir -p "$R"; rsync -a --delete --exclude 'clab-*' "$LAB_DIR/" "$R/"; mkdir -p "$R/cfg"; cp "$LAB_DIR"/configs/start/* "$R/cfg/"
cd "$R"; containerlab deploy -t topo.clab.yml --reconfigure >deploy.log 2>&1 || { tail -20 deploy.log; exit 1; }
active_lab() { echo cvx-clos3; }
for n in $(lab_nodes cvx-clos3); do
  [[ $(node_kind "$n") == nvidia_cumulusvx ]] || continue
  until node_ready "$n"; do sleep 10; done
  out=$(_ssh "$CVX_USER" "$CVX_PASS" "$(cname "$n")" "bash -s" <"$LAB_DIR/configs/nvue/$n.sh" 2>&1) || true
  grep -iE "error|invalid" <<<"$out" | sed "s/^/$n: /" | head -5 || true
  _ssh "$CVX_USER" "$CVX_PASS" "$(cname "$n")" "nv config apply -y" 2>&1 | tail -1 | sed "s/^/$n: /"
  _ssh "$CVX_USER" "$CVX_PASS" "$(cname "$n")" "nv config show -o yaml" >"$LAB_DIR/configs/solution/$n.yaml"
  echo "$n: exported $(wc -l <"$LAB_DIR/configs/solution/$n.yaml") lines"
done
