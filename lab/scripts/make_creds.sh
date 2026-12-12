#!/usr/bin/env bash
# Synthetic lab accounts: random passwords for devices,
# one deliberately weak human account ("operator") for the brute-force test.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f secrets/credentials.txt ]; then
  echo "secrets/credentials.txt already exists, not overwriting"; exit 1
fi
mkdir -p secrets
umask 077
for u in sensor-01 sensor-02 sensor-03 sensor-04 sensor-05 valve-01 controller bench; do
  echo "$u:$(openssl rand -hex 16)" >> secrets/credentials.txt
done
echo "operator:sunshine" >> secrets/credentials.txt
echo "created secrets/credentials.txt ($(wc -l < secrets/credentials.txt) accounts)"
