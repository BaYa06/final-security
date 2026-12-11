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

> **TODO (A+B):** TeamName (предложено `MQTT`, ждёт согласия A), имена и студенческие ID A и B, группа, дата сдачи.

Repository: https://github.com/BaYa06/final-security (submitted version: tag `submission`)

</div>

## Abstract

> **[DRAFT AI 2026-12-11 — 150 слов (wc -w); числа из results/summary.md, metrics.json, evidence/; A и B проверяют]**

MQTT brokers connect IoT devices; a broker with anonymous, plain-text access exposes all of them. We built a Docker lab with an Eclipse Mosquitto broker, reproduced attacks on it, and hardened it in five cumulative stages: authentication, access control lists, TLS, mutual TLS and resource limits. For each stage we recorded which attacks still succeed and measured message latency, broker CPU and connection time over three runs. Authentication and access control blocked anonymous access, spoofed data and unauthorised commands without measurable latency cost; TLS added about 0.35 ms per message and raised connection time from 1.5 ms to about 53 ms; mutual TLS stopped access with stolen passwords; a byte-rate limit reduced a flood from a compromised device about ninefold. As an offline detection layer, XGBoost trained on MQTTset reached 0.9234 multiclass accuracy, but 69.59% of the official test rows also occur in training, which limits what such scores show.

## 1 Introduction

> **[DRAFT AI 2026-12-11 — B проверяет и переписывает своими словами; RQ1–RQ3 оставлены (решение 2026-12-11)]**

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

Section 2 reviews related work. Section 3 describes the lab and Section 4 the attacks. Section 5 presents the
countermeasures and the ML detection layer. Section 6 reports the evaluation, Section 7 discusses the results and
their limitations, and Section 8 concludes.

## 2 Related work

> **[DRAFT AI 2026-12-11 — по таблице docs/related_work_table.md (строки заполнены B) и пересказам `docs/reading_*.md`;
> B проверяет по статьям. Пробел: прочитанной статьи о накладных расходах TLS у нас нет — см. вопрос в plan.md]**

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

> **TODO (A):** текст из docs/report_A_sections.md (раздел 5 каркаса). Материал: lab/README.md, lab/docker-compose.yml,
> results/setup.md, results/versions.md. Рисунок: схема лаборатории (брокер, датчики, Kali, сеть Host-Only).

## 4 Attack reproduction

> **TODO (A):** текст из docs/report_A_sections.md (раздел 6 каркаса). Материал: evidence/README.md, lab/attack/.

## 5 Countermeasure design

