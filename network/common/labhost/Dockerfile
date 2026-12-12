# labhost — lightweight Linux end host for the leaf-spine labs
# Roles: server/GPU-node stand-in, traffic generator, multicast sender/receiver,
# firewall (nftables) for service insertion, IPsec DCI encryptor (strongSwan).
FROM debian:12-slim

ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      iproute2 iputils-ping iputils-arping iputils-tracepath traceroute mtr-tiny \
      ethtool tcpdump tshark lldpd ifupdown bridge-utils vlan \
      iperf iperf3 netcat-openbsd socat curl ca-certificates \
      smcroute nftables conntrack strongswan-swanctl charon-systemd \
      python3 python3-scapy jq procps less vim-tiny \
    && rm -rf /var/lib/apt/lists/*

COPY bin/ /usr/local/bin/
RUN chmod +x /usr/local/bin/*

# lldpd so switches see the host in `show lldp neighbors`
CMD ["/bin/sh", "-c", "lldpd -c -I 'eth[1-9]*,bond*' >/dev/null 2>&1; exec sleep infinity"]
