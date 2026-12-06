#!/usr/bin/env bash
# Copy the ACL source (in git) to a runtime file owned by the broker user (uid 1883).
set -euo pipefail
cd "$(dirname "$0")/.."
sudo install -o 1883 -g 1883 -m 600 broker/config/acl broker/config/acl.installed
echo "broker/config/acl.installed updated"
