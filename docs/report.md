<!--
Сборка отчёта (B). Из этого файла собирается PDF: .venv/bin/python docs/build_pdf.py
Правила:
- Блоки "> **[DRAFT AI ...]**" — черновики ИИ: B проверяет каждое предложение и снимает пометку только после этого.
- Блоки "> **TODO ...**" — ещё не написано. Правила работы с ИИ — только CLAUDE.md (числа только из results/*).
- Перед сдачей в файле не должно остаться ни одного "TODO" и "DRAFT" (build_pdf.py --final проверяет это).
- Числа только из results/* ; у каждого числа в разделах 8–9 должен быть источник.
-->

<div class="title-page" markdown="1">

# MQTT-Lock: Securing an IoT Broker

**Mini-project P13 — Cyber Attacks and Defences**

**Team MQTT**

Alina Ashirova (ID 240141033) · Baiirbek Kholikov (ID 240141011)

Group COMCEH24

Repository: https://github.com/BaYa06/final-security (submitted version: tag `submission`)

</div>

## Abstract

MQTT brokers connect IoT devices; a broker with anonymous, plain-text access exposes all of them. We built a Docker lab with an Eclipse Mosquitto broker, reproduced attacks on it, and hardened it in five cumulative stages: authentication, access control lists, TLS, mutual TLS and resource limits. For each stage we recorded which attacks still succeed and measured message latency, broker CPU and connection time over three runs. Authentication and access control blocked anonymous access, spoofed data and unauthorised commands without measurable latency cost; TLS added about 0.35 ms per message and raised connection time from 1.5 ms to about 53 ms; mutual TLS stopped access with stolen passwords; a byte-rate limit reduced a flood from a compromised device about ninefold. As an offline detection layer, XGBoost trained on MQTTset reached 0.9234 multiclass accuracy, but 69.59% of the official test rows also occur in training, which limits what such scores show.

## 1 Introduction

MQTT is a lightweight publish/subscribe protocol used to connect IoT devices. Devices do not talk to each other
directly: every message passes through a broker, which accepts connections, checks who may publish or subscribe
to which topic, and forwards messages. The broker is therefore a single point of trust for the whole installation:
a client that can connect to it may read every sensor value and send commands to every actuator that the broker
lets it reach.

A broker that is run with an open configuration offers no such protection. In our lab, an Eclipse Mosquitto broker
configured with anonymous access and a plain-text listener let an outside client read all topics, read the broker's
`$SYS` status topics and send an `OPEN` command to a simulated valve, which executed it (Section 4). The public
MQTTset dataset [1], which is widely used to train intrusion detectors for MQTT, was itself recorded on a broker with
authentication disabled and without encryption. Two lines of defence are discussed in the literature: hardening the
broker itself, and detecting attacks from network traffic with machine learning (ML) [2], [3].

This project combines both. We reproduce attacks on a Mosquitto broker in Docker, add countermeasures in cumulative
stages (authentication, access control lists, TLS, mutual TLS and resource limits), and measure for each stage which
attacks still succeed and what the protection costs. In addition, we train ML classifiers on MQTTset as an offline
detection layer and check how much the official train/test split overlaps. We address three research questions:

- **RQ1.** Which of the reproduced attacks does each cumulative hardening stage stop?
- **RQ2.** What does each stage cost in message latency, broker CPU and connection set-up time?
- **RQ3.** How well do standard classifiers detect MQTT attacks on MQTTset, and how does the overlap between the
  official training and test files affect the reported scores?

Our contributions are: (i) a reproducible Docker lab with six broker configurations and the scripts used for attacks
and measurements; (ii) evidence (captures, logs, screenshots) of each attack before and after each countermeasure;
(iii) latency, CPU and connect-time measurements over three runs per stage; and (iv) an ML evaluation on MQTTset with
three test sets that separate rows seen in training and rows with conflicting labels.

## 2 Related work

**The MQTTset dataset.** Vaccari et al. [1] built MQTTset to provide MQTT traffic for training detectors. Their
testbed used an Eclipse Mosquitto broker (v1.6.2) with eight simulated sensors in two rooms; the broker ran MQTT 3.1.1
without authentication and in plain text, which the authors note as a limitation. Five attacks were added to the
legitimate traffic: flooding denial of service, MQTT publish flood, SlowITe, malformed data and brute-force
authentication. Each packet is described by 33 TCP and MQTT features, from which addresses, ports, timestamps and
credentials were removed. On a random 70/30 split, the authors report accuracies above 0.94 for six classifiers,
with random forest best at 0.9943 (Table 5 of [1]); they also note that flood, malformed and SlowITe traffic is poorly
recognised and that the high accuracy is driven by the large share of legitimate traffic. After balancing the
classes by copying attack records, random-forest accuracy fell to 0.9160 (Table 12 of [1]). Encrypted (TLS) traffic
is listed as future work.

**ML-based detection on MQTTset.** Alotaibi et al. [2] propose a distributed detection framework built on H2O and
compare H2O random forest, gradient boosting, XGBoost and deep-learning models on the six MQTTset classes. XGBoost
performs best, with a mean per-class error of 25.3% on the validation set (Table 3 of [2]). The paper reports
training and validation scores only, and although it discusses real-time detection, it does not report detection
time. Negesse et al. [3] compare RNN, LSTM and MLP models on a two-class subset of MQTTset (legitimate traffic versus
flooding DoS only). Their LSTM classifies 99.52% of the hold-out examples correctly (Table 5 of [3]); the authors
note that the models were not tested on a running broker.

**Positioning of this work.** The three studies evaluate detection offline on MQTTset, and none of them measures
protections on the broker. Their scores are also not directly comparable with ours: [2] reports validation error
rather than test accuracy, and [3] solves a two-class problem with one attack type, whereas our binary task covers
all five attacks. Neither [2] nor [3] reports a check for identical rows in the training and test data. Our work
differs in two ways: we harden a real broker step by step and measure both the attacks that each step stops and its
performance cost, and we evaluate the ML layer on the official MQTTset split with an explicit check for rows shared
between training and test files.

## 3 Lab architecture

The lab runs on one Apple Silicon Mac (arm64) under UTM 4.7.5 and consists of two virtual machines (Fig. 1). VM1, "mqtt-broker", runs Ubuntu 24.04.5 LTS with Docker Engine and Docker Compose. During the measurements on 6 December these were Docker 29.10.1 and Compose 5.8.1 (results/versions.md). VM2 runs Kali Linux 2025 (arm64) and plays the attacker. Three networks connect the components. The host-only network 192.168.128.0/24 is the lab network (broker .10, Kali .20, Mac .1), and every attack was run over it. A shared NAT network, 192.168.64.0/24, carries only apt and SSH traffic. Inside VM1, the Docker network p13_lab (172.28.0.0/24) links the mosquitto container (172.28.0.2) and the sensors container (172.28.0.10).

The broker is Eclipse Mosquitto 2.1.4. Its image is pinned by digest, so every rebuild runs the same binary. The broker port is published only on 192.168.128.10. It is 1883 for the baseline, auth and acl stages and 8883 for tls, mtls and limits. The sensors container (Python 3.12, paho-mqtt 2.1.0) runs five simulated sensors, sensor-01 to sensor-05. Each sensor publishes one message per second to `sensors/<id>/telemetry`. The container also runs an actuator, valve-01, which subscribes to `actuators/valve-01/cmd` and publishes a retained state to `actuators/valve-01/state`. With the valve, a successful attack has a visible (simulated) physical effect and not only a data effect. Besides the devices, the broker knows three more accounts: controller (the only account allowed to command the valve), operator (a human, read-only account) and bench (the measurement client).

Hardening is applied in six cumulative stages: baseline → auth → acl → tls → mtls → limits. Each stage has exactly one broker configuration (`lab/broker/config/<stage>.conf`), selected by the STAGE variable in `lab/.env`. All accounts are synthetic. Devices have random passwords, and the operator account was deliberately given a weak password so that password guessing could be tested. The lab can be rebuilt from `lab/README.md`; secrets are not stored in git, only `*.example` templates. A rebuild on a clean machine on 12 December passed all nine stage checks (evidence/2026-12-12_clean_machine_test.txt).

![Lab architecture](fig_lab_architecture.png)

## 4 Attack reproduction

### 4.1 Threat model and scope

The primary attacker sits on the lab network (Kali, 192.168.128.20). We assume it can observe traffic on that network and open connections to the broker. A second scenario models a compromised device: the attacker holds the genuine certificate and private key of sensor-05. The scope was submitted on 6 December (Appendix D) and approved orally. The only target was 192.168.128.10. Floods were capped at 2000 msg/s and 60 s, and password guessing at 10 attempts/s and 1000 words. Only synthetic accounts were used. Denial of service by exhausting connections from Kali was out of scope.

### 4.2 Attacks

Table 1 lists the attacks, the stage each was run against, what was observed and the supporting evidence in evidence/.

| # | Attack | Stage | Observed result | Evidence |
|---|---|---|---|---|
| A1 | Anonymous read incl. `$SYS` | baseline | All topics readable without credentials; `$SYS` reveals version 2.1.4 | 2026-12-06_baseline_kali_anon_sub_sys_valve.png |
| A2 | Command to actuator | baseline | OPEN from an outsider executed by valve-01 | baseline_kali_anon_sub_valve_open.png, baseline_valve_open_log.png, baseline_wireshark_valve_open.png |
| A3 | Telemetry spoofing | baseline | Forged reading (99.9) from an anonymous client accepted and delivered to a subscriber (re-run on the rebuilt broker, 12 Dec) | 2026-12-12_baseline_spoof_accepted.txt, .png |
| A4 | Traffic interception | baseline, auth | MQTT in plaintext; CONNECT without credentials (flags 0x02); on auth the password is visible | baseline_wireshark_connect_no_auth.png, auth_wireshark_password_plaintext.png |
| A5 | Password guessing | auth, acl | Operator password found after 26 attempts: 11.8 s (auth), 14.6 s (acl) | auth_bruteforce_found_and_misuse.png, acl_bruteforce_still_works.txt, auth_connect_timing.txt |
| A6 | Flood from external client | baseline | 100–2000 msg/s: broker CPU 1.26 → 4.71 %, mean probe latency ≤ 1.46 ms, no probe message lost | results/flood.csv, baseline_flood_*.png |
| A7 | Stolen password | tls | Valid password reads sensor topics | 2026-12-06_tls_stolen_password_still_reads.txt |
| A8 | Flood by compromised device | mtls | sensor-05 certificate accepted; client sent 90,007 msgs in 45 s; subscriber received 72,727 in 40 s; CPU 8.71 % | mtls_flood_kali_2000.png, mtls_flood_broker_delivered.png, flood.csv |
| A9 | Oversized packet | limits | 2000-byte PUBLISH sent | limits_big_packet_kali.png, limits_big_packet_broker_oversize.png |
| A10 | Many connections | limits | 25 new connections opened from the broker host | limits_max_connections_refused.png |

<div class="caption">Table 1. Reproduced attacks.</div>

In the baseline, an anonymous client on Kali read every topic, including `$SYS`, and sent OPEN to the valve, which executed it (A1, A2). The same client published a forged reading of 99.9 on sensor-01's topic, and a subscriber received it between two genuine readings (A3). Wireshark shows CONNECT packets with flags 0x02, i.e. without username and password fields; once authentication was enabled, the password appeared in plaintext in CONNECT (A4).

Password guessing (A5) only makes sense from the auth stage on. bruteforce.py worked through a top-1000 wordlist at no more than 10 attempts/s; the operator password is the 26th word, so it was found after 26 attempts, in 11.8 s at auth and 14.6 s at acl. The broker refused each wrong password about 10–17 ms after CONNECT and did not slow down repeated failures. The external flood (A6), one run each at 100, 500, 1000 and 2000 msg/s, raised broker CPU from 1.26 % to 4.71 %, while the mean probe latency stayed at or below 1.46 ms and no probe message was lost.

A7 and A8 probe what the later stages leave open. At tls a stolen operator password still reads the sensor topics; at mtls the genuine sensor-05 certificate is accepted, so a 2000 msg/s flood on the sensor's own topic gets through (90,007 messages sent in 45 s; 72,727 received by a subscriber in a 40 s window; broker CPU 8.71 %). The sent count is what the client queued, not what was delivered. A9 and A10 test the limits stage and are discussed in Section 5.5. Of the MQTTset attack classes, bruteforce corresponds to A5 and flood/DoS to A6 and A8; malformed packets and SlowITe were not reproduced.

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

<div class="caption">Table 2. Attack outcome per stage: ✓ blocked, ✗ succeeds, ~ partially mitigated, n/t not tested. The stages are cumulative, so a ✓ carries over to the stages after it. A8 was run only at mtls and limits; the ✗ for earlier stages is inferred from A6 and the absence of any rate control.</div>

### 5.7 Detection layer: ML-based intrusion detection on MQTTset

As a complement to the broker hardening in Sections 5.1–5.6, we trained classifiers that detect attacks
from MQTT packet features. We used MQTTset [1], a public dataset recorded on an Eclipse Mosquitto broker
with eight simulated sensors and five attack types: flooding DoS, MQTT publish flood, SlowITe, malformed data and
brute-force authentication. We took the official split provided with the dataset, `train70_reduced.csv`
(231,646 rows) and `test30_reduced.csv` (99,290 rows), so that our numbers refer to a split that other
studies can also use. Each row is one packet, labelled with one of six classes (legitimate or one of the five attacks).

The CSV files contain 33 features taken from TCP and MQTT packet headers [1, Table 4]. Four bit-flag columns stored
as hexadecimal strings were converted to integers, and `mqtt.protoname` was encoded as 0/1. We removed `mqtt.msg`,
the raw payload, because a model can memorise individual messages instead of learning packet behaviour; the message
length remains available as `mqtt.len`. We also removed 13 columns that have a single value in the training file;
this was decided on the training data only. The remaining 19 features were used by all models.

We compared three models: logistic regression with standardised features as a linear baseline, a random forest
with 100 trees, and XGBoost with 200 trees. Each model was trained for two tasks: binary detection (legitimate
vs. attack) and multiclass classification of the six classes. All random seeds were fixed (`random_state=42`)
so that the results can be reproduced.

Before training we checked the split for leakage. 69.59% of the test rows have a feature vector that also occurs
in the training file, and 1,336 feature vectors appear in the data with more than one label; 35.29% of the test rows
carry such an ambiguous vector, which no classifier can label correctly every time. We therefore evaluate every model
on three test sets: *official* (the whole test file), *unseen* (only test rows whose feature vector does not occur
in training) and *unambiguous* (only test rows whose feature vector has a single label in the data). The test labels
are used only to form these subsets, never for training.

The ML layer is evaluated offline on MQTTset only, not on traffic from our lab. MQTTset was recorded in plain text
without authentication [1], whereas from the `tls` stage onward the MQTT layer of our lab traffic is encrypted
and the packet-level features are no longer visible (`evidence/2026-12-06_tls_protocol_hierarchy.txt`);
in addition, no packet capture of the lab flood test was recorded.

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

### 6.3 Performance cost of countermeasures

Table 3 summarises the three measurements per stage (mean ± sample SD over n = 3 runs; conditions in Section 6.1).

| Stage | Latency (ms) | Broker CPU (%) | Connect time (ms) | of which socket ready (ms) |
|---|---|---|---|---|
| baseline | 1.483 ± 0.142 | 0.370 ± 0.035 | 1.484 ± 0.088 | 0.854 ± 0.064 |
| auth | 1.357 ± 0.150 | 0.340 ± 0.035 | 16.091 ± 0.291 | 0.815 ± 0.053 |
| acl | 1.557 ± 0.117 | 0.397 ± 0.029 | 16.446 ± 0.594 | 0.801 ± 0.069 |
| tls | 1.827 ± 0.012 | 0.530 ± 0.035 | 53.377 ± 0.044 | 9.339 ± 0.275 |
| mtls | 1.857 ± 0.132 | 0.507 ± 0.023 | 56.442 ± 0.350 | 12.115 ± 0.333 |
| limits | 1.817 ± 0.064 | 0.523 ± 0.029 | 54.367 ± 0.608 | 9.778 ± 0.211 |

<div class="caption">Table 3. Cost of each cumulative stage (source: results/summary.md).</div>

**Message latency and CPU.** Authentication and the ACL have no effect on message latency that our measurements
can resolve: the means of baseline, auth and acl lie within 0.2 ms of each other and their ±SD intervals overlap
(Fig. 2). The TLS stages (tls, mtls, limits) form a second group at 1.817–1.857 ms, 0.33–0.37 ms (about 22–25%)
above baseline, with no overlap with the first group. Broker CPU follows the same pattern: 0.34–0.40% without TLS
and 0.51–0.53% with TLS (Fig. 3). Both costs are small at our load (5 sensors at 1 msg/s and a 10 msg/s probe), and
with n = 3 runs only the step between the two groups is clearly larger than the run-to-run variation.

**Connection set-up.** The cost of the countermeasures is concentrated in establishing a connection (Fig. 4).
Authentication raises the connect time from 1.48 ms to 16.09 ms. A separate measurement on the broker VM
(`evidence/2026-12-06_auth_hash_cost.txt`) shows that one check of the stored password hash (PBKDF2-SHA512,
20,000 iterations) takes about 10.4 ms, which explains most of the 14.6 ms difference; the remaining ~4 ms is
not explained by our data. TLS raises the connect time to 53.38 ms, more than three times the acl value. The
socket-ready time, which contains the TLS handshake, grows from 0.80 ms to 9.34 ms, so most of the increase
happens after the handshake has completed, in the exchange up to CONNACK. Client certificates (mtls) add a
further 3.1 ms, of which 2.8 ms is in the handshake. The connect time at limits is not higher than at mtls
(2.1 ms lower; the cause was not investigated). For long-lived device connections this cost is paid once per connection; it matters for clients that
reconnect often.

**Flood load.** In the baseline rate sweep (one run per rate, Section 6.1), broker CPU rose from 1.26% at
100 msg/s to 4.71% at 2000 msg/s, while the mean probe latency stayed below 1.5 ms in every run (results/flood.csv).
With a stolen sensor certificate, mTLS does not stop a flood from that device: at 2000 msg/s the flood client sent 90,007
messages in 45 s, a subscriber received 72,727 in a 40 s window, and broker CPU reached 8.71%. A per-source limit of 300 packets/s was ineffective
(79,740 messages delivered, CPU 4.42%), because many MQTT messages travel in one TCP packet; a limit of 32 kB/s per
source reduced the delivered messages to 8,295 and broker CPU to 0.52% (results/flood.csv; `evidence/*_limits_flood_*`).

<div class="figrow" markdown="1">

![Message latency by stage (mean ± SD, n = 3 runs)](../results/figures/stage_latency_ms.png)

![Broker CPU by stage (mean ± SD, n = 3 runs)](../results/figures/stage_cpu_percent.png)

</div>

![Connect time (connect() to CONNACK) by stage (mean ± SD, n = 3 runs)](../results/figures/stage_connect_ms.png)

### 6.4 ML-based detection

| Task | Model | Official acc. / F1-macro | Unseen acc. / F1-macro | Unambiguous acc. / F1-macro |
|---|---|---|---|---|
| binary | LR | 0.7764 / 0.7714 | 0.9516 / 0.7454 | 0.9594 / 0.9594 |
| binary | RF | 0.9538 / 0.9538 | 0.9997 / 0.9974 | 0.9999 / 0.9999 |
| binary | XGBoost | 0.9534 / 0.9533 | 0.9982 / 0.9831 | 0.9992 / 0.9992 |
| multiclass | LR | 0.8047 / 0.5534 | 0.9426 / 0.6334 | 0.9524 / 0.7670 |
| multiclass | RF | 0.9214 / 0.7760 | 0.9848 / 0.9162 | 0.9934 / 0.9607 |
| multiclass | XGBoost | 0.9234 / 0.7831 | 0.9860 / 0.9172 | 0.9933 / 0.9595 |

<div class="caption">Table 4. Accuracy and F1-macro on the three test sets (n = 99,290 / 30,198 / 64,253; source: results/metrics.json).</div>

**Model comparison.** On the official test set the two tree ensembles perform almost identically and clearly
better than logistic regression (Table 4). In the binary task random forest reaches an accuracy of 0.9538
and XGBoost 0.9534, against 0.7764 for logistic regression; logistic regression also raises a false alarm on 37.11%
of legitimate rows, the tree models on 1.29%. In the multiclass task XGBoost has the highest F1-macro (0.7831),
followed by random forest (0.7760) and logistic regression (0.5534). The gap between accuracy (0.92) and F1-macro
(0.78) for the tree models shows that the small attack classes are recognised much worse than the large ones.

**Weak classes.** In the multiclass XGBoost confusion matrix on the official test set, legitimate traffic
(recall 0.9871) and DoS (0.9084) are recognised best. Flood has the lowest recall (0.4728): 72 of its 184 test rows
are classified as legitimate. Malformed packets (recall 0.5851) are most often taken for brute force (1,007 of
3,278 rows), and SlowITe (recall 0.6139) for legitimate traffic (567 of 2,761). The largest absolute error is
3,271 DoS rows classified as legitimate. In the binary task the main error of random forest is the same: 3,942
attack rows (7.9% of attacks) are missed as legitimate, while 642 legitimate rows are flagged as attacks.

**Effect of the overlap between training and test files.** Scores on the unseen and unambiguous sets are much
higher than on the official set, for different reasons. The unambiguous set removes the 35.29% of test rows whose
feature vector occurs with more than one label. These rows hold almost all errors: 7,180 of the 7,609 errors of
multiclass XGBoost on the official set (94%), and 4,576 of 4,584 for binary random forest. On them the packet
features do not determine the class, so the official scores are limited by the data rather than by the models. The unseen set, in
turn, is not a balanced test of generalisation: 26,885 of its 30,198 rows are DoS and only 780 are legitimate,
because 98.43% of legitimate test rows (but only 31.2% of DoS rows) also occur in the training file. Its high
accuracy therefore mainly reflects DoS detection, and its false-alarm rate of 0 is based on 780 legitimate rows.
Because 69.59% of the official test rows also appear in training, the official scores largely measure recognition
of rows already seen, not detection of new traffic.

**Time.** Training took 1.9–28.1 s per model and prediction 0.35–4.86 µs per row in batch mode on a laptop
(results/summary.md). This is fast enough for offline analysis; for online use at the broker the cost of
extracting packet features, which we did not measure, would have to be added.

## 7 Discussion

**Which protections pay off.** Authentication and the ACL remove the most direct attacks seen on the baseline,
anonymous reading of all topics, reading `$SYS`, spoofed sensor values and commands from accounts that should not
send them, at no cost to message latency or broker CPU that our measurements can resolve (Section 6.3). Their price
is paid once per connection: about 15 ms, most of it the deliberately slow password hash. TLS is the only stage
that protects the content of the traffic: in the auth capture the passwords are visible in clear text, in the tls
capture there is no MQTT layer at all. It costs about 0.35 ms per message and raises the connect time to about
53 ms. Mutual TLS adds only about 3 ms to the connect time and closes the gap that TLS leaves open, since with TLS
alone a stolen password still lets an attacker read the sensor topics, while with mTLS the same password without a
client certificate is refused. For our lab, the combination of authentication, ACL and mTLS therefore gives the
largest reduction of successful attacks per unit of cost.

**What the early stages do not stop.** Two attacks outlast the password-based stages. First, the broker does not slow down failed
logins (each rejection arrives about 10–17 ms after CONNECT, `evidence/2026-12-06_auth_connect_timing.txt`), so the weak operator password was
still guessed in 26 attempts (14.6 s) at the acl stage. The ACL limits what the attacker can do with that account,
but does not prevent the guessing; guessing was not run at the tls stage, and only from the mtls stage is a password alone no longer enough. Second,
authentication of devices does not protect against a device that is itself compromised: with the stolen certificate
of one sensor, a flood on that sensor's own, permitted topic was delivered at mtls, and it is the only reproduced attack that
remains partly open after all six stages (Section 6.2). Mosquitto has no per-client
message-rate limit, so the limits stage relies on the network layer, and the first rule we tried (packets per
second) was ineffective because many MQTT messages travel in one TCP packet; only a byte-rate limit reduced the
flood. A rate limit has to be expressed in the unit that the attack actually consumes.

**Implications for real deployments.** We measured the cost on the broker, not on devices. It is small at our
load, but the connect-time results suggest that constrained devices should keep connections open rather than
reconnect for each message, since each new connection repeats the TLS handshake and, on password stages, the
password check. Because the probe ran on the broker host, the values are broker and protocol overhead, not
end-to-end latency in the field.

**ML results compared with related work.** Our scores are lower than those reported on MQTTset in the literature:
0.9234 multiclass accuracy for XGBoost on the official test set, against 0.9943 for random forest in [1] and
99.52% for an LSTM in [3]. The numbers are not directly comparable. [1] uses its own random split of the full
traffic, [3] solves a two-class problem with a single attack type, and [2] reports validation error rather than
test accuracy. Moreover, the overlap and the conflicting labels described in Section 6.4 mean that scores on this dataset
depend strongly on how the split treats duplicate rows; a check for such rows is not reported in [2] or [3].

**Threats to validity.** *Lab:* Docker on one host and all virtual machines on one laptop, no real network, one
broker implementation (Mosquitto 2.1.4). *Runs:* three runs per stage and one run per flood rate, so small latency
differences (e.g. baseline vs. auth) cannot be resolved. *ML features:* the models use packet-level TCP and MQTT
fields, which are encrypted from the tls stage onward, so such a detector can only run at the broker, after
decryption. *Dataset:* MQTTset was recorded in 2020 on a different testbed with authentication disabled, its attacks
are not the ones we reproduced, and the ML layer was not tested on our lab traffic. *Data quality:* duplicate and
ambiguous rows limit what the official split shows about generalisation; the unseen subset is dominated by DoS and
contains only 780 legitimate rows.

## 8 Conclusion and future work

**RQ1.** Authentication and the ACL stop anonymous access, reading of `$SYS`, spoofed sensor data and unauthorised
commands; TLS stops eavesdropping on passwords and data; mutual TLS stops access with a stolen password; and the
limits stage, with a per-source byte-rate limit, reduces a flood from a compromised device about ninefold and
rejects oversized packets and excess connections. Password guessing succeeded at auth and acl (it was not run at tls) and no longer applies under mTLS. Of the reproduced attacks, only a flood from a device whose
genuine certificate was stolen remains partly open after all six stages; such a device could also publish false
readings on its own topic, which we did not test.

**RQ2.** Authentication and the ACL have no measurable effect on message latency or broker CPU; the TLS stages add
about 0.35 ms per message and about 0.15 percentage points of broker CPU. The main cost is in connection set-up:
about 16 ms with passwords and about 53–56 ms with TLS and mTLS, compared with 1.5 ms on the baseline.

**RQ3.** Tree ensembles detect attacks well on the official MQTTset split (binary accuracy 0.9538, multiclass
F1-macro up to 0.7831), with flood, malformed and SlowITe as the weakest classes. However, 69.59% of the official
test rows also occur in training and 35.29% carry conflicting labels; almost all errors fall on these rows, so the
official scores say little about detection of new traffic.

**Future work.** In hindsight, we would record packet captures of the lab attacks before enabling TLS, so that the
detector can be tested on our own traffic. Further steps are flow- or session-level features that remain available
when the payload is encrypted (or a detector at the broker after decryption), login rate limiting against password
guessing, and more runs, on separate hosts and with other brokers.

## References

[1] I. Vaccari, G. Chiola, M. Aiello, M. Mongelli, and E. Cambiaso, "MQTTset, a new dataset for machine learning
techniques on MQTT," *Sensors*, vol. 20, no. 22, Art. no. 6578, 2020, doi: 10.3390/s20226578.

[2] N. S. Alotaibi, H. I. Sayed Ahmed, S. O. M. Kamel, and G. F. ElKabbany, "Secure enhancement for MQTT protocol
using distributed machine learning framework," *Sensors*, vol. 24, no. 5, Art. no. 1638, 2024,
doi: 10.3390/s24051638.

[3] D. B. Negesse, K. A. Gemeda, and G. Gianini, "DDoS attack detection and classification for the MQTT-IoT
protocol using LSTM models," *Discover Applied Sciences*, vol. 8, Art. no. 551, 2026,
doi: 10.1007/s42452-026-08563-8.

## Appendix A: Contribution table

| Area | A | B |
|---|---|---|
| Lab (Docker, broker configurations, sensors) | 100 % | 0 % |
| Attacks and evidence | 100 % | 0 % |
| Measurements (latency, CPU, connect time, flood) | 100 % | 0 % |
| ML detection (ml/, MQTTset) | 0 % | 100 % |
| Related work | 0 % | 100 % |
| Figures and tables (ml/plots.py) | 20 % | 80 % |
| Report and slides | 45 % | 55 % |
| Demo video | 70 % | 30 % |

## Appendix B: AI-use statement

We used Claude Code (Anthropic) as an assistant. Every use is logged with a date in `AI_USE.md` in the repository.
All numbers come from our own runs in `results/`; the AI did not produce any result.

The AI drafted the text of the Abstract, Sections 1, 2, 5.7, 6.3, 6.4, 7 and 8, slides 9–10, the title of slide 8 and this statement at B's request; it also merged A's sections into this report and shortened the text to the page limit. B reviewed the drafted text; the numbers in the Abstract and Sections 6.3, 7 and 8 were cross-checked against `results/` and `evidence/` on A's side (see Student A).

*Student B.* The AI helped to write and debug the ML code (`ml/explore.py`, `ml/train.py`, `ml/plots.py`), suggested
the leakage check, and re-ran the code in a fresh clone to check that the results are reproducible. It extracted the
text of the three cited papers and prepared reading notes with page references; B wrote the related-work table.
At B's request the AI drafted Sections 1, 2 and 5.7 and this statement, and B reviewed them. The AI also prepared the report skeleton,
the slide layout and the build script for the PDF, and corrected the language of B's text.

*Student A.* The AI guided A step by step through installing Ubuntu and Kali in UTM and configuring the host-only network with static IPs. It wrote the lab code (`docker-compose.yml`, the broker configurations for all six stages, `sensor.py`, the credential, ACL and certificate scripts, and `limits_firewall.sh`) and the measurement and attack tools (`measure.py`, `recompute_warmup.py`, `connect_time.py`, and `flood.py` and `bruteforce.py` with the scope limits built in); it also found and fixed its own bug in `measure.py`, which had overwritten the raw baseline data. It drafted the scope statement, whose addresses and limits A checked and sent herself, gave the commands for the attacks and for collecting evidence, and helped A analyse the packet captures and broker logs. On 12 December it helped A rebuild the broker from the README, which exposed a flaw in `make_creds.sh` affecting the controller account, repeated the spoofing test, cross-checked B's text and slides against the data, drew Figure 1, compiled the facts for A's sections and drafted the text of Sections 3, 4.1, 4.2 (continuation), 5.1–5.6, 6.1 and 6.2. A ran every command herself on her own VMs, checked each result (command output, logs, screenshots, file hashes), checked the drafted sections against `results/` and `evidence/` and edited them, and chose the titles of slides 6 and 7 herself; all numbers come from A's own runs.

## Appendix C: Repository

https://github.com/BaYa06/final-security, tag `submission` (the submitted version).
How to reproduce: `README.md` (ML part) and `lab/README.md` (lab).

## Appendix D: Scope statement (submitted and approved orally on 6 December)

*Scope statement submitted to the instructor on 6 December 2026 and approved orally. The original message could not be retrieved; its content (not verbatim): the only target was the broker 192.168.128.10 on the isolated host-only lab network 192.168.128.0/24, with the attacker at 192.168.128.20; floods at most 2000 msg/s and 60 s; password guessing at most 10 attempts/s and 1000 words; synthetic accounts only; no connection-exhaustion DoS from Kali.*
