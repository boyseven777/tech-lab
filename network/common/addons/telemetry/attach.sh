#!/usr/bin/env bash
# telemetry add-on: gnmic (gNMI collector) -> Prometheus -> Grafana, attached to the running lab's mgmt network.
# Called by `lab attach telemetry` (cwd = ~/clab-runs/addon-telemetry, env LAB, NET_DIR).
#   cEOS    : gNMI on 6030 (management api gnmi, VRF MGMT), insecure
#   N9Kv    : gNMI on 50051 (feature grpc), TLS skip-verify
#   Cumulus : no gNMI server in 5.12 -> not collected (see LAB-QUIRKS.md C8)
set -euo pipefail
source "$NET_DIR/common/lib.sh"
RUN="$RUNS_DIR/$LAB"
prefix=$(grep -m1 -oE 'ipv4-subnet: *[0-9.]+' "$RUN/topo.clab.yml" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+')
NAME="addon-telemetry-$LAB"
mkdir -p gnmic prometheus grafana/provisioning/datasources grafana/provisioning/dashboards grafana/dashboards

{ echo "username: admin"; echo "password: admin"; echo "timeout: 10s"; echo "encoding: json_ietf"; echo "targets:"
  for n in $(lab_nodes "$LAB"); do
    case "$(node_kind "$n")" in
      arista_ceos) echo "  $(cname "$n" "$LAB"):6030: { name: $n, insecure: true, subscriptions: [ if, bgp ] }" ;;
      cisco_n9kv)  echo "  $(cname "$n" "$LAB"):50051: { name: $n, skip-verify: true, subscriptions: [ nx-if, nx-bgp ] }" ;;
    esac
  done
  cat <<'EOF2'
# cEOS speaks OpenConfig; NX-OS 10.6 lite advertises only its native device model (DME), so N9Kv gets
# native paths (LAB-QUIRKS N12). Prometheus takes only numbers: BGP state strings are copied into a
# session_state label, then the value becomes 1 (established) or 0 (any other state).
subscriptions:
  if:
    paths: [ "/interfaces/interface/state/counters" ]
    mode: stream
    stream-mode: sample
    sample-interval: 10s
  bgp:
    paths: [ "/network-instances/network-instance/protocols/protocol/bgp/neighbors/neighbor/state/session-state" ]
    mode: stream
    stream-mode: sample
    sample-interval: 10s
  nx-if:
    paths: [ "/System/intf-items/phys-items/PhysIf-list/dbgIfIn-items", "/System/intf-items/phys-items/PhysIf-list/dbgIfOut-items" ]
    encoding: json
    mode: stream
    stream-mode: sample
    sample-interval: 10s
  nx-bgp:
    paths: [ "/System/bgp-items/inst-items/dom-items/Dom-list/peer-items/Peer-list/ent-items/PeerEntry-list/operSt" ]
    encoding: json
    mode: stream
    stream-mode: sample
    sample-interval: 10s
processors:
  state-label:
    event-to-tag:
      value-names: [ ".*session-state$", ".*operSt$" ]
      keep: true
  state-number:
    event-strings:
      value-names: [ ".*session-state$", ".*operSt$" ]
      transforms:
        - replace: { apply-on: value, old: "^(?i:established)$", new: "1" }
        - replace: { apply-on: value, old: "^[A-Za-z]+$", new: "0" }
outputs:
  prom:
    type: prometheus
    listen: ":9804"
    path: /metrics
    strings-as-labels: true
    # cEOS stamps each value with its last-change time, so unchanged values (BGP state, idle ports) looked
    # hours old and expired: use the collector clock instead (LAB-QUIRKS A20)
    override-timestamps: true
    export-timestamps: false
    event-processors: [ state-label, state-number ]
EOF2
} >gnmic/gnmic.yaml
(( $(grep -c ':6030\|:50051' gnmic/gnmic.yaml) > 0 )) || die "no gNMI-capable nodes in $LAB (Cumulus has no gNMI server)"

# N9Kv: the lab configs do not enable the gRPC server; turn it on here (becomes part of the running config)
for n in $(lab_nodes "$LAB"); do
  [[ $(node_kind "$n") == cisco_n9kv ]] && { printf 'feature grpc\n' | SSH_TIMEOUT=120 cfg "$n" >/dev/null 2>&1 & }
done
wait
cat >prometheus/prometheus.yml <<EOF
global: { scrape_interval: 10s }
scrape_configs:
  - job_name: gnmic
    static_configs: [ { targets: [ "clab-$NAME-gnmic:9804" ] } ]
EOF
cat >grafana/provisioning/datasources/prom.yaml <<EOF
apiVersion: 1
datasources:
  - { name: Prometheus, type: prometheus, uid: prom, access: proxy, url: "http://clab-$NAME-prometheus:9090", isDefault: true }
EOF
cat >grafana/provisioning/dashboards/lab.yaml <<'EOF'
apiVersion: 1
providers:
  - { name: lab, folder: Lab, type: file, options: { path: /var/lib/grafana/dashboards } }
EOF
cp "$NET_DIR/common/addons/telemetry/fabric-dashboard.json" grafana/dashboards/

cat >topo.clab.yml <<EOF
name: $NAME
mgmt:
  network: mgmt-$LAB
  ipv4-subnet: $prefix.0/24
topology:
  defaults:
    labels: { lab-addon-of: $LAB }
  nodes:
    gnmic:
      kind: linux
      image: ghcr.io/openconfig/gnmic:latest
      mgmt-ipv4: $prefix.241
      binds: [ "gnmic/gnmic.yaml:/app/gnmic.yaml:ro" ]
      cmd: "--config /app/gnmic.yaml subscribe"
    prometheus:
      kind: linux
      image: prom/prometheus:latest
      mgmt-ipv4: $prefix.242
      binds: [ "prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro" ]
      ports: [ "9090:9090" ]
    grafana:
      kind: linux
      image: grafana/grafana:latest
      mgmt-ipv4: $prefix.243
      binds:
        - grafana/provisioning:/etc/grafana/provisioning:ro
        - grafana/dashboards:/var/lib/grafana/dashboards:ro
      env: { GF_AUTH_ANONYMOUS_ENABLED: "true", GF_AUTH_ANONYMOUS_ORG_ROLE: "Admin", GF_AUTH_DISABLE_LOGIN_FORM: "true" }
      ports: [ "3000:3000" ]
EOF
containerlab deploy -t topo.clab.yml --reconfigure >deploy.log 2>&1 || { tail -20 deploy.log; die "telemetry deploy failed"; }
ip=$(hostname -I | awk '{print $1}')
echo "telemetry attached to $LAB: $(grep -c ':6030\|:50051' gnmic/gnmic.yaml) gNMI targets"
echo "  Grafana    http://$ip:3000   (dashboard Lab / Fabric telemetry, no login)"
echo "  Prometheus http://$ip:9090"
echo "  gnmic CLI  docker exec -it clab-$NAME-gnmic gnmic --config /app/gnmic.yaml get --path /system/state"
