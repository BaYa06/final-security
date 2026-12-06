#!/usr/bin/env bash
# One client certificate per lab account (CN = username), signed by the lab CA.
set -euo pipefail
cd "$(dirname "$0")/.."
C=broker/certs; S=secrets; O=$S/clients
mkdir -p "$O"
for u in $(cut -d: -f1 "$S/credentials.txt"); do
  if [ -f "$O/$u.crt" ]; then echo "skip $u (exists)"; continue; fi
  openssl req -newkey rsa:2048 -nodes -sha256 -keyout "$O/$u.key" -out "$O/$u.csr" -subj "/CN=$u" 2>/dev/null
  printf 'extendedKeyUsage=clientAuth\n' > "$O/$u.ext"
  openssl x509 -req -in "$O/$u.csr" -CA "$C/ca.crt" -CAkey "$S/ca.key" -CAcreateserial \
    -days 365 -sha256 -extfile "$O/$u.ext" -out "$O/$u.crt" 2>/dev/null
  rm -f "$O/$u.csr" "$O/$u.ext"
  chmod 600 "$O/$u.key"
  echo "issued $u"
done
rm -f "$C/ca.srl"
openssl verify -CAfile "$C/ca.crt" "$O"/*.crt
