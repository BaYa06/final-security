#!/usr/bin/env bash
# Lab PKI: own CA (key stays in secrets/) + broker certificate for 192.168.128.10 / "mosquitto".
set -euo pipefail
cd "$(dirname "$0")/.."
C=broker/certs; S=secrets
mkdir -p "$C" "$S"
if [ -f "$S/ca.key" ]; then echo "$S/ca.key already exists, not overwriting"; exit 1; fi

# 1) CA: self-signed, used only to sign lab certificates
openssl req -x509 -newkey rsa:2048 -nodes -sha256 -days 365 \
  -keyout "$S/ca.key" -out "$C/ca.crt" -subj "/CN=P13 Lab CA"
chmod 600 "$S/ca.key"

# 2) broker key + certificate request, signed by the CA
openssl req -newkey rsa:2048 -nodes -sha256 \
  -keyout "$C/server.key" -out "$C/server.csr" -subj "/CN=mqtt-broker"
printf 'subjectAltName=IP:192.168.128.10,DNS:mosquitto\nextendedKeyUsage=serverAuth\n' > "$C/server.ext"
openssl x509 -req -in "$C/server.csr" -CA "$C/ca.crt" -CAkey "$S/ca.key" -CAcreateserial \
  -days 365 -sha256 -extfile "$C/server.ext" -out "$C/server.crt"
rm -f "$C/server.csr" "$C/server.ext" "$C/ca.srl"

# broker key readable only by the broker user (uid 1883)
sudo chown 1883:1883 "$C/server.key" && sudo chmod 600 "$C/server.key"
chmod 644 "$C/ca.crt" "$C/server.crt"
openssl verify -CAfile "$C/ca.crt" "$C/server.crt"
openssl x509 -in "$C/server.crt" -noout -subject -ext subjectAltName -enddate
