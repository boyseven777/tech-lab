# desc: minimal routing keeps the diameter at local -> global -> local (at most 4 routers on any host-to-host path)
hops() { cli "$1" "traceroute -n -q1 -w1 $2" | grep -cE '^ *[0-9]+ '; }
for pair in "h11 10.3.3.10" "h22 10.1.1.10" "h33 10.2.2.10"; do
  set -- $pair; n=$(( $(hops "$1" "$2") - 1 ))
  (( n <= 4 )) && pass "$1 -> $2 crosses $n routers (<= 4)" || fail "$1 -> $2 crosses $n routers (expected <= 4: local, global, local)"
done
