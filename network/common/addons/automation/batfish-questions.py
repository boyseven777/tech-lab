#!/usr/bin/env python3
"""Offline validation of a lab's live configs with Batfish (run inside labauto: python /work/batfish-questions.py)."""
from pybatfish.client.session import Session
bf = Session(host="batfish")
bf.set_network("lab")
bf.init_snapshot("/work/snapshot", name="live", overwrite=True)
for title, q in [
    ("Parse status (unrecognised lines)", bf.q.fileParseStatus()),
    ("Undefined references", bf.q.undefinedReferences()),
    ("BGP session compatibility", bf.q.bgpSessionCompatibility()),
    ("BGP session status", bf.q.bgpSessionStatus()),
    # anycast gateways are expected here; N9Kv mgmt0 10.0.0.15 is vrnetlab's internal NAT address on every N9Kv
    ("Duplicate IP addresses", bf.q.ipOwners(duplicatesOnly=True)),
]:
    print(f"\n=== {title}"); print(q.answer().frame().to_string(max_rows=40))
