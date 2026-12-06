#!/usr/bin/env bash
# limits stage: per-source rate limits for traffic from the lab network to the broker port.
# Mosquitto has no per-client message-rate limit, so this is done at the network layer.
# Only traffic arriving on the lab interface is limited (local measurement traffic is not).
set -euo pipefail
IF=${LAB_IF:-enp0s2}
RULES=(
  "-i $IF -p tcp --dport 8883 -m conntrack --ctstate NEW -m hashlimit --hashlimit-name mqtt-newconn --hashlimit-mode srcip --hashlimit-above 20/minute --hashlimit-burst 10 -j DROP"
  "-i $IF -p tcp --dport 8883 -m hashlimit --hashlimit-name mqtt-bytes --hashlimit-mode srcip --hashlimit-above 32kb/s --hashlimit-burst 64kb -j DROP"
)
case "${1:-}" in
  on)  for r in "${RULES[@]}"; do sudo iptables -C DOCKER-USER $r 2>/dev/null || sudo iptables -I DOCKER-USER $r; done ;;
  off) for r in "${RULES[@]}"; do while sudo iptables -C DOCKER-USER $r 2>/dev/null; do sudo iptables -D DOCKER-USER $r; done; done ;;
  *)   echo "usage: $0 on|off"; exit 1 ;;
esac
sudo iptables -L DOCKER-USER -v -n --line-numbers
