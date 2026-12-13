# desc: one anycast gateway for the whole fabric: same IP and the same virtual MAC on every vendor
for h in hce hnx hcv; do
  expect "$h resolves gateway 10.10.10.1 to 00:1c:73:00:00:99" "$h" "ip neigh flush all; ping -c1 -W1 10.10.10.1 >/dev/null; ip neigh show 10.10.10.1" "00:1c:73:00:00:99"
done
