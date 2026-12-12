# Report sections by A (draft for docs/report.md)

Author: A. Sections 3, 4, 5.1–5.6, 6.1, 6.2. Numbers checked against results/*.csv, results/setup.md and evidence/ on 2026-12-12.
Table and figure numbers are local to this file (Fig. 1, Tables 1–2); B renumbers them when merging.
AI assistance: the paragraph marked [DRAFT AI] was drafted by A's AI; the other text is A's, with factual corrections suggested by the AI and accepted by A (see AI_USE.md).

---

## 3 Lab architecture

The lab runs on one Apple Silicon Mac (arm64) under UTM 4.7.5 and consists of two virtual machines (Fig. 1). VM1, "mqtt-broker", runs Ubuntu 24.04.5 LTS with Docker Engine and Docker Compose. During the measurements on 6 December these were Docker 29.10.1 and Compose 5.8.1 (results/versions.md). VM2 runs Kali Linux 2025 (arm64) and plays the attacker. Three networks connect the components. The host-only network 192.168.128.0/24 is the lab network (broker .10, Kali .20, Mac .1), and every attack was run over it. A shared NAT network, 192.168.64.0/24, carries only apt and SSH traffic. Inside VM1, the Docker network p13_lab (172.28.0.0/24) links the mosquitto container (172.28.0.2) and the sensors container (172.28.0.10).

The broker is Eclipse Mosquitto 2.1.4. Its image is pinned by digest, so every rebuild runs the same binary. The broker port is published only on 192.168.128.10. It is 1883 for the baseline, auth and acl stages and 8883 for tls, mtls and limits. The sensors container (Python 3.12, paho-mqtt 2.1.0) runs five simulated sensors, sensor-01 to sensor-05. Each sensor publishes one message per second to `sensors/<id>/telemetry`. The container also runs an actuator, valve-01, which subscribes to `actuators/valve-01/cmd` and publishes a retained state to `actuators/valve-01/state`. With the valve, a successful attack has a visible (simulated) physical effect and not only a data effect. Besides the devices, the broker knows three more accounts: controller (the only account allowed to command the valve), operator (a human, read-only account) and bench (the measurement client).

Hardening is applied in six cumulative stages: baseline → auth → acl → tls → mtls → limits. Each stage has exactly one broker configuration (`lab/broker/config/<stage>.conf`), selected by the STAGE variable in `lab/.env`. All accounts are synthetic. Devices have random passwords, and the operator account was deliberately given a weak password so that password guessing could be tested. The whole lab can be rebuilt from `lab/README.md`: run make_creds, make_passwd, install_acl, make_certs and make_client_certs, write `.env`, then start Compose. Secrets are not stored in git, only `*.example` templates. On 12 December the lab was rebuilt from the README on a clean machine. All nine stage checks passed after one gap was fixed: make_creds.sh did not create the controller account (evidence/2026-12-12_clean_machine_test.txt).

![Lab architecture](fig_lab_architecture.png)

Figure 1. Lab architecture.

## 4 Attack reproduction

### 4.1 Threat model and scope

The primary attacker sits on the lab network (Kali, 192.168.128.20). We assume it can observe traffic on that network and open connections to the broker. A second scenario models a compromised device: the attacker holds the genuine certificate and private key of sensor-05. The scope was approved on 6 December. The only target was 192.168.128.10. Floods were capped at 2000 msg/s and 60 s, and password guessing at 10 attempts/s and 1000 words. Only synthetic accounts were used. Denial of service by exhausting connections from Kali was out of scope.

### 4.2 Attacks

Table 1 lists the attacks, the stage each was run against, what was observed and the supporting evidence in evidence/.

| # | Attack | Stage | Observed result | Evidence |
|---|---|---|---|---|
| A1 | Anonymous read incl. `$SYS` | baseline | All topics readable without credentials; `$SYS` reveals version 2.1.4 | 2026-12-06_baseline_kali_anon_sub_sys_valve.png |
| A2 | Command to actuator | baseline | OPEN from an outsider executed by valve-01 | baseline_kali_anon_sub_valve_open.png, baseline_valve_open_log.png, baseline_wireshark_valve_open.png |
| A3 | Telemetry spoofing | baseline | Forged reading (99.9) from an anonymous client accepted and delivered to a subscriber (re-run on the rebuilt broker, 12 Dec) | 2026-12-12_baseline_spoof_accepted.txt, .png |
| A4 | Traffic interception | baseline, auth | MQTT in plaintext; CONNECT without credentials (flags 0x02); on auth the password is visible | baseline_wireshark_connect_no_auth.png, auth_wireshark_password_plaintext.png |
| A5 | Password guessing | auth, acl | Operator password found after 26 attempts: 11.8 s (auth), 14.6 s (acl) | auth_bruteforce_found_and_misuse.png, acl_bruteforce_still_works.txt, auth_connect_timing.txt |
| A6 | Flood from external client | baseline | 100–2000 msg/s: broker CPU 1.26 → 4.71 %, mean probe latency ≤ 1.44 ms, no probe message lost | results/flood.csv, baseline_flood_*.png |
| A7 | Stolen password | tls | Valid password reads sensor topics | 2026-12-06_tls_stolen_password_still_reads.txt |
| A8 | Flood by compromised device | mtls | sensor-05 certificate accepted; client sent 90,007 msgs in 45 s; subscriber received 72,727 in 40 s; CPU 8.71 % | mtls_flood_kali_2000.png, mtls_flood_broker_delivered.png, flood.csv |
| A9 | Oversized packet | limits | 2000-byte PUBLISH sent | limits_big_packet_kali.png, limits_big_packet_broker_oversize.png |
| A10 | Many connections | limits | 25 new connections opened from the broker host | limits_max_connections_refused.png |

Table 1. Reproduced attacks.

In the baseline, an anonymous client on Kali read all telemetry and the `$SYS` tree and sent OPEN to the valve, which executed it (A1, A2). Wireshark shows CONNECT packets with flags 0x02 (clean session only, no username or password fields). After authentication was added, the password appears in plaintext in CONNECT (A4).

> **[DRAFT AI 2026-12-12 — A проверяет и переписывает своими словами]**

A forged reading published by an anonymous client was delivered to a subscriber between two genuine readings of sensor-01 (A3). Password guessing (A5) requires the auth stage, because the baseline accepts any client. bruteforce.py tried a top-1000 wordlist at no more than 10 attempts per second. The operator password is word 26 of the list, so it was found after 26 attempts: in 11.8 s at the auth stage and in 14.6 s at the acl stage. Each failed login is refused with a CONNACK about 10–17 ms after CONNECT, and repeated failures are not slowed down. The external flood (A6) from Kali at 100, 500, 1000 and 2000 msg/s, one run per rate, raised broker CPU from 1.26 % to 4.71 %. The mean probe latency stayed at or below 1.44 ms, and no probe message was lost.

A7 and A8 test what remains open after the later stages. At the tls stage a stolen operator password still reads the sensor topics. At the mtls stage the genuine sensor-05 certificate is accepted, so a 2000 msg/s flood on that sensor's own topic gets through: the flood client sent 90,007 messages in 45 s, a subscriber received 72,727 in a 40 s window, and broker CPU reached 8.71 %. Two counts need care here. The sent count of flood.py is the number of messages the client queued, not the number delivered, and all delivered counts were taken at a subscriber. A9 and A10 test the limits stage itself and are reported in Section 5.5.

Of the attack classes in MQTTset, bruteforce corresponds to A5, and flood/DoS to A6 and A8. Malformed packets and SlowITe were not reproduced.

## 5 Countermeasure design

Each stage adds one layer on top of the previous one. For each stage, we list what is enabled, which attacks from Table 1 it closes, and what remains open. What remains open motivates the next stage.

### 5.1 Authentication (auth.conf)

Anonymous access is disabled (`allow_anonymous false`), and clients authenticate against a `password_file`. Passwords are stored as PBKDF2-SHA512 hashes with 20,000 iterations (Mosquitto `$7$` format). This closes A1: anonymous clients are refused. It does not protect credentials in transit, because CONNECT, including the password, is still plaintext (A4). The broker also does not slow down repeated failed logins (A5). Finally, any authenticated client can still publish to any topic, so A2 and A3 stay open for every client that has logged in.

### 5.2 Access control (acl)

The ACL applies least privilege. The pattern rule `pattern write sensors/%u/telemetry` lets each sensor write only its own telemetry topic. valve-01 may read its command topic and write its state topic. Only controller may write commands. operator is read-only, and bench is confined to `bench/probe/#`. No client may read `$SYS`. This closes A2: a CLOSE command published by operator did not reach the valve. It also closes A3 and the `$SYS` disclosure from A1. With QoS 0, a denied publish is dropped silently. The client receives no error, so the denial is visible only in the broker log or by its absence at a subscriber. The ACL does not address A4 or A5.

### 5.3 Transport encryption (tls.conf)

The broker uses a certificate issued by our own CA. Its SAN covers IP:192.168.128.10 and DNS:mosquitto. Only port 8883 is open, and the minimum version is TLS 1.2. In practice the handshake negotiated TLS 1.3 with TLS_AES_256_GCM_SHA384. This closes A4: captures contain no MQTT layer, and the operator's password string occurs 0 times, compared with 3 times in the auth capture. Clients verify the broker certificate against our CA: a client that does not trust our CA aborts the handshake with alert 48 (unknown CA), and openssl verify returns code 19 against the public CA store and 0 against our CA. A broker without a certificate from our CA would therefore be rejected by our clients; a fake broker was not run. A password alone still grants access (A7), so guessing is expected to work as well. Guessing was not run against this stage.

### 5.4 Mutual TLS (mtls.conf)

With `require_certificate true` and `use_identity_as_username true`, client identity is the certificate CN, and passwords are no longer used. A client presenting only a password is rejected ("peer did not return a certificate"), which closes A7. A self-signed certificate with CN=operator is rejected ("certificate verify failed"). Password guessing (A5) no longer applies. What remains is a compromised device: a genuine, stolen certificate is accepted, and its owner can flood its own topic (A8).

### 5.5 Resource limits (limits.conf, scripts/limits_firewall.sh)

The broker sets `max_connections 20`, `max_packet_size 1024`, `max_queued_messages 100`, `max_inflight_messages 20` and `max_keepalive 60`. Mosquitto has no per-client message rate limit, so rate limiting is done with iptables. The rules live in the DOCKER-USER chain on enp0s2 and apply to tcp/8883, per source address. They allow 32 kB/s (burst 64 kB) and at most 20 new connections per minute (burst 10). The rules do not persist across reboots.

The first rule limited packets to 300 per second, and it was ineffective: it dropped only 355 packets (about 88 kB) during the run, consistent with many MQTT messages sharing one TCP segment, and the subscriber still received 79,740 messages. A byte-based rule reduced delivered messages to 8,295, about 9× fewer than the 72,727 delivered at the mtls stage. Broker CPU fell from 8.71 % to 0.52 %. A 2000-byte PUBLISH exceeds `max_packet_size`, and the broker closes the connection (A9). Of 25 new connections, 14 were accepted, because 6 of the 20 slots were held by lab clients (A10). Mosquitto does not log these refusals. What remains is that a compromised device can still publish up to 32 kB/s, though only to its own topic.

### 5.6 Attack × countermeasure summary

| Attack | auth | acl | tls | mtls | limits |
|---|---|---|---|---|---|
| A1 anonymous access | ✓ | ✓ | ✓ | ✓ | ✓ |
| A2 command to actuator | ✗ | ✓ | ✓ | ✓ | ✓ |
| A3 telemetry spoofing | ✗ | ✓ | ✓ | ✓ | ✓ |
| A4 interception | ✗ | ✗ | ✓ | ✓ | ✓ |
| A5 password guessing | ✗ | ✗ | n/t | ✓ | ✓ |
| A7 stolen password | ✗ | ~ (victim's rights only) | ✗ | ✓ | ✓ |
| A8 flood by own device | ✗ | ✗ | ✗ | ✗ | ~ (≈ 9× less) |

Table 2. Attack outcome per stage: ✓ blocked, ✗ succeeds, ~ partially mitigated, n/t not tested. The stages are cumulative, so a ✓ carries over to the stages after it. A8 was run only at mtls and limits; the ✗ for earlier stages is inferred from A6 and the absence of any rate control.

## 6 Evaluation

### 6.1 Setup and methodology

All measurement parameters are recorded in `results/setup.md`.

**Latency and CPU.** `lab/bench/measure.py` runs on the broker host, so sending and receiving use the same clock. The bench client publishes 10 msg/s at QoS 0 for 60 s to `bench/probe/<uuid>` and receives each message back. The CPU usage of the mosquitto process is sampled once per second with psutil. The five sensors and the valve keep running during every measurement, so the broker is under its normal background load. Each stage is measured in 3 runs.

**Warm-up.** The first 10 messages of each run are excluded from `latency_ms`. This rule was agreed with B before any measurement was taken, and the raw files keep all messages. At tls and mtls the first 2–3 messages of each run were faster than the rest; no run showed higher latency at the start. Excluding them can only raise the reported means slightly, so the exclusion does not make the hardened stages look faster, and the rule was not changed.

**Connection time.** `lab/bench/connect_time.py` also runs on the broker host. It performs 5 warm-up and 50 measured connections per run, with a 0.2 s pause between them, in 3 runs per stage. Every connection uses a new client, so each one pays for a new TCP connection and a full TLS handshake without session resumption. `connect_ms` is the time from `connect()` to CONNACK. `sock_ms` is the time until `connect()` returns, i.e. TCP, the TLS handshake and sending CONNECT. The iptables rules of the limits stage apply only to enp0s2, so they did not affect these local measurements.

**Flood.** `flood.py` runs from Kali. In the baseline, each rate was run once. The compromised-device scenario (2000 msg/s for 45 s) was run at mtls and limits. `sent` counts messages queued by the client, not messages delivered. `delivered` counts the sensor-05 messages received by a subscriber during a 40 s window.

**Statistics.** Results are reported as mean ± sample standard deviation (ddof = 1) over the 3 runs.

### 6.2 Attack success before and after countermeasures

Table 2 gives the outcome of every attack at every stage. Below, each stage is summarised by what was actually observed.

- **baseline:** every topic, including `$SYS`, was readable without credentials, a forged reading was delivered to subscribers, traffic was plaintext, and the valve executed a command from an outsider (A1–A4).
- **auth:** anonymous clients were refused. The password, however, travelled in plaintext, and the weak operator password was recovered in 11.8 s (A4, A5).
- **acl:** foreign commands and spoofed telemetry no longer reached their topics (A2, A3). The weak password could still be recovered (14.6 s) but gave only the operator's read rights.
- **tls:** captures contained no plaintext MQTT, and a client without our CA refused to connect. A stolen password still allowed reading sensor topics (A7). Guessing was not run at this stage.
- **mtls:** a password without a certificate and a forged certificate were both rejected. A stolen device certificate was accepted, and its owner flooded its own topic (A8).
- **limits:** the compromised device's flood was reduced about 9× (72,727 → 8,295 delivered messages), and broker CPU fell from 8.71 % to 0.52 %. The oversized packet and the excess connections were refused (A9, A10).

Of the attacks we reproduced, only the flood from a device whose genuine certificate was stolen remains partly open after all six stages. Its impact is bounded by the per-source byte limit and by the ACL, which restricts the device to its own topic. The same device could also publish false readings on its own topic; this was not tested separately.

## Appendix B — Student A part

*Student A.* The AI guided me step by step through installing Ubuntu and Kali in UTM and configuring the host-only network with static IPs. It wrote the lab code (`docker-compose.yml`, the broker configurations for all six stages, `sensor.py`, the credential, ACL and certificate scripts, and `limits_firewall.sh`) and the measurement and attack tools (`measure.py`, `recompute_warmup.py`, `connect_time.py`, and `flood.py` and `bruteforce.py` with the scope limits built in); it also found and fixed its own bug in `measure.py`, which had overwritten the raw baseline data. It drafted the scope statement, whose addresses and limits I checked and sent myself, gave the commands for the attacks and for collecting evidence, and helped me analyse the packet captures and broker logs. On 12 December it helped me rebuild the broker from the README, which exposed a flaw in `make_creds.sh` affecting the controller account, repeated the spoofing test, cross-checked B's text and slides against the data, drew Figure 1, compiled the facts for my sections and drafted the text of Sections 3, 4.1, 4.2 (continuation), 5.1–5.6, 6.1 and 6.2. I ran every command myself on my own VMs, checked each result (command output, logs, screenshots, file hashes), checked the drafted sections against `results/` and `evidence/` and edited them, and chose the titles of slides 6 and 7 myself; all numbers come from my own runs.
