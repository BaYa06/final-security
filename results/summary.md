# Summary

Source: `results.csv`. Mean ± sample SD (ddof=1).

## Broker measurements by stage

| stage | n_runs | latency_ms_n | latency_ms_mean | latency_ms_std | cpu_percent_n | cpu_percent_mean | cpu_percent_std |
|---|---|---|---|---|---|---|---|
| baseline | 3 | 3 | 1.223 | 0.175 | 3 | 0.317 | 0.032 |
| auth | 0 | 0 | – | – | 0 | – | – |
| acl | 0 | 0 | – | – | 0 | – | – |
| tls | 0 | 0 | – | – | 0 | – | – |
| mtls | 0 | 0 | – | – | 0 | – | – |
| limits | 0 | 0 | – | – | 0 | – | – |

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

- stage 'auth': no latency_ms values
- stage 'auth': no cpu_percent values
- stage 'acl': no latency_ms values
- stage 'acl': no cpu_percent values
- stage 'tls': no latency_ms values
- stage 'tls': no cpu_percent values
- stage 'mtls': no latency_ms values
- stage 'mtls': no cpu_percent values
- stage 'limits': no latency_ms values
- stage 'limits': no cpu_percent values
