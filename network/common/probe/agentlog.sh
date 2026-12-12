#!/usr/bin/env bash
# agentlog.sh <container> [agent] — show the tail of the previous (crashed) run of an EOS agent, minus counter noise
C=$1 A=${2:-ConfigAgent}
docker exec "$C" bash -c "f=\$(ls -t /var/log/agents/$A-* | sed -n 2p); echo \"== \$f\"; grep -v countOf \"\$f\" | tail -40; ls /var/core 2>/dev/null | tail -3"
