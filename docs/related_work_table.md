# Related work

Таблицу по содержанию заполняю я сам, после чтения статей.
ИИ вписал только библиографию (название, год, DOI) по результатам поиска.

## Таблица

| # | Article | Year | Data | Method | Results | Weak Points | My Notes |
|---|---|---|---|---|---|---|---|
| 1 | Alotaibi et al., *Secure Enhancement for MQTT Protocol Using Distributed Machine Learning Framework*, Sensors 24(5), 1638. DOI: 10.3390/s24051638 | 2024 | MQTTset. It includes normal traffic and five types of attacks. | A distributed ML framework on H2O. The authors compared several H2O models (random forest, GBM, XGBoost, deep learning). XGBoost gave the best results. | The mean per-class error of XGBoost on the validation set was **25.3%** (Table 3). | The dataset totals do not add up (p. 11); the results table shows training and validation scores only (p. 17); the paper discusses real-time detection without reporting how long detection took (p. 19). | Both their study and ours use six classes, but their **25.3% mean per-class error** is from their validation set and our **92.34% accuracy** is from the official test set, so the scores cannot be compared directly; we checked for duplicate rows across training and testing and tested broker protections; they ran XGBoost with distributed H2O and we used standard XGBoost. |
| 2 | Negesse et al., *DDoS attack detection and classification for the MQTT-IoT protocol using LSTM models*, Discover Applied Sciences 8, 551. DOI: 10.1007/s42452-026-08563-8 | 2026 | Part of MQTTset. It includes normal traffic and one type of attack, Flooding DoS. | The authors compared three models. LSTM gave the best result on the test set. | The LSTM model correctly classified **99.52%** of the test examples (Table 5). | They tested only Flooding DoS (p. 13); the numbers for false alarms and missed attacks disagree (pp. 31 and 39); they did not test the model on a running MQTT broker (p. 39). | Their LSTM got **99.52% accuracy** on a two-class test with normal traffic and Flooding DoS, while our Random Forest got **95.38%** on a different two-class test covering all five attack types, so the scores cannot be compared directly; we checked for duplicate rows and tested broker protections; they tested LSTM and we tested Random Forest, XGBoost, and logistic regression. |

## Где читать обязательные статьи (открытый доступ)

1. Alotaibi et al. 2024:
   - PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC10935133
   - DOI: https://doi.org/10.3390/s24051638
2. Negesse et al. 2026 (лицензия CC BY-NC-ND 4.0):
   - Springer: https://link.springer.com/article/10.1007/s42452-026-08563-8
   - PDF в репозитории Univ. Milano-Bicocca: https://boa.unimib.it/retrieve/a7be7013-0106-49f1-8d96-a588105b7604/Negesse%20et%20al-2026-Discov%20Appl%20Sci-VoR.pdf

## Кандидаты 2022+ (НЕ ПРОВЕРЕНО МНОЙ)

Найдены поиском, содержание не читал. Читать и решать, брать ли, мне.

| Кандидат | Почему может подойти | Где читать | Статус |
|---|---|---|---|
| Imran, Zuhairi, Ali, Shahid, Alam, Su'ud, "Improving Reliability for Detecting Anomalies in the MQTT Network by Applying Correlation Analysis for Feature Selection Using Machine Learning Techniques", Applied Sciences 13(11), 6753, 2023. DOI: 10.3390/app13116753 | ML IDS для MQTT, отбор признаков, в т.ч. LR и RF | https://www.mdpi.com/2076-3417/13/11/6753 | не проверено мной |
| Al Hanif, Ilyas, "Enhance the Detection of DoS and Brute Force Attacks within the MQTT Environment through Feature Engineering and Employing an Ensemble Technique", arXiv:2408.00480, 2024. DOI нет (препринт, проверить, опубликован ли в журнале) | DoS и brute force в MQTT, ансамбли | https://arxiv.org/abs/2408.00480 | не проверено мной |
| Gavriilidis, Halkidis, Petridou, "Empirical Evaluation of TLS-Enhanced MQTT on IoT Devices for V2X Use Cases", Applied Sciences 15(15), 8398, 2025. DOI: 10.3390/app15158398 | Замеры накладных расходов TLS в MQTT: связь с этапами tls/mtls у A | https://www.mdpi.com/2076-3417/15/15/8398 | не проверено мной |

Запасной: Sensors 24(9), 2781, 2024, DOI: 10.3390/s24092781 (CNR/ICAR, тестирование безопасности MQTT, cipher suites). Название поиском не подтверждено. PDF: https://iris.cnr.it/retrieve/33b6831d-044d-4daa-9b12-4d8bef89b979/sensors-24-02781-v2.pdf

## Источник датасета (цитировать обязательно, вне 2022+)

Vaccari, Chiola, Aiello, Mongelli, Cambiaso, "MQTTset, a New Dataset for Machine Learning Techniques on MQTT", Sensors 20(22), 6578, 2020. DOI: 10.3390/s20226578. https://pmc.ncbi.nlm.nih.gov/articles/PMC7698741
