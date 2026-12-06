#!/usr/bin/env bash
# Hash secrets/credentials.txt into broker/config/passwd with mosquitto_passwd from the broker image.
set -euo pipefail
cd "$(dirname "$0")/.."
IMAGE=$(awk '/image: eclipse-mosquitto/{print $2}' docker-compose.yml)
sudo rm -f broker/config/passwd
cp secrets/credentials.txt broker/config/passwd
docker run --rm -v "$PWD/broker/config:/cfg" "$IMAGE" mosquitto_passwd -U /cfg/passwd
sudo chown 1883:1883 broker/config/passwd   # mosquitto runs as uid 1883 in the container
sudo chmod 600 broker/config/passwd
echo "broker/config/passwd updated"
