#!/usr/bin/env bash
# ztp add-on: a DHCP + HTTP provisioning host on the running lab's mgmt network (curriculum level P: partial).
# Called by `lab attach ztp` (cwd = ~/clab-runs/addon-ztp, env LAB, NET_DIR).
#   HTTP  : http://<ztp>/configs/<node>.cfg = the node's CURRENT running config ("golden config" of what you
#           built), so a replacement switch could be provisioned with it
#   DHCP  : dnsmasq with one reservation per cEOS node (its Management0 MAC) and option 67 (bootfile) pointing
#           at that node's config - the EOS ZTP contract. N9Kv POAP and Cumulus ZTP would need DHCP on the VM's
#           own mgmt port, which vrnetlab NATs behind the container, so for them it is theory + HTTP.
#   Test  : ztp-test.py sends a DHCP DISCOVER for a node's MAC from a lab host and prints the offer's bootfile.
set -euo pipefail
source "$NET_DIR/common/lib.sh"
RUN="$RUNS_DIR/$LAB"; NAME="addon-ztp-$LAB"; A="$NET_DIR/common/addons/ztp"
prefix=$(grep -m1 -oE 'ipv4-subnet: *[0-9.]+' "$RUN/topo.clab.yml" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+')
ZTP_IP=$prefix.248
docker image inspect labztp:latest >/dev/null 2>&1 || docker build -q -t labztp:latest "$A" >/dev/null
mkdir -p www/configs
cp "$A/ztp-test.py" www/
: >dnsmasq.conf
cat >>dnsmasq.conf <<CONF
# answer only reserved MACs (no dynamic pool), never act as DNS
port=0
interface=eth0
bind-interfaces
dhcp-range=$prefix.0,static,255.255.255.0
dhcp-authoritative
log-dhcp
CONF
n_cfg=0 n_dhcp=0
for n in $(lab_nodes "$LAB"); do
  k=$(node_kind "$n")
  case "$k" in
    arista_ceos|cisco_n9kv|nvidia_cumulusvx)
      ext=cfg; [[ $k == nvidia_cumulusvx ]] && ext=yaml
      export_config "$n" >"www/configs/$n.$ext" 2>/dev/null && n_cfg=$((n_cfg + 1)) || rm -f "www/configs/$n.$ext" ;;
  esac
  if [[ $k == arista_ceos ]]; then
    c=$(cname "$n" "$LAB")
    mac=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.MacAddress}}{{end}}' "$c")
    ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$c")
    echo "dhcp-host=$mac,$ip,$n,set:$n" >>dnsmasq.conf
    echo "dhcp-option=tag:$n,option:bootfile-name,http://$ZTP_IP/configs/$n.cfg" >>dnsmasq.conf
    n_dhcp=$((n_dhcp + 1))
  fi
done
cat >topo.clab.yml <<TOPO
name: $NAME
mgmt:
  network: mgmt-$LAB
  ipv4-subnet: $prefix.0/24
topology:
  defaults:
    labels: { lab-addon-of: $LAB }
  nodes:
    ztp:
      kind: linux
      image: "labztp:latest"
      mgmt-ipv4: $ZTP_IP
      binds: [ "www:/srv/www:ro", "dnsmasq.conf:/etc/dnsmasq.d/lab.conf:ro" ]
      exec:
        - "sh -c 'dnsmasq --conf-file=/etc/dnsmasq.d/lab.conf --log-facility=/tmp/dnsmasq.log'"
        - "sh -c 'cd /srv/www && nohup python3 -m http.server 80 >/tmp/http.log 2>&1 &'"
TOPO
containerlab deploy -t topo.clab.yml --reconfigure >deploy.log 2>&1 || { tail -20 deploy.log; die "ztp deploy failed"; }
echo "ztp attached to $LAB: $n_cfg golden configs served, $n_dhcp cEOS DHCP reservations"
echo "  HTTP   : curl http://$ZTP_IP/configs/   (from the mgmt network; on cEOS: bash sudo ip netns exec ns-MGMT curl ...)"
echo "  DHCP   : docker exec clab-$NAME-ztp cat /etc/dnsmasq.d/lab.conf   (log: /tmp/dnsmasq.log)"
echo "  Test   : docker exec <any lab host> python3 - <mac> < ~/clab-runs/addon-ztp/www/ztp-test.py"
