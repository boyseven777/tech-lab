#!/usr/bin/env bash
# verify-lab.sh <lab> — build-time verification of one lab (run in the Containerlab distro):
#   1 start configs boot            2 solution converges, all checks pass
#   3 every fault breaks >=1 check, and the lab recovers after `fault --reveal`
#   4 pause (save) -> resume restores the work, all checks pass again
# Refuses to run if the learner already has saved work for <lab> (it would be overwritten).
set -uo pipefail
L=${1:?lab}
NET_DIR="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
LAB="$NET_DIR/bin/lab"
source "$NET_DIR/common/lib.sh"
[[ ! -d $WORK_DIR/$L ]] || { echo "refusing: saved learner work exists in $WORK_DIR/$L"; exit 2; }
RES=()
step() { RES+=("$1|$2"); printf '\n### %-60s %s\n' "$1" "$2"; }
converge() { # wait until `lab check all` passes (max $1 s)
  local end=$((SECONDS + ${1:-240}))
  while (( SECONDS < end )); do "$LAB" check all >/tmp/verify-$L.log 2>&1 && return 0; sleep 15; done
  grep -E "FAIL" /tmp/verify-$L.log | head -10; return 1
}
[[ -n $(active_lab || true) ]] && "$LAB" pause --discard

t0=$SECONDS
if "$LAB" up "$L" --start >/dev/null; then step "start configs boot" "PASS ($((SECONDS - t0))s)"; else step "start configs boot" FAIL; fi
# Scaffolding (PLAN.md): give pre-built layers time to converge, then report the start state. It must
# leave work for the learner (>=1 failing check); the passing count shows what the start pre-builds.
best=-1
for i in 1 2 3 4 5 6; do
  "$LAB" check all >/tmp/verify-$L-start.log 2>&1
  p=$(grep -c "^  PASS" /tmp/verify-$L-start.log); f=$(grep -c "^  FAIL" /tmp/verify-$L-start.log)
  (( p > best )) && { best=$p; bf=$f; cp /tmp/verify-$L-start.log /tmp/verify-$L-start.best; }
  sleep 30
done
if (( bf > 0 )); then step "start state leaves work for the learner" "PASS ($best pre-built passing, $bf to build)"
else step "start state leaves work for the learner" "FAIL (all $best checks already pass)"; fi
"$LAB" pause --discard

t0=$SECONDS
"$LAB" up "$L" --solution >/dev/null || { step "solution deploy" FAIL; exit 1; }
if converge 300; then step "solution converges, all checks pass" "PASS ($((SECONDS - t0))s)"; else step "solution converges" FAIL; fi

for f in $("$LAB" fault list); do
  "$LAB" fault "$f" >/dev/null
  sleep 25
  if "$LAB" check all >/tmp/verify-$L-fault.log 2>&1; then step "fault $f breaks a check" "FAIL (nothing failed)"
  else step "fault $f breaks a check" "PASS ($(grep -c FAIL /tmp/verify-$L-fault.log) failing)"; fi
  "$LAB" fault --reveal >/dev/null
  if converge 240; then step "fault $f recovers after reveal" PASS; else step "fault $f recovers after reveal" FAIL; fi
done

"$LAB" pause >/dev/null
n=$(ls "$WORK_DIR/$L" 2>/dev/null | wc -l)
step "pause saved configs" "$([[ $n -gt 0 ]] && echo "PASS ($n files)" || echo FAIL)"
t0=$SECONDS
"$LAB" up "$L" --resume >/dev/null
if converge 300; then step "resume restores work, all checks pass" "PASS ($((SECONDS - t0))s)"; else step "resume restores work" FAIL; fi
"$LAB" pause --discard
rm -rf "${WORK_DIR:?}/$L"

echo; echo "==== verify $L"; for r in "${RES[@]}"; do printf '  %-55s %s\n' "${r%%|*}" "${r#*|}"; done
! printf '%s\n' "${RES[@]}" | grep -q 'FAIL'