> **TODO (A):** 5.1–5.6 из docs/report_A_sections.md (auth, ACL, TLS, mTLS, limits, таблица атака × защита).
> Материал: lab/broker/config/*.conf, lab/scripts/limits_firewall.sh.

### 5.7 Detection layer: ML-based intrusion detection on MQTTset

> **[DRAFT AI 2026-12-11 — B проверяет каждое предложение по ml/train.py и results/metrics.json, правит своими словами]**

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

> **TODO (A):** из docs/report_A_sections.md. Вопросы-подсказки: docs/report_skeleton.md → 8.1.

### 6.2 Attack success before and after countermeasures

> **TODO (A):** из docs/report_A_sections.md. Вопросы-подсказки: docs/report_skeleton.md → 8.2.

### 6.3 Performance cost of countermeasures

> **[DRAFT AI 2026-12-11 — написано ИИ по просьбе B; каждое число из results/summary.md, results/flood.csv, evidence/; B проверяет]**

Table 1 summarises the three measurements per stage (mean ± sample SD over n = 3 runs; conditions in Section 6.1).

| Stage | Latency (ms) | Broker CPU (%) | Connect time (ms) | of which socket ready (ms) |
|---|---|---|---|---|
| baseline | 1.483 ± 0.142 | 0.370 ± 0.035 | 1.484 ± 0.088 | 0.854 ± 0.064 |
| auth | 1.357 ± 0.150 | 0.340 ± 0.035 | 16.091 ± 0.291 | 0.815 ± 0.053 |
| acl | 1.557 ± 0.117 | 0.397 ± 0.029 | 16.446 ± 0.594 | 0.801 ± 0.069 |
| tls | 1.827 ± 0.012 | 0.530 ± 0.035 | 53.377 ± 0.044 | 9.339 ± 0.275 |
| mtls | 1.857 ± 0.132 | 0.507 ± 0.023 | 56.442 ± 0.350 | 12.115 ± 0.333 |
| limits | 1.817 ± 0.064 | 0.523 ± 0.029 | 54.367 ± 0.608 | 9.778 ± 0.211 |

<div class="caption">Table 1. Cost of each cumulative stage (source: results/summary.md).</div>

**Message latency and CPU.** Authentication and the ACL do not change the latency of messages on an open
connection in a way that our measurements can resolve: the means of baseline, auth and acl lie within 0.2 ms
of each other and their ±SD intervals overlap (Fig. 1). The stages with TLS form a second group: tls, mtls and
limits have mean latencies of 1.817–1.857 ms, 0.33–0.37 ms (about 22–25%) above baseline, and their intervals do
not overlap with those of baseline, auth and acl. Broker CPU follows the same pattern: 0.34–0.40% without TLS and
0.51–0.53% with TLS (Fig. 2). In absolute terms both costs are small at our load (5 sensors at 1 msg/s and a
10 msg/s probe). With n = 3 runs per stage, only the step from the non-TLS group to the TLS group is clearly larger
than the run-to-run variation.

**Connection set-up.** The cost of the countermeasures is concentrated in establishing a connection (Fig. 3).
Authentication raises the connect time from 1.48 ms to 16.09 ms. A separate measurement on the broker VM
(`evidence/2026-12-06_auth_hash_cost.txt`) shows that one check of the stored password hash (PBKDF2-SHA512,
20,000 iterations) takes about 10.4 ms, which explains most of the 14.6 ms difference; the remaining ~4 ms is
not explained by our data. TLS raises the connect time to 53.38 ms, more than three times the acl value. The
socket-ready time, which contains the TLS handshake, grows from 0.80 ms to 9.34 ms, so most of the increase
happens after the handshake has completed, in the exchange up to CONNACK. Client certificates (mtls) add a
further 3.1 ms, of which 2.8 ms is in the handshake. The limits stage adds no measurable connect cost compared
with mtls. For long-lived device connections this cost is paid once per connection; it matters for clients that
reconnect often.

**Flood load.** In the baseline rate sweep (one run per rate, Section 6.1), broker CPU rose from 1.26% at
100 msg/s to 4.71% at 2000 msg/s, while the probe latency stayed below 1.5 ms in every run (results/flood.csv).
With a stolen sensor certificate, mTLS does not stop a flood from that device: at 2000 msg/s 72,727 of 90,007
messages were delivered in 40 s and broker CPU reached 8.71%. A per-source limit of 300 packets/s was ineffective
(79,740 messages delivered, CPU 4.42%), because many MQTT messages travel in one TCP packet; a limit of 32 kB/s per
source reduced the delivered messages to 8,295 and broker CPU to 0.52% (results/flood.csv; `evidence/*_limits_flood_*`).

![Message latency by stage (mean ± SD, n = 3 runs)](../results/figures/stage_latency_ms.png)

![Broker CPU by stage (mean ± SD, n = 3 runs)](../results/figures/stage_cpu_percent.png)

![Connect time (connect() to CONNACK) by stage (mean ± SD, n = 3 runs)](../results/figures/stage_connect_ms.png)

### 6.4 ML-based detection

> **[DRAFT AI 2026-12-11 — написано ИИ по просьбе B; каждое число из results/metrics.json и results/summary.md; B проверяет]**

| Task | Model | Official acc. / F1-macro | Unseen acc. / F1-macro | Unambiguous acc. / F1-macro |
|---|---|---|---|---|
| binary | LR | 0.7764 / 0.7714 | 0.9516 / 0.7454 | 0.9594 / 0.9594 |
| binary | RF | 0.9538 / 0.9538 | 0.9997 / 0.9974 | 0.9999 / 0.9999 |
| binary | XGBoost | 0.9534 / 0.9533 | 0.9982 / 0.9831 | 0.9992 / 0.9992 |
| multiclass | LR | 0.8047 / 0.5534 | 0.9426 / 0.6334 | 0.9524 / 0.7670 |
| multiclass | RF | 0.9214 / 0.7760 | 0.9848 / 0.9162 | 0.9934 / 0.9607 |
| multiclass | XGBoost | 0.9234 / 0.7831 | 0.9860 / 0.9172 | 0.9933 / 0.9595 |

<div class="caption">Table 2. Accuracy and F1-macro on the three test sets (n = 99,290 / 30,198 / 64,253; source: results/metrics.json).</div>

**Model comparison.** On the official test set the two tree ensembles perform almost identically and clearly
better than logistic regression (Table 2, Fig. 4). In the binary task random forest reaches an accuracy of 0.9538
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
higher than on the official set, but for different reasons. The unambiguous set removes the 35.29% of test rows
whose feature vector occurs in the data with more than one label. These rows account for almost all errors: of the
7,609 errors of multiclass XGBoost on the official set, 429 remain on the unambiguous set, so 7,180 (94%) fall on
ambiguous rows; for binary random forest 4,576 of 4,584 errors do. On these rows the packet features alone do not
determine the class, so the official scores are limited by the data rather than by the models. The unseen set, in
turn, is not a balanced test of generalisation: 26,885 of its 30,198 rows are DoS and only 780 are legitimate,
because 98.43% of legitimate test rows (but only 31.2% of DoS rows) also occur in the training file. Its high
accuracy therefore mainly reflects DoS detection, and its false-alarm rate of 0 is based on 780 legitimate rows.
Because 69.59% of the official test rows also appear in training, the official scores largely measure recognition
of rows already seen, not detection of new traffic.

**Time.** Training took 1.9–28.1 s per model and prediction 0.35–4.86 µs per row in batch mode on a laptop
(results/summary.md). This is fast enough for offline analysis; for online use at the broker the cost of
extracting packet features, which we did not measure, would have to be added.

![F1-macro of the three models on the three test sets](../results/figures/ml_f1_macro.png)

## 7 Discussion

> **[DRAFT AI 2026-12-11 — написано ИИ по просьбе B; опирается на 6.3, 6.4 и evidence/; A и B проверяют, особенно выводы по атакам до готовности 6.2]**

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

**What the stages do not stop.** Two attacks remain partly open. First, the broker does not slow down failed
logins (each rejection arrives about 10–17 ms after CONNECT, `evidence/2026-12-06_auth_connect_timing.txt`), so the weak operator password was
still guessed in 26 attempts (14.6 s) at the acl stage. The ACL limits what the attacker can do with that account,
but does not prevent the guessing; only from the mtls stage is a password alone no longer enough. Second,
authentication of devices does not protect against a device that is itself compromised: with the stolen certificate
of one sensor, a flood on that sensor's own, permitted topic was delivered at mtls. Mosquitto has no per-client
message-rate limit, so the limits stage relies on the network layer, and the first rule we tried (packets per
second) was ineffective because many MQTT messages travel in one TCP packet; only a byte-rate limit reduced the
flood. A rate limit has to be expressed in the unit that the attack actually consumes.

**Implications for real deployments.** We measured the cost on the broker, not on devices. The broker-side cost of
the full stack is small at our load, but the connect-time results suggest that constrained devices should keep
their connections open rather than reconnect for each message, because each new connection repeats the TLS
handshake and, on password stages, the password check. Our lab ran all virtual machines on one laptop and the
latency probe ran on the broker host, so network delays of a real installation are not included; the absolute
values should be read as the overhead of the broker and the protocol, not as end-to-end latency in the field.

**ML results compared with related work.** Our scores are lower than those reported on MQTTset in the literature:
0.9234 multiclass accuracy for XGBoost on the official test set, against 0.9943 for random forest in [1] and
99.52% for an LSTM in [3]. The numbers are not directly comparable. [1] uses its own random split of the full
traffic, [3] solves a two-class problem with a single attack type, and [2] reports validation error rather than
test accuracy. In addition, our analysis shows that the official split is dominated by rows that also occur in the
training file (69.59%) and that 35.29% of the test rows have feature vectors with conflicting labels, which account
for 94% of the errors of our best multiclass model. Scores on this dataset therefore depend strongly on how the
split treats duplicate rows; a check for such rows is not reported in [2] or [3]. [1] balanced its classes by
copying attack records, which we expect to produce many identical rows, but whether this caused the overlap in the
official files cannot be established from the paper.

**Threats to validity.**
- *Lab:* Docker on one host, virtual machines on one laptop; no real network, one broker implementation (Mosquitto 2.1.4).
- *Number of runs:* three runs per stage and one run per flood rate; small latency differences (e.g. baseline vs. auth) cannot be resolved.
- *ML features:* the models use packet-level TCP and MQTT fields. From the tls stage onward these MQTT fields are encrypted, so a detector of this kind cannot run on the traffic of a hardened broker unless it is placed at the broker, after decryption.
- *Dataset:* MQTTset was recorded in 2020 on a different testbed with authentication disabled; its attacks are not the ones we reproduced, and the ML layer was not tested on our lab traffic.
- *Data quality:* duplicate and ambiguous rows limit what the official split can show about generalisation; the unseen subset is dominated by DoS and contains only 780 legitimate rows.

**What we would do differently.** Record packet captures of the lab attacks before enabling TLS, so that the
detector could be tested on our own traffic; use flow- or session-level features rather than single packets; and
run more repetitions per stage to resolve the small differences between the non-TLS stages.

## 8 Conclusion and future work

> **[DRAFT AI 2026-12-11 — написано ИИ по просьбе B; A и B проверяют]**

We reproduced attacks on an Eclipse Mosquitto broker and hardened it in five cumulative stages.

**RQ1.** Authentication and the ACL stop anonymous access, reading of `$SYS`, spoofed sensor data and unauthorised
commands; TLS stops eavesdropping on passwords and data; mutual TLS stops access with a stolen password; and the
limits stage, with a per-source byte-rate limit, reduces a flood from a compromised device about ninefold and
rejects oversized packets and excess connections. Password guessing remains possible until mTLS replaces passwords
with certificates, and a compromised device can still publish on its own topics.

**RQ2.** Authentication and the ACL have no measurable effect on message latency or broker CPU; the TLS stages add
about 0.35 ms per message and about 0.15 percentage points of broker CPU. The main cost is in connection set-up:
about 16 ms with passwords and about 53–56 ms with TLS and mTLS, compared with 1.5 ms on the baseline.

**RQ3.** Tree ensembles detect attacks well on the official MQTTset split (binary accuracy 0.9538, multiclass
F1-macro up to 0.7831), with flood, malformed and SlowITe as the weakest classes. However, 69.59% of the official
test rows also occur in training and 35.29% carry conflicting labels; almost all errors fall on these rows, so the
official scores say little about detection of new traffic.

**Future work.** Test the detector on captures of our own lab traffic; use flow- or session-level features that
remain available when the payload is encrypted, or place the detector at the broker after decryption; add login
rate limiting against password guessing; and repeat the measurements with more runs, on separate hosts and with
other brokers.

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

> **TODO (A+B):** проценты вклада — решаете вдвоём.

| Area | A | B |
|---|---|---|
| Lab (Docker, broker configurations, sensors) | TODO % | TODO % |
| Attacks and evidence | TODO % | TODO % |
| Measurements (latency, CPU, connect time, flood) | TODO % | TODO % |
| ML detection (ml/, MQTTset) | TODO % | TODO % |
| Related work | TODO % | TODO % |
| Figures and tables (ml/plots.py) | TODO % | TODO % |
| Report and slides | TODO % | TODO % |
| Demo video | TODO % | TODO % |

## Appendix B: AI-use statement

> **[DRAFT AI 2026-12-11 — часть B составлена по AI_USE.md; B сверяет; часть A пишет A]**

We used Claude Code (Anthropic) as an assistant. Every use is logged with a date in `AI_USE.md` in the repository.
All numbers come from our own runs in `results/`; the AI did not produce any result.
> **TODO (B):** текст ниже составлен ИИ по AI_USE.md — сверить и решить, оставлять ли как есть.

The AI drafted the text of the Abstract, Sections 1, 2, 5.7, 6.3, 6.4, 7 and 8, slides 9–10 and this statement at B's request; B checked the numbers against `results/` and edited the text.

*Student B.* The AI helped to write and debug the ML code (`ml/explore.py`, `ml/train.py`, `ml/plots.py`), suggested
the leakage check, and re-ran the code in a fresh clone to check that the results are reproducible. It extracted the
text of the three cited papers and prepared reading notes with page references; B read the papers and wrote the
related-work table. At B's request the AI drafted Sections 1, 2 and 5.7 and this statement; B checked each sentence
against the code, `results/metrics.json` and the papers, and edited them. The AI also prepared the report skeleton,
the slide layout and the build script for the PDF, and corrected the language of B's text.

> **TODO (B):** убедиться, что каждое утверждение выше верно (сверить с AI_USE.md, колонка «Что я проверил»).

*Student A.* **TODO (A):** по своим строкам в AI_USE.md.

## Appendix C: Repository

https://github.com/BaYa06/final-security, tag `submission` (commit: TODO после тега).
How to reproduce: `README.md` (ML part) and `lab/README.md` (lab).

## Appendix D: Scope approval

> **TODO (A):** вставить текст scope statement, отправленного 2026-12-06 (адреса, лимиты атак). Подписать как «scope as submitted»: ответа-одобрения у нас нет, выдавать его за одобрение нельзя.
