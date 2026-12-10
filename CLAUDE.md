# CLAUDE.md: контекст проекта для Claude Code (A и B)

Курс Cyber Attacks and Defences, мини-проект P13 "MQTT-Lock: securing an IoT broker". Команда из двух человек.
- **A:** брокер Mosquitto в Docker, атаки, замеры защит (results/results.csv, results/setup.md, evidence/).
- **B:** ML-часть (ml/), related work, графики, отчёт и слайды (docs/).

Язык общения: русский. Код и комментарии в коде: английский.

## Правила (обязательны для любого Claude в этом репозитории)
1. Правила курса по ИИ: можно помогать с кодом, отладкой, объяснением документации и правкой языка.
   НЕЛЬЗЯ писать разделы Evaluation и Discussion, придумывать результаты и числа,
   добавлять ссылки на статьи, которые человек не читал. В этих разделах только заголовки и TODO.
2. Все числа в отчёте и на графиках только из реальных запусков. Нет данных — так и сказать.
3. Не выдумывать структуру данных: сначала открыть файлы и посмотреть реальные колонки.
4. То, что ИИ не может сделать сам (токены, платные статьи, действия с правами на машине,
   решения напарника или преподавателя), не обходить: остановиться и дать человеку точные шаги.
5. Человек должен уметь объяснить каждую строку кода: простой код, комментарии «зачем», а не «что».
6. После каждого шага дописывать строку в AI_USE.md: дата | что сделал ИИ | что проверил я (заполняет человек).
   У каждого свой раздел/строки, указывать, чей это ИИ (A или B).
7. Отмечать прогресс в plan.md ([ ] / [~] / [x]).
8. Перед созданием файлов вне структуры ниже спрашивать. Не делать commit/push без команды человека.

## Структура
- `lab/` (A) docker-compose, конфиги брокера, симулятор датчиков, bench/measure.py.
  Пароли и ключи не в git: конкретные пути в .gitignore, в git только шаблоны `*.example` + инструкция генерации.
- `ml/` (B) explore.py, train.py, plots.py, requirements.txt
- `results/`, у каждого файла один владелец, чужие файлы не трогать:
  - A: results.csv, connect.csv, flood.csv, setup.md, versions.md, raw/
  - B: metrics.json, confusion_*.png, figures/, summary.csv, summary.md, train_log.txt
    (генерируются ml/train.py и ml/plots.py; перегенерирует и коммитит B)
- `evidence/` (A) скриншоты, логи, pcap из лаборатории
- `docs/` report_skeleton.md, slides_outline.md, related_work_table.md, report_B_sections.md (черновики B), report_A_sections.md (черновики A)
- `plan.md` план и статус, `AI_USE.md` журнал использования ИИ
- Не в git: `archive/` (датасет MQTTset, 8.9 ГБ, скачивается с Kaggle), `models/`, `.venv/`

## Формат обмена A → B
Этапы кумулятивные: baseline → auth → acl (= auth + ACL) → tls (= auth + ACL + TLS) → mtls → limits.
Общее: stage только из списка выше; минимум 3 прогона на этап; десятичные через точку; UTF-8.
Условия прогонов в `results/setup.md`, версии в `results/versions.md`.

**results/results.csv**: `stage,run,latency_ms,cpu_percent,notes`
- `latency_ms` = среднее задержки сообщений за прогон БЕЗ первых 10 сообщений (прогрев, ~1 с);
  в raw хранятся все сообщения: `results/raw/<stage>_run<N>.csv`
- правило прогрева одно для всех этапов, зафиксировано заранее (решение A и B, 2026-12-06).
  Если на каком-то этапе прогрев длиннее 10, меняется число для ВСЕХ этапов и пересчитывается из raw, с записью в setup.md
- строки с `notes=EXAMPLE_REMOVE` игнорируются ml/plots.py

**results/connect.csv**: `stage,run,connect_ms,notes`
- `connect_ms` = среднее время подключения за прогон (connect → CONNACK) по N подключениям; N и метод в setup.md
- raw: `results/raw/connect_<stage>_run<N>.csv`
- нужен, т.к. основной замер держит соединение открытым и не видит стоимость handshake (важно для tls/mtls)

**results/flood.csv**: отдельный flood-тест (100–2000 msg/s), формат как results.csv, `notes` содержит `flood_rate=…`.
ml/plots.py его пока не читает; график по flood_rate добавить, если он пойдёт в отчёт.

## Принятые решения по ML (B, 2026-12-05)
- Датасет: MQTTset, готовое разделение `archive/Data/FINAL_CSV/train70_reduced.csv` / `test30_reduced.csv` (50:50 legitimate/attack).
- Очистка: hex-флаги → int, `mqtt.protoname` → 0/1, удалены `mqtt.msg` (payload) и константные по train колонки.
- Модели: LogisticRegression (baseline), RandomForest, XGBoost; бинарная и многоклассовая постановки; random_state=42.
- Утечка: ~70% строк test дословно есть в train. Поэтому три оценки: official, unseen (вектор не встречался в train),
  unambiguous (вектор имеет одну метку в данных). Подробности в results/metrics.json → data.leakage.

## Решения по отчёту (2026-12-07)
- ML-слой только офлайн на MQTTset (не на трафике лабы): pcap flood нет, после TLS нет MQTT-слоя в пакетах.
- A пишет свои разделы (5, 6, 7.1–7.6, 8.1, 8.2) в `docs/report_A_sections.md`; B переносит в отчёт,
  правки языка согласует с A, смысл не меняет. В report_skeleton.md A напрямую не пишет (избегаем конфликтов).

## Открытые вопросы
См. plan.md (раздел с [ ] и [~]). Ключевые: недостающие этапы замеров (acl, tls, mtls, limits),
connect.csv, код лаборатории в lab/, пойдёт ли flood-тест в отчёт.

## Команды
```bash
python3 -m venv .venv && .venv/bin/pip install -r ml/requirements.txt   # macOS: brew install libomp для xgboost
.venv/bin/python ml/explore.py archive/Data/FINAL_CSV/train70_reduced.csv
.venv/bin/python ml/train.py     # ~1 мин; пишет results/metrics.json, confusion_*.png, models/
.venv/bin/python ml/plots.py     # пишет results/figures/, summary.csv, summary.md
```

## Сдача
Файлы: `CAD_MiniProject_P13_<TeamName>_Report.pdf`, `_Slides.pdf`, `_Code.zip`, `_Demo.mp4`.
Отчёт 8–12 стр., 11–12 pt, ссылки IEEE, структура в docs/report_skeleton.md.
