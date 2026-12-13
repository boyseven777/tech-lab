#!/usr/bin/env python3
"""ztp-test.py <mac> - send a DHCP DISCOVER on eth0 (the mgmt network) as <mac>; print the offered IP and the
bootfile (option 67) - what an EOS switch in ZTP mode would fetch. Run inside a lab host (labhost has scapy)."""
import sys

from scapy.all import BOOTP, DHCP, IP, UDP, Ether, conf, mac2str, srp1  # type: ignore

mac = sys.argv[1]
conf.checkIPaddr = False
pkt = (Ether(src=mac, dst="ff:ff:ff:ff:ff:ff") / IP(src="0.0.0.0", dst="255.255.255.255") / UDP(sport=68, dport=67)
       / BOOTP(chaddr=mac2str(mac), xid=0x5a7e) / DHCP(options=[("message-type", "discover"), "end"]))
ans = srp1(pkt, iface="eth0", timeout=5, verbose=False)
if not ans:
    sys.exit("no DHCP offer")
opts = {o[0]: o[1] for o in ans[DHCP].options if isinstance(o, tuple)}
boot = opts.get("boot-file-name") or ans[BOOTP].file.rstrip(b"\0")
print(f"offer {ans[BOOTP].yiaddr} bootfile {boot.decode() if isinstance(boot, bytes) else boot}")
