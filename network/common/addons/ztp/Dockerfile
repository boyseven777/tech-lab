# labztp - DHCP (dnsmasq) + HTTP file server for the ztp add-on, on top of labhost (python3, scapy, curl)
FROM labhost:latest
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends dnsmasq && rm -rf /var/lib/apt/lists/*
CMD ["sleep", "infinity"]
