# P13 MQTT-Lock lab

Eclipse Mosquitto 2.1.4 (pinned by digest) + simulated sensors in Docker.
Stages are cumulative: baseline -> auth -> acl -> tls -> mtls -> limits.

## Run
    cd lab
    ./scripts/make_creds.sh        # creates secrets/credentials.txt (random device passwords)
    ./scripts/make_passwd.sh       # hashes them into broker/config/passwd
    ./scripts/install_acl.sh       # runtime copy of the ACL owned by the broker user
    ./scripts/make_certs.sh        # lab CA (key in secrets/) + broker certificate for 192.168.128.10
    ./scripts/make_client_certs.sh # one client certificate per account (CN = username), for mtls/limits
    cp .env.example .env           # set STAGE=baseline|auth|acl|tls|mtls|limits
    docker compose up -d --build

The broker port is bound to 192.168.128.10 (our lab Host-Only address);
change it in docker-compose.yml for a different network.

## Measure (from the repository root)
    python3 -m venv .venv && .venv/bin/pip install paho-mqtt==2.1.0 psutil
    .venv/bin/python lab/bench/measure.py --stage auth --run 1 --user bench --password <from secrets>

Output: results/results.csv (stage,run,latency_ms,cpu_percent,notes) and
results/raw/<stage>_run<N>.csv. The first 10 messages of a run are excluded from
latency_ms (warm-up, agreed with B); raw files keep all values. Conditions: results/setup.md.

## Secrets
secrets/, broker/config/passwd, broker/certs/ and .env are not in git.
Templates: secrets/credentials.txt.example, .env.example.

## TLS stages (tls, mtls, limits)
Set MQTT_PORT=8883 and MQTT_TLS=1 in .env (see .env.example). Plain 1883 is then closed.
For mtls and limits also set MQTT_CLIENT_CERTS=1; measure with --cert/--key from secrets/clients/bench.*
Measurement over TLS:
    .venv/bin/python lab/bench/measure.py --stage tls --run 1 --port 8883 --cafile lab/broker/certs/ca.crt --user bench --password <from secrets>

## limits stage
Broker limits are in broker/config/limits.conf (max_connections, max_packet_size, queues).
Mosquitto has no per-client message-rate limit, so a per-source byte-rate limit is applied
with iptables (DOCKER-USER chain, lab interface only):
    ./scripts/limits_firewall.sh on     # off to remove; rules do not survive a reboot
