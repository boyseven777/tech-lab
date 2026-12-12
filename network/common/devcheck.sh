#!/usr/bin/env bash
# devcheck.sh <lab> [check|all] — build-time helper: run a lab's checks against a dev deployment
# (deployed directly with containerlab, not registered as the CLI's active lab).
L=${1:?lab}; T=${2:-all}
NET_DIR="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
source "$NET_DIR/common/lib.sh"
active_lab() { echo "$L"; }
rc=0
for f in $([[ $T == all ]] && ls "$NET_DIR/$L/checks/"*.sh || echo "$NET_DIR/$L/checks/$T.sh"); do
  echo "== $(basename "$f" .sh): $(sed -n 's/^# desc: //p' "$f")"
  ( PASS=0 FAIL=0; source "$f"; summary ) || rc=1
done
exit $rc
