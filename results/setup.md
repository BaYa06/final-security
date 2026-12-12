# Measurement setup (identical for every stage)
- Broker VM: 4 vCPU, 3.8Gi RAM, Ubuntu 24.04.5, Mosquitto 2.1.4 in Docker
- Background load: 5 simulated sensors, 1 msg/s each, QoS 0, JSON ~110 bytes
- Probe: 10 msg/s, QoS 0, 60 s per run, JSON ~40 bytes, on its own topic
- Probe publisher and subscriber run on the broker VM and connect via 192.168.128.10
  (same clock, so no time sync needed); latency = receive time - send time
- Broker CPU: psutil cpu_percent of the mosquitto process, sampled every 1 s, averaged per run
- Runs: 3 per stage, 10 s pause between runs
- Script: lab/bench/measure.py (first 10 messages per run excluded from latency_ms, raw keeps all)

## Flood test with a compromised device (results/flood.csv, stages mtls and limits)
- Attacker on Kali uses the stolen certificate of sensor-05 and publishes to its own allowed topic
  at 2000 msg/s for 45 s (QoS 0, 100-byte payload); measure.py runs 30 s during the flood.
- "Delivered" = messages from sensor-05 received by a legitimate subscriber in 40 s (evidence/*_flood_*delivered.txt).
- limits run 1: iptables limit of 300 packets/s per source (ineffective: many MQTT messages per TCP packet).
- limits run 2: iptables limit of 32 kB/s per source (effective).
- The firewall limits only traffic arriving on the lab interface; normal measurements run on the broker host,
  so the latency/CPU of the limits stage does not include any firewall cost.

## Connect time (results/connect.csv)
- Script: `lab/bench/connect_time.py`, run on the broker host; target 192.168.128.10, port 1883 (baseline/auth/acl) or 8883 (tls/mtls/limits).
- Client `bench`: anonymous on baseline; password on auth/acl/tls; client certificate `bench.crt` on mtls/limits (CA `ca.crt` on all TLS stages).
- Per run: 5 warm-up connects (kept in raw, excluded from the mean) + N=50 measured connects, 0.2 s pause between them. Each connect is a new paho client (new TCP connection, new SSL context, full TLS handshake, no session resumption), then DISCONNECT.
- `connect_ms` = time.perf_counter() from the `client.connect()` call to `on_connect` (CONNACK received); includes TCP, TLS handshake and authentication. `connect.csv` holds the mean of the 50; `notes` holds `n`, `failed`, `warmup`, `p95_ms` and `sock_ms` (mean time until `connect()` returns = TCP + TLS handshake + CONNECT sent).
- Raw: `results/raw/connect_<stage>_run<N>.csv` with columns `i,warmup,sock_ms,connect_ms,rc`.
- 2026-12-06, order: limits, mtls, tls, acl, auth, baseline; before each stage `docker compose up -d --force-recreate` + 5 s wait; sensors running (5 sensors + valve). During limits runs the iptables rules were on; they match `-i enp0s2` only, the client ran on the broker host.
- paho-mqtt 2.1.0 (project .venv).

## Warm-up check for tls and mtls (2026-12-12)
- Checked the first 20 raw values of results/raw/tls_run{1,2,3}.csv and mtls_run{1,2,3}.csv.
- In all 6 runs the first 2 messages are faster (0.25-0.83 ms) and the 3rd is 0.30-1.22 ms; from the 4th message on, values are mostly 1.0-2.5 ms. No run shows a spike upwards at the start.
- All deviating values fall within the first 3 messages, so the agreed warm-up of 10 messages covers them; the rule is unchanged. The cause of the faster first messages was not investigated.
- flood.csv `delivered=` (scenario=compromised_device): number of sensor-05 messages received by a subscriber (operator, `mosquitto_sub -t sensors/sensor-05/telemetry`) during a 40 s window that covers the 30 s measure.py run; counted with `wc -l`. Evidence: evidence/2026-12-06_{mtls_flood,limits_flood,limits_flood_bytes}_delivered.txt and the matching screenshots. `fw=` names the iptables rule that was active (pkts300 = 300 packets/s per source, bytes32kb = 32 kB/s per source).
