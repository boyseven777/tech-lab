# shellcheck shell=bash
# Shared helpers for network/bin/lab, checks/*.sh and faults/*.sh.
# Runs inside the WSL `Containerlab` distro.

NET_DIR="${NET_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
REPO_DIR="$(cd "$NET_DIR/.." && pwd)"
RUNS_DIR="${RUNS_DIR:-$HOME/clab-runs}"
ACTIVE_FILE="$RUNS_DIR/.active"
FAULT_FILE="$RUNS_DIR/.fault"
WORK_DIR="$REPO_DIR/notes/progress/work"

# vrnetlab default credentials (lab-only)
N9KV_USER=admin   N9KV_PASS=admin
CVX_USER=cumulus  CVX_PASS='Clab123!'

die()  { echo "lab: $*" >&2; exit 1; }
info() { echo "lab: $*" >&2; }

active_lab() { [[ -f $ACTIVE_FILE ]] && cat "$ACTIVE_FILE"; }

# WSL stops an idle distro (Docker + labs with it) once no wsl.exe session is attached.
# A hidden Windows-side wsl.exe running common/clab-keepalive holds it open while a lab runs.
KEEPALIVE_PID="$RUNS_DIR/.keepalive.pid"
keepalive_start() {
  if [[ -f $KEEPALIVE_PID ]] && kill -0 "$(cat "$KEEPALIVE_PID")" 2>/dev/null; then return 0; fi
  command -v powershell.exe >/dev/null || { info "no Windows interop: keep a terminal open on the distro"; return 0; }
  local distro=${WSL_DISTRO_NAME:-Containerlab} script="$NET_DIR/common/clab-keepalive"
  chmod +x "$script" 2>/dev/null || true
  powershell.exe -NoProfile -Command "Start-Process -WindowStyle Hidden -FilePath wsl.exe -ArgumentList '-d','$distro','--exec','/bin/sh','$script'" >/dev/null 2>&1
  for _ in 1 2 3 4 5 6 7 8 9 10; do [[ -f $KEEPALIVE_PID ]] && kill -0 "$(cat "$KEEPALIVE_PID")" 2>/dev/null && return 0; sleep 1; done
  info "warning: keepalive did not start — keep a terminal open on the distro"
}
keepalive_stop() {
  [[ -f $KEEPALIVE_PID ]] && kill "$(cat "$KEEPALIVE_PID")" 2>/dev/null || true
  rm -f "$KEEPALIVE_PID"
}

# container name of a node in the active (or given) lab
cname() { echo "clab-${2:-$(active_lab)}-$1"; }

node_kind() {
  docker inspect -f '{{index .Config.Labels "clab-node-kind"}}' "$(cname "$1" "${2:-}")" 2>/dev/null
}

lab_nodes() { # all node names of the active lab
  docker ps --filter "label=containerlab=${1:-$(active_lab)}" \
    --format '{{.Label "clab-node-name"}}' | sort
}

_ssh() { # user pass host cmd...
  local u=$1 p=$2 h=$3; shift 3
  # vrnetlab's qemu accepts TCP/22 even while the VM is still booting, so ConnectTimeout alone can
  # leave ssh waiting forever: add keepalives and a hard cap (LAB-QUIRKS L6)
  timeout "${SSH_TIMEOUT:-300}" sshpass -p "$p" ssh -q -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -o ConnectTimeout=10 -o ServerAliveInterval=10 -o ServerAliveCountMax=3 "$u@$h" "$@"
}

# cli <node> "<show command>"  — run an operational command on any node kind
cli() {
  local n=$1; shift
  local c; c=$(cname "$n")
  case "$(node_kind "$n")" in
    arista_ceos)       docker exec "$c" Cli -p 15 -c "$*" ;;
    cisco_n9kv)        _ssh "$N9KV_USER" "$N9KV_PASS" "$c" "$*" ;;
    nvidia_cumulusvx)  _ssh "$CVX_USER" "$CVX_PASS" "$c" "$*" ;;
    linux|"")          docker exec "$c" sh -c "$*" ;;
    *)                 docker exec "$c" sh -c "$*" ;;
  esac
}

# cfg <node> <<'EOF' ... EOF  — push configuration lines (vendor syntax) from stdin
cfg() {
  local n=$1 c body; c=$(cname "$n"); body=$(cat)
  case "$(node_kind "$n")" in
    arista_ceos)      docker exec -i "$c" Cli -p 15 <<<"configure
$body
end" ;;
    cisco_n9kv)       _ssh "$N9KV_USER" "$N9KV_PASS" "$c" <<<"configure terminal
$body
end" ;;
    nvidia_cumulusvx) _ssh "$CVX_USER" "$CVX_PASS" "$c" "bash -s" <<<"$body" ;;   # body = nv set ... lines
    *)                docker exec -i "$c" sh -s <<<"$body" ;;
  esac
}

