#!/usr/bin/env bash
# cfgtest-ceos.sh <container> <config-file> — load a whole config into a throwaway config session
# (aborted afterwards, nothing changes) and print every line EOS rejects, with context.
C=$1 F=$2
body=$(grep -vE '^\s*!|^end$' "$F")
out=$(docker exec -i "$C" Cli -p 15 2>&1 <<<"configure session t$RANDOM
$body
abort")
if grep -qE '^% ' <<<"$out"; then grep -B2 -E '^% ' <<<"$out" | head -40; echo "RESULT: errors"; else echo "RESULT: clean"; fi
