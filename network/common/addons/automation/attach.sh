#!/usr/bin/env bash
# automation add-on: labauto (Ansible + pybatfish), Batfish, SuzieQ on the running lab's mgmt network.
# Called by `lab attach automation` (cwd = ~/clab-runs/addon-automation, env LAB, NET_DIR).
set -euo pipefail
source "$NET_DIR/common/lib.sh"
RUN="$RUNS_DIR/$LAB"; NAME="addon-automation-$LAB"; A="$NET_DIR/common/addons/automation"
prefix=$(grep -m1 -oE 'ipv4-subnet: *[0-9.]+' "$RUN/topo.clab.yml" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+')
docker image inspect labauto:latest >/dev/null 2>&1 || docker build -q -t labauto:latest "$A" >/dev/null
mkdir -p work/snapshot/configs suzieq
cp -r "$A/playbooks" "$A/batfish-questions.py" work/

# Ansible inventory: containerlab writes one per lab; add credentials + connection plugins per vendor
python3 "$A/make-inventories.py" "$RUN/clab-$LAB/ansible-inventory.yml" work/inventory.yml suzieq/inventory.yml

# Batfish snapshot = live running configs (EOS and NX-OS parse; Cumulus NVUE YAML is not a Batfish format)
for n in $(lab_nodes "$LAB"); do
  case "$(node_kind "$n")" in
    arista_ceos|cisco_n9kv) export_config "$n" >"work/snapshot/configs/$n.cfg" 2>/dev/null || true ;;
  esac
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
    labauto: { kind: linux, image: "labauto:latest", mgmt-ipv4: $prefix.245, binds: [ "work:/work" ] }
    batfish: { kind: linux, image: "batfish/allinone:latest", mgmt-ipv4: $prefix.246, ports: [ "8888:8888" ] }
    suzieq:
      kind: linux
      image: "netenglabs/suzieq:latest"
      mgmt-ipv4: $prefix.247
      binds: [ "suzieq/inventory.yml:/home/suzieq/inventory.yml:ro", "suzieq/run.sh:/home/suzieq/run.sh:ro" ]
      entrypoint: "/bin/sh"
      cmd: "/home/suzieq/run.sh"
      ports: [ "8501:8501" ]
TOPO
cat >suzieq/run.sh <<'RUNSH'
#!/bin/sh
sq-poller -I /home/suzieq/inventory.yml >/tmp/poller.log 2>&1 &
suzieq-gui >/tmp/gui.log 2>&1 &
exec sleep infinity
RUNSH
chmod +x suzieq/run.sh
containerlab deploy -t topo.clab.yml --reconfigure >deploy.log 2>&1 || { tail -20 deploy.log; die "automation deploy failed"; }
ip=$(hostname -I | awk '{print $1}')
echo "automation attached to $LAB"
echo "  Ansible : docker exec -it clab-$NAME-labauto ansible-playbook -i inventory.yml playbooks/show-bgp.yml"
echo "  Batfish : docker exec -it clab-$NAME-labauto python batfish-questions.py   (Jupyter http://$ip:8888)"
echo "  SuzieQ  : http://$ip:8501   or  docker exec -it clab-$NAME-suzieq suzieq-cli"
