#!/usr/bin/env python3
"""make-inventories.py <clab-ansible-inventory.yml> <ansible-out.yml> <suzieq-out.yml>

Turn the inventory containerlab writes for a lab into (1) an Ansible inventory with per-vendor connection
settings and lab credentials, and (2) a SuzieQ inventory (SSH over the lab's mgmt network)."""
import sys

import yaml

src, ansible_out, sq_out = sys.argv[1:4]
groups = yaml.safe_load(open(src))["all"]["children"]
VENDOR = {
    "arista_ceos": dict(vars={"ansible_network_os": "arista.eos.eos", "ansible_connection": "ansible.netcommon.network_cli",
                              "ansible_user": "admin", "ansible_password": "admin",
                              "ansible_become": True, "ansible_become_method": "enable"},
                        sq=("eos", "admin", "admin")),
    "cisco_n9kv": dict(vars={"ansible_network_os": "cisco.nxos.nxos", "ansible_connection": "ansible.netcommon.network_cli",
                             "ansible_user": "admin", "ansible_password": "admin"},
                       sq=("nxos", "admin", "admin")),
    "nvidia_cumulusvx": dict(vars={"ansible_connection": "ssh", "ansible_user": "cumulus", "ansible_password": "Clab123!"},
                             sq=("cumulus", "cumulus", "Clab123!")),
}
inv = {"all": {"children": {}}}
hosts = []
for g, body in groups.items():
    if g not in VENDOR:
        continue
    members = body.get("hosts") or {}
    inv["all"]["children"][g] = {"vars": VENDOR[g]["vars"], "hosts": members}
    devtype, user, pw = VENDOR[g]["sq"]
    hosts += [{"url": f"ssh://{user}:{pw}@{h['ansible_host']}", "devtype": devtype} for h in members.values()]
yaml.safe_dump(inv, open(ansible_out, "w"), sort_keys=False)
yaml.safe_dump({"sources": [{"name": "lab", "hosts": hosts}],
                "devices": [{"name": "lab-dev", "ignore-known-hosts": True}],
                "namespaces": [{"name": "lab", "source": "lab", "device": "lab-dev"}]},
               open(sq_out, "w"), sort_keys=False)
print(f"inventories: {sum(len(v['hosts']) for v in inv['all']['children'].values())} switches")