# export_config <node>  — print the node's running config in a form startup-config accepts
export_config() {
  local n=$1
  case "$(node_kind "$n")" in
    # cEOS `Cli -c` echoes "> <command>" (and a blank line) before the output - strip them
    arista_ceos)      cli "$n" "show running-config" | sed -e '/^> show running-config/d' -e '/./,$!d' ;;
    cisco_n9kv)       cli "$n" "show running-config" ;;
    nvidia_cumulusvx) cli "$n" "nv config show -o yaml" | grep -v "hashed-password: '\*'" ;;  # '*' would lock the login (LAB-QUIRKS C11)
    *)                return 1 ;;
  esac
}

node_ready() {
  local n=$1 c; c=$(cname "$n")
  case "$(node_kind "$n")" in
    arista_ceos) # CLI up AND (no BGP configured OR the BGP agent is warm)
      docker exec "$c" Cli -c "show version" >/dev/null 2>&1 &&
        ! docker exec "$c" Cli -c "show ip bgp summary" 2>&1 | grep -q "not warm" ;;
    cisco_n9kv) # healthy, or vrnetlab's console bootstrap timed out but the VM is up and answers SSH (LAB-QUIRKS N11)
      [[ $(docker inspect -f '{{.State.Health.Status}}' "$c" 2>/dev/null) == healthy ]] && return 0
      docker logs "$c" 2>&1 | grep -q "operation timed out, closing connection" &&
        SSH_TIMEOUT=60 cli "$n" "show version" 2>/dev/null | grep -q "NXOS" ;;
    nvidia_cumulusvx)
      [[ $(docker inspect -f '{{.State.Health.Status}}' "$c" 2>/dev/null) == healthy ]] ;;
    *) docker exec "$c" true >/dev/null 2>&1 ;;
  esac
}

# --- check helpers -----------------------------------------------------------
PASS=0 FAIL=0
pass() { echo "  PASS  $*"; PASS=$((PASS+1)); }
fail() { echo "  FAIL  $*"; FAIL=$((FAIL+1)); }
# expect <desc> <node> <cmd> <grep -E pattern>
expect() {
  local d=$1 n=$2 cmd=$3 pat=$4 out
  out=$(cli "$n" "$cmd" 2>&1)
  if grep -Eq -- "$pat" <<<"$out"; then pass "$d"; else fail "$d"; echo "$out" | sed 's/^/        | /' | head -15; fi
}
# expect_not <desc> <node> <cmd> <pattern>
expect_not() {
  local d=$1 n=$2 cmd=$3 pat=$4 out
  out=$(cli "$n" "$cmd" 2>&1)
  if grep -Eq -- "$pat" <<<"$out"; then fail "$d"; echo "$out" | sed 's/^/        | /' | head -15; else pass "$d"; fi
}
# expect_count <desc> <node> <cmd> <pattern> <min-count>  — at least N matching lines
expect_count() {
  local d=$1 n=$2 cmd=$3 pat=$4 want=$5 out got
  out=$(cli "$n" "$cmd" 2>&1); got=$(grep -Ec -- "$pat" <<<"$out" || true)
  if (( got >= want )); then pass "$d ($got/$want)"; else fail "$d ($got/$want)"; echo "$out" | sed 's/^/        | /' | head -20; fi
}
# ping_fail <desc> <host-node> <dst>  — must NOT be reachable
ping_fail() { expect_not "$1" "$2" "ping -c2 -W1 $3" " 0% packet loss"; }
# ping_ok <desc> <host-node> <dst> [extra ping args]
ping_ok() { expect "$1" "$2" "ping -c3 -W1 ${4:-} $3" " 0% packet loss"; }
summary() { echo "  ---- $PASS passed, $FAIL failed"; [[ $FAIL -eq 0 ]]; }

# n9k_boot_guard <node> - a reloaded N9Kv with no saved boot variable stops at "loader >" (LAB-QUIRKS N6).
# Set "boot nxos" to the image on its own bootflash and save, unless the next-reload variable is already set.
n9k_boot_guard() {
  local n=$1 img
  cli "$n" "show boot" 2>/dev/null | sed -n '/on next reload/,$p' | grep -q "NXOS variable = bootflash:" && return 0
  img=$(cli "$n" "dir bootflash:" 2>/dev/null | grep -o 'nxos[^ ]*\.bin' | head -1)
  [[ -n $img ]] || { echo "lab: $n: no nxos image on bootflash - cannot set boot variable" >&2; return 1; }
  printf 'boot nxos bootflash:/%s\n' "$img" | cfg "$n" >/dev/null 2>&1
  cli "$n" "copy running-config startup-config" >/dev/null 2>&1
  cli "$n" "show boot" 2>/dev/null | sed -n '/on next reload/,$p' | grep -q "NXOS variable = bootflash:/$img" ||
    { echo "lab: $n: boot variable still not set" >&2; return 1; }
}

# n9k_push_full <run-dir> <node> - push <node>.full over SSH (lab up keeps only hostname + boot on the
# serial console, LAB-QUIRKS N5), then save it. The device's output goes to <run-dir>/push-<node>.log.
n9k_push_full() {
  local run=$1 n=$2
  grep -v -E '^(hostname|username|version|!)' "$run/cfg/$n.full" |
    SSH_TIMEOUT=900 cfg "$n" >"$run/push-$n.log" 2>&1 || return 1
  SSH_TIMEOUT=120 cli "$n" "copy running-config startup-config" >>"$run/push-$n.log" 2>&1
}
