# Report sections: B

Черновики разделов B. Потом B переносит их в итоговый отчёт (как и docs/report_A_sections.md от A).

Как устроен файл:
- **Факты (из файлов)**: числа и факты, собранные ИИ из results/* и ml/*, у каждого указан источник.
  Это материал для текста, а не текст. Перед использованием сверить с источником.
- **Текст**: черновики и итоговый текст — в docs/report.md; каждое участие ИИ пишется в AI_USE.md.
- правила работы с ИИ — только CLAUDE.md.

---

## 3 Introduction
Что должно быть: см. docs/report_skeleton.md, раздел 3.
- [ ] Решить 2–3 вопроса исследования (RQ): их же закрывает раздел 10.

**Текст:** черновик ИИ в docs/report.md → 1 Introduction (RQ1–RQ3 — предложение, решаешь ты).

---

## 4 Related work
Ждёт чтения статей: docs/related_work_table.md.
- [x] Статьи скачаны в archive/papers/ (Alotaibi 2024, Negesse 2026)
- [ ] Прочитал статьи, сверяя с docs/reading_alotaibi2024.md и docs/reading_negesse2026.md
- [ ] Прочитаны и таблица заполнена мной

**Текст:** черновик ИИ в docs/report.md → 2 Related work (только 3 прочитанных источника).

---

## 7.7 Detection layer: ML-based IDS on MQTTset

### Факты (из файлов)
| Факт | Значение | Источник |
|---|---|---|
| Train / test файлы | train70_reduced.csv / test30_reduced.csv (готовое разделение датасета) | metrics.json → data.train_file, test_file |
| Строк train / test | 231 646 / 99 290 | metrics.json → data.leakage |
| Признаки после очистки | 19 (tcp.flags, tcp.time_delta, tcp.len и 16 полей mqtt.*) | metrics.json → data.features |
| Удалены как константные (по train) | 13 колонок (mqtt.conack.flags*, mqtt.conflag.qos/reserved/retain/willflag, mqtt.sub(ack).qos, mqtt.will*) | metrics.json → data.dropped_constant |
| Удалён прочий | mqtt.msg (payload: текст, а не признак пакета) | metrics.json → data.dropped_other; ml/train.py DROP_COLS |
| Hex-флаги | переведены в числа int(x, 16) | ml/train.py → clean() |
| mqtt.protoname | строка → 0/1 | ml/train.py → clean() |
| Классы | legitimate, dos, bruteforce, malformed, slowite, flood | metrics.json → per_class |
| Модели | LogisticRegression (StandardScaler, max_iter=2000), RandomForest (100 деревьев), XGBoost (200 деревьев); random_state=42 | ml/train.py → make_models() |
| Постановки | бинарная (legitimate / атака) и многоклассовая (6 классов) | ml/train.py → main() |
| Дубликаты внутри train | 152 519 из 231 646 строк | metrics.json → data.leakage.train_duplicate_rows |
| Строки test, которые есть в train | 69 092 (69.59 %) | metrics.json → data.leakage |
| Векторы признаков с разными метками | 1 336 | metrics.json → data.leakage |
| Неоднозначные строки test | 35 037 (35.29 %) | metrics.json → data.leakage |
| ML только офлайн | решение 2026-12-07: нет pcap flood; после TLS в пакетах нет MQTT-слоя | CLAUDE.md; evidence/*_tls_protocol_hierarchy.txt |

Три test-набора (определения из ml/train.py → main()):
- **official**: весь test30_reduced;
- **unseen**: только строки, вектор признаков которых не встречается в train;
- **unambiguous**: только строки, вектор которых имеет в данных одну метку.

Состав наборов (число строк по классам, metrics.json → results.multiclass.*.<test_set>.per_class.support):

| test set | n | bruteforce | dos | flood | legitimate | malformed | slowite |
|---|---|---|---|---|---|---|---|
| official | 99 290 | 4 351 | 39 077 | 184 | 49 639 | 3 278 | 2 761 |
| unseen | 30 198 | 930 | 26 885 | 63 | 780 | 902 | 638 |
| unambiguous | 64 253 | 1 756 | 27 924 | 91 | 31 213 | 1 843 | 1 426 |

Доля строк test, которые есть в train, по классам (%): bruteforce 78.63, dos 31.2, flood 65.76,
legitimate 98.43, malformed 72.48, slowite 76.89 (metrics.json → data.leakage.seen_in_train_pct_by_class).

Воспроизводимость: 2026-12-10 ИИ запустил train.py и plots.py в чистом клоне (новый venv, тот же датасет).
Все метрики качества совпали с закоммиченными; отличаются только train/inference time (зависят от загрузки машины).

**Текст:** черновик ИИ перенесён в docs/report.md → 5.7 (единственная копия; правь там).

---

## 8.3 Performance cost of countermeasures
Только где лежат данные. Текст, сравнение и выводы пишет B.
- Таблицы: results/summary.md, «Message latency and broker CPU by stage», «Connect time by stage»
- Рисунки: results/figures/stage_latency_ms.png, stage_cpu_percent.png, stage_connect_ms.png
- Flood (если идёт в отчёт): results/summary.md, «Flood tests»; figures/flood_rate_sweep.png, flood_compromised_device.png
- Условия прогонов и метод замера: results/setup.md; версии: results/versions.md
- n = 3 прогона на этап, SD выборочное (ddof=1): ml/plots.py → summarise()

**Текст:** TODO (B), после согласования с A, кто пишет 8.3.

---

## 8.4 ML-based detection
Только где лежат данные. Текст, сравнение и выводы пишет B.
- Сводная таблица: results/summary.md, «ML models» (accuracy, F1-macro, false alarm, время)
- Рисунок: results/figures/ml_f1_macro.png; confusion: results/confusion_<task>_<model>_<test_set>.png (18 шт.)
- Метрики по классам: results/metrics.json → results.<task>.<model>.<test_set>.per_class

F1 по классам, многоклассовая постановка (metrics.json, округлено до 4 знаков):

| test set | model | bruteforce | dos | flood | legitimate | malformed | slowite |
|---|---|---|---|---|---|---|---|
| official | logreg | 0.3223 | 0.8325 | 0.6370 | 0.8406 | 0.4374 | 0.2505 |
| official | random_forest | 0.7375 | 0.9304 | 0.6522 | 0.9553 | 0.6614 | 0.7190 |
| official | xgboost | 0.7579 | 0.9314 | 0.6421 | 0.9549 | 0.6848 | 0.7273 |
| unseen | logreg | 0.6599 | 0.9990 | 0.9587 | 0.4758 | 0.3729 | 0.3342 |
| unseen | random_forest | 0.7788 | 0.9984 | 0.9764 | 0.9949 | 0.8030 | 0.9460 |
| unseen | xgboost | 0.7975 | 0.9992 | 0.9672 | 0.9695 | 0.8340 | 0.9360 |
| unambiguous | logreg | 0.6451 | 0.9990 | 0.9718 | 0.9536 | 0.5999 | 0.4327 |
| unambiguous | random_forest | 0.8960 | 0.9986 | 0.9836 | 0.9999 | 0.9088 | 0.9773 |
| unambiguous | xgboost | 0.8961 | 0.9992 | 0.9775 | 0.9992 | 0.9161 | 0.9687 |

**Текст:** TODO (B)

---

## 11 References (IEEE)
Нумерация в docs/report.md: [1] Vaccari, [2] Alotaibi, [3] Negesse (по порядку первой ссылки).
Только прочитанные нами источники. Данные статей сверить с самой статьёй (первая страница / сайт журнала).

- [ ] (прочитано мной?) N. S. Alotaibi, H. I. Sayed Ahmed, S. O. M. Kamel, and G. F. ElKabbany, "Secure enhancement
      for MQTT protocol using distributed machine learning framework," *Sensors*, vol. 24, no. 5, Art. no. 1638, 2024,
      doi: 10.3390/s24051638. (данные со стр. 1 PDF; пересказ: docs/reading_alotaibi2024.md)
- [ ] (прочитано мной?) D. B. Negesse, K. A. Gemeda, and G. Gianini, "DDoS attack detection and classification for the
      MQTT-IoT protocol using LSTM models," *Discover Applied Sciences*, vol. 8, Art. no. 551, 2026,
      doi: 10.1007/s42452-026-08563-8. (данные со стр. 1 PDF; пересказ: docs/reading_negesse2026.md)
- [ ] (прочитано мной?) I. Vaccari, G. Chiola, M. Aiello, M. Mongelli, and E. Cambiaso, "MQTTset, a new dataset for
      machine learning techniques on MQTT," *Sensors*, vol. 20, no. 22, Art. no. 6578, 2020, doi: 10.3390/s20226578.
      (данные со стр. 1 PDF; пересказ: docs/reading_vaccari2020.md)
- [ ] Документация Eclipse Mosquitto (если цитируем конфиги): согласовать с A.

Формат IEEE: [n] A. Author, B. Author, and C. Author, "Title," *Journal*, vol. X, no. Y, Art. no. Z, Year, doi: ....
