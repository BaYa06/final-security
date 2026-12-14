# Summary

Sources: `results.csv`, `connect.csv`. Mean ± sample SD (ddof=1) over runs.

## Message latency and broker CPU by stage

| stage | latency_ms_n | latency_ms_mean | latency_ms_std | cpu_percent_n | cpu_percent_mean | cpu_percent_std |
|---|---|---|---|---|---|---|
| baseline | 3 | 1.483 | 0.142 | 3 | 0.370 | 0.035 |
| auth | 3 | 1.357 | 0.150 | 3 | 0.340 | 0.035 |
| acl | 3 | 1.557 | 0.117 | 3 | 0.397 | 0.029 |
| tls | 3 | 1.827 | 0.012 | 3 | 0.530 | 0.035 |
| mtls | 3 | 1.857 | 0.132 | 3 | 0.507 | 0.023 |
| limits | 3 | 1.817 | 0.064 | 3 | 0.523 | 0.029 |

## Connect time by stage

connect_ms: connect() call to CONNACK; sock_ms: until socket ready (TCP + TLS handshake), part of connect_ms. See results/setup.md.

| stage | connect_ms_n | connect_ms_mean | connect_ms_std | sock_ms_n | sock_ms_mean | sock_ms_std |
|---|---|---|---|---|---|---|
| baseline | 3 | 1.484 | 0.088 | 3 | 0.854 | 0.064 |
| auth | 3 | 16.091 | 0.291 | 3 | 0.815 | 0.053 |
| acl | 3 | 16.446 | 0.594 | 3 | 0.801 | 0.069 |
| tls | 3 | 53.377 | 0.044 | 3 | 9.339 | 0.275 |
| mtls | 3 | 56.442 | 0.350 | 3 | 12.115 | 0.333 |
| limits | 3 | 54.367 | 0.608 | 3 | 9.778 | 0.211 |

## Flood tests (from flood.csv, one run per row)

Conditions: results/setup.md. Rows without scenario: rate sweep.

| stage | run | flood_rate | scenario | fw | latency_ms | cpu_percent |
|---|---|---|---|---|---|---|
| baseline | 1 | 100 | – | – | 1.46 | 1.26 |
| baseline | 2 | 500 | – | – | 0.47 | 1.19 |
| baseline | 3 | 1000 | – | – | 0.32 | 2.48 |
| baseline | 4 | 2000 | – | – | 0.70 | 4.71 |
| mtls | 1 | 2000 | compromised_device | – | 0.38 | 8.71 |
| limits | 1 | 2000 | compromised_device | pkts300 | 1.34 | 4.42 |
| limits | 2 | 2000 | compromised_device | bytes32kb | 0.42 | 0.52 |

## ML models (from metrics.json)

| task | model | test_set | n | accuracy | f1_macro | false_alarm_rate | train_time_s | inference_us_per_row |
|---|---|---|---|---|---|---|---|---|
| binary | logreg | official | 99290 | 0.7764 | 0.7714 | 0.3711 | 1.8824 | 0.5538 |
| binary | logreg | unseen | 30198 | 0.9516 | 0.7454 | 0.0000 | 1.8824 | 0.5538 |
| binary | logreg | unambiguous | 64253 | 0.9594 | 0.9594 | 0.0000 | 1.8824 | 0.5538 |
| binary | random_forest | official | 99290 | 0.9538 | 0.9538 | 0.0129 | 5.9464 | 1.1006 |
| binary | random_forest | unseen | 30198 | 0.9997 | 0.9974 | 0.0000 | 5.9464 | 1.1006 |
| binary | random_forest | unambiguous | 64253 | 0.9999 | 0.9999 | 0.0000 | 5.9464 | 1.1006 |
| binary | xgboost | official | 99290 | 0.9534 | 0.9533 | 0.0129 | 5.0113 | 1.1824 |
| binary | xgboost | unseen | 30198 | 0.9982 | 0.9831 | 0.0000 | 5.0113 | 1.1824 |
| binary | xgboost | unambiguous | 64253 | 0.9992 | 0.9992 | 0.0000 | 5.0113 | 1.1824 |
| multiclass | logreg | official | 99290 | 0.8047 | 0.5534 | 0.0000 | 28.0664 | 0.3463 |
| multiclass | logreg | unseen | 30198 | 0.9426 | 0.6334 | 0.0000 | 28.0664 | 0.3463 |
| multiclass | logreg | unambiguous | 64253 | 0.9524 | 0.7670 | 0.0000 | 28.0664 | 0.3463 |
| multiclass | random_forest | official | 99290 | 0.9214 | 0.7760 | 0.0129 | 8.2261 | 2.2066 |
| multiclass | random_forest | unseen | 30198 | 0.9848 | 0.9162 | 0.0000 | 8.2261 | 2.2066 |
| multiclass | random_forest | unambiguous | 64253 | 0.9934 | 0.9607 | 0.0000 | 8.2261 | 2.2066 |
| multiclass | xgboost | official | 99290 | 0.9234 | 0.7831 | 0.0129 | 11.6280 | 4.8550 |
| multiclass | xgboost | unseen | 30198 | 0.9860 | 0.9172 | 0.0000 | 11.6280 | 4.8550 |
| multiclass | xgboost | unambiguous | 64253 | 0.9933 | 0.9595 | 0.0000 | 11.6280 | 4.8550 |

## Problems / missing data

- none
