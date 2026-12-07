# План, часть B (ML, related work, графики, отчёт, слайды)

Проект P13 "MQTT-Lock: securing an IoT broker".
Отметки: [ ] не сделано, [x] сделано, [~] начато/ждёт действия.

## Шаг 0. Формат обмена с A
- [x] Создать структуру папок (ml/, results/, evidence/, docs/, plan.md, AI_USE.md, README.md)
- [x] Шаблон results/results.csv: stage, run, latency_ms, cpu_percent, notes (примеры помечены EXAMPLE_REMOVE)
- [~] A заполняет results.csv: baseline и auth заменены 2026-12-06 (прогрев 10 исключён, пересчитано из raw); прогрев в данных = 1 сообщение; ждём acl, tls, mtls, limits
- [x] Решено (2026-12-06): этапы кумулятивные; прогрев = первые 10 сообщений не входят в latency_ms на всех этапах
- [ ] A проверяет прогрев на tls (первые 20 значений raw); если длиннее 10, меняем для всех этапов
- [ ] A: results/connect.csv (stage,run,connect_ms,notes) для всех этапов
- [x] A: код лаборатории в lab/ (секреты в .gitignore, шаблоны *.example)
- [x] График flood: results/figures/flood_rate_sweep.png, flood_compromised_device.png (2026-12-07)
- [x] B: connect.csv в plots.py, график stage_connect_ms.png; все 6 этапов в summary.csv/md (2026-12-07)
- [x] A написала условия прогонов (results/setup.md) и версии (results/versions.md, 1 поле не заполнено)

## Шаг 1. Окружение
- [x] Python venv (.venv)
- [x] ml/requirements.txt (pandas, scikit-learn, xgboost, matplotlib, seaborn, joblib), версии закреплены
- [x] Проверка установки: все 6 пакетов OK (xgboost после `brew install libomp`)

## Шаг 2. Датасет MQTTset
- [x] Датасет лежит в archive/ (скачан мной с Kaggle), archive/ добавлен в .gitignore
- [x] Готовое разделение есть: archive/Data/FINAL_CSV/train70*.csv / test30*.csv (обычный, _reduced, _augmented)
- [x] ml/explore.py: колонки, типы, пропуски, уникальные значения, дубликаты, распределение классов
- [x] Разбор вывода explore.py. Решения: _reduced; две оценки (official + unseen); mqtt.msg удалён

## Шаг 3. Модель (ml/train.py)
- [x] Очистка: hex-флаги -> int, protoname -> 0/1, удалены 12 константных колонок (по train) и mqtt.msg
- [x] Split: готовый train70_reduced / test30_reduced из датасета
- [x] Проверка утечки: встроена в train.py, результат в metrics.json -> data.leakage
- [x] Baseline: логистическая регрессия (StandardScaler + LR)
- [x] Random Forest
- [x] XGBoost
- [x] Бинарная постановка (норма/атака)
- [x] Многоклассовая постановка
- [x] Метрики: accuracy, precision, recall, F1 (macro и по классам), FPR, confusion matrix, время обучения/инференса
- [x] Сохранение: results/metrics.json, results/confusion_*.png (12 шт.), models/*.joblib (в .gitignore)
- [x] Третья оценка unambiguous добавлена в train.py (35.29% строк test неоднозначные)
- [x] results/train_log.txt оставлен как evidence

## Шаг 4. Related work (docs/related_work_table.md)
- [x] Таблица-каркас (статья, год, данные, метод, метрики, слабые места, мои заметки)
- [x] Alotaibi et al. 2024, Sensors 24(5), 1638: открытый текст на PMC
- [x] Negesse et al. 2026, Discover Applied Sciences 8, 551: открытый текст (Springer, boa.unimib.it)
- [x] 3 кандидата 2022+ (+1 запасной), помечены "не проверено мной"
- [ ] Я читаю статьи и заполняю таблицу сам

## Шаг 5. Графики (ml/plots.py)
- [x] Чтение results/results.csv и results/metrics.json, игнор строк EXAMPLE_REMOVE, неизвестных этапов и нечисловых значений
- [x] Среднее и выборочное std (ddof=1) по этапам, графики latency и CPU с барами ошибок и точками прогонов; ML-график F1-macro
- [x] PNG в results/figures/, таблица results/summary.csv и results/summary.md
- [x] Сообщение о недостающих этапах (в консоль и в summary.md)
- [x] Тест на фейковых данных во временном файле (scratchpad), удалён
- [x] plots.py перезапущен на данных A (6 этапов), данные сверены с raw: 0 расхождений (2026-12-07)
- [ ] Ответить A: ML-слой (рекомендация: офлайн) и файл для её разделов (рекомендация: docs/report_A_sections.md)
- [ ] A: добавить fw=… в notes limits run 1 (flood.csv), если нужна подпись правила на графике

## Шаг 6. Каркас отчёта (docs/report_skeleton.md)
- [x] 12 разделов по требованиям курса; Evaluation и Discussion только заголовки + вопросы-подсказки
- [ ] Решить с A: где ML-часть (сейчас 7.7 и 8.4), кто пишет какие разделы (этапы кумулятивные: решено)
- [ ] Уточнить у преподавателя: входят ли приложения в лимит 8–12 страниц

## Шаг 7. Слайды (docs/slides_outline.md)
- [x] План 10 слайдов (сжимается до 8) с источниками материала, без чисел
- [ ] Уточнить длительность презентации

## Шаг 8. Финал вместе с A
- [ ] Чек-лист сдачи (имена файлов CAD_MiniProject_P13_<TeamName>_Report.pdf / _Slides.pdf / _Code.zip / _Demo.mp4)
- [ ] Сведение результатов, приложения, взаимный разбор кода
- [ ] Вычитка языка отчёта (без изменения смысла)

## Совместная работа
- [x] Git-репозиторий github.com/BaYa06/final-security, CLAUDE.md с контекстом для Claude у A (2026-12-06)
- [x] A клонирует репозиторий и проверяет, что её Claude читает CLAUDE.md
