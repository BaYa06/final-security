# План, часть B (ML, related work, графики, отчёт, слайды)

Проект P13 "MQTT-Lock: securing an IoT broker".
Отметки: [ ] не сделано, [x] сделано, [~] начато/ждёт действия.

## Шаг 0. Формат обмена с A
- [x] Создать структуру папок (ml/, results/, evidence/, docs/, plan.md, AI_USE.md, README.md)
- [x] Шаблон results/results.csv: stage, run, latency_ms, cpu_percent, notes (примеры помечены EXAMPLE_REMOVE)
- [x] A заполнила results.csv: все 6 этапов × 3 прогона (2026-12-07), сверено с raw
- [x] Решено (2026-12-06): этапы кумулятивные; прогрев = первые 10 сообщений не входят в latency_ms на всех этапах
- [x] A подтверждает прогрев на tls/mtls и пишет вывод в setup.md (2026-12-12: первые 2–3 быстрее, правило 10 не меняем)
- [x] A: results/connect.csv (stage,run,connect_ms,notes) для всех этапов (2026-12-07)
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
- [x] Очистка: hex-флаги -> int, protoname -> 0/1, удалены 13 константных колонок (по train, список в metrics.json → data.dropped_constant) и mqtt.msg
- [x] Split: готовый train70_reduced / test30_reduced из датасета
- [x] Проверка утечки: встроена в train.py, результат в metrics.json -> data.leakage
- [x] Baseline: логистическая регрессия (StandardScaler + LR)
- [x] Random Forest
- [x] XGBoost
- [x] Бинарная постановка (норма/атака)
- [x] Многоклассовая постановка
- [x] Метрики: accuracy, precision, recall, F1 (macro и по классам), FPR, confusion matrix, время обучения/инференса
- [x] Сохранение: results/metrics.json, results/confusion_*.png (18 шт.: 2 постановки × 3 модели × 3 test-набора), models/*.joblib (в .gitignore)
- [x] Третья оценка unambiguous добавлена в train.py (35.29% строк test неоднозначные)
- [x] results/train_log.txt оставлен как evidence

## Шаг 4. Related work (docs/related_work_table.md)
- [x] Таблица-каркас (статья, год, данные, метод, метрики, слабые места, мои заметки)
- [x] Alotaibi et al. 2024, Sensors 24(5), 1638: открытый текст на PMC
- [x] Negesse et al. 2026, Discover Applied Sciences 8, 551: открытый текст (Springer, boa.unimib.it)
- [x] 3 кандидата 2022+ (+1 запасной), помечены "не проверено мной"
- [x] PDF обеих статей в archive/papers/ (не в git); ИИ сделал пересказы со ссылками на страницы: docs/reading_*.md (2026-12-10)
- [x] Строки 1–2 таблицы заполнены мной (2026-12-10)
- [x] Решено: источники Alotaibi, Negesse, Vaccari (MQTTset); остальные кандидаты не берём (2026-12-10)
- [x] Vaccari: B решил, что хватит (2026-12-11); строку 3 в таблицу можно не добавлять
- [x] Решено (2026-12-11, B поручил ИИ): Related work остаётся на 3 прочитанных статьях; Gavriilidis 2025 не берём (не прочитан)
- [x] Решено (2026-12-11, B поручил ИИ): вопросы исследования RQ1–RQ3 из docs/report.md оставляем

## Шаг 5. Графики (ml/plots.py)
- [x] Чтение results/results.csv и results/metrics.json, игнор строк EXAMPLE_REMOVE, неизвестных этапов и нечисловых значений
- [x] Среднее и выборочное std (ddof=1) по этапам, графики latency и CPU с барами ошибок и точками прогонов; ML-график F1-macro
- [x] PNG в results/figures/, таблица results/summary.csv и results/summary.md
- [x] Сообщение о недостающих этапах (в консоль и в summary.md)
- [x] Тест на фейковых данных во временном файле (scratchpad), удалён
- [x] plots.py перезапущен на данных A (6 этапов), данные сверены с raw: 0 расхождений (2026-12-07)
- [x] Решено: ML-слой только офлайн; A пишет разделы в docs/report_A_sections.md (2026-12-07)
- [x] Согласовать с A: 6.1/6.2 пишет A, 6.3 и 6.4 пишет B (A, 2026-12-12)
- [x] Кто записывает Demo.mp4 и что в нём показываем? — A, по docs/demo_script.md (команды проверены 2026-12-12)
- [x] A: fw=pkts300 и delivered= в flood.csv (2026-12-12)

## Шаг 6. Каркас отчёта (docs/report_skeleton.md)
- [x] 12 разделов по требованиям курса; Evaluation и Discussion: заголовки + вопросы-подсказки
- [x] ML-часть в 7.7 и 8.4; этапы кумулятивные (решено)
- [x] Решено B (2026-12-11, вопросы к преподавателю — на наше усмотрение): приложения вне лимита 8–12 стр.; отчёт = PDF из docs/report.md (build_pdf.py, A4, 11 pt, IEEE)

## Шаг 7. Слайды (docs/slides_outline.md)
- [x] План 10 слайдов (сжимается до 8) с источниками материала, без чисел
- [ ] Уточнить длительность презентации
- [~] docs/slides.html → PDF (build_pdf.py): 10 слайдов, числа из results/*, заголовки-выводы и слайды 9–10 = TODO (2026-12-11)

## Шаг 8. Финал вместе с A
Чек-лист сдачи. Отмечаем вдвоём. (A) / (B) — кто отвечает, (A+B) — вместе.

### 8.1 До начала финала
- [x] (A+B) TeamName = `MQTT` (A согласилась 2026-12-12) → CAD_MiniProject_P13_MQTT_Report.pdf и т.д.
- [x] Вопросы к преподавателю — на наше усмотрение (B, 2026-12-11). Наши правила: приложения вне лимита 8–12 стр.; презентация ~10 мин (10 слайдов); формат — PDF из build_pdf.py; Code.zip ≤ 30 МБ, Demo.mp4 ≤ 4 мин и ≤ 100 МБ; прил. D = текст scope statement, который A отправила 2026-12-06 (как «scope as submitted», не как одобрение)
- [x] (A+B) Дедлайн сдачи: решают A и B сами (2026-12-14), в отчёт не входит
- [x] (A+B) Дедлайн и кто именно загружает файлы: B или A, решают сами (2026-12-14)

### 8.2 Сведение результатов (заморозка данных)
- [ ] (A) Больше никаких новых прогонов; results.csv, connect.csv, flood.csv финальные
- [x] (B) Чистый прогон из свежего клона: `git clone …`, venv, датасет в archive/, `ml/train.py`, `ml/plots.py` (2026-12-10, коммит ffd2e6a; повторить после заморозки данных)
- [x] (B) Числа в metrics.json и summary.csv совпадают с закоммиченными: все метрики качества совпали, отличается только время обучения/инференса (2026-12-10)
- [ ] (A+B) Каждое число в отчёте и на слайдах найдено в results/* (пройтись по тексту, отметить источник)
- [ ] (A+B) Каждый рисунок в отчёте = файл из results/figures/ или evidence/, у каждого есть номер, подпись и ссылка в тексте
- [ ] (A+B) git tag финальной версии: `git tag -a submission -m "submitted version" && git push --tags`

### 8.3 Report.pdf: CAD_MiniProject_P13_<TeamName>_Report.pdf
- [~] Сборка: docs/report.md → submission/…_Report.pdf (docs/build_pdf.py, Chrome). 2026-12-14: разделы A перенесены; сокращено: титул + текст + References = 12 стр. (без пометок TODO/DRAFT), приложения с 13-й. Сокращения: абзац воспроизведения в разд. 3 (предложение A), рисунки 2–3 в ряд, убран рисунок F1 (дублирует Table 4), сжаты 1, 6.3, 6.4, 7, 8
- [~] 6.3 и 6.4 написаны ИИ по просьбе B (2026-12-11), ждут проверки B
- [x] Нумерация в report.md: 1 Intro … 8 Conclusion; Fig. 1 лаборатория, 2–4 стоимость, 5 ML; Table 1 атаки, 2 атака×этап, 3 стоимость, 4 ML (2026-12-14)
- [ ] 12 разделов в порядке курса (docs/report_skeleton.md)
- [x] 8–12 страниц, шрифт 11–12 pt (12 стр. с титулом, 11 pt; проверено 2026-12-14 сборкой без пометок)
- [ ] Abstract ≤ 150 слов (посчитать)
- [ ] Нет TODO, пустых заголовков, «[?]» в ссылках
- [ ] References в IEEE; каждый источник процитирован в тексте и прочитан кем-то из нас
- [ ] Приложения: таблица вклада A/B в %, AI-use statement (A и B, на основе AI_USE.md), ссылка на репозиторий + тег, scope approval
- [ ] (B) Вычитка языка с ИИ: только язык, смысл не меняется; разделы A — с её согласия; записать в AI_USE.md
- [ ] (A+B) Каждый прочитал весь отчёт целиком
- [ ] PDF открывается, рисунки читаются при печати

### 8.4 Slides.pdf: CAD_MiniProject_P13_<TeamName>_Slides.pdf
- [x] 8–10 слайдов по docs/slides_outline.md; числа только из results/* (10 слайдов, заголовки 6–7 от A, 8 — ИИ, 2026-12-14)
- [ ] Прогон презентации вслух с таймером (~10 мин, наше решение)
- [ ] Кто какие слайды рассказывает

### 8.5 Code.zip: CAD_MiniProject_P13_<TeamName>_Code.zip
- [ ] Собрать из git по тегу, чтобы туда попало только закоммиченное:
      `git archive --format=zip -o CAD_MiniProject_P13_<TeamName>_Code.zip submission`
- [~] Пробная сборка по HEAD (2026-12-10): 28 МБ, секретов нет (только *.example и make_passwd.sh); повторить по тегу. Проверить, что секретов нет: `unzip -l …Code.zip | grep -iE "\.key|\.pem|passwd$|\.env$|secrets/[^.]*$"` → пусто (только *.example)
- [ ] Нет датасета (archive/), models/, .venv/; размер в лимите
- [x] README: как поднять лабораторию (lab/README.md), как скачать MQTTset (ссылка Kaggle), как запустить ml/, как собрать PDF (2026-12-11)
- [x] (A) проверяет, что lab/ поднимается по README на чистой машине/VM — [x] 2026-12-12, evidence/2026-12-12_clean_machine_test.txt; (B) то же для ml/ — [x] 2026-12-14: чистый клон, новый .venv из requirements.txt, train.py + plots.py → metrics.json совпадает полностью, кроме времени обучения/предсказания

### 8.6 Demo.mp4: CAD_MiniProject_P13_<TeamName>_Demo.mp4
- [~] Сценарий: docs/demo_script.md, команды проверены A 2026-12-12; записывает A
- [ ] Длительность и размер в лимите; звук/подписи понятны
- [ ] В кадре нет личных данных, реальных паролей, токенов
- [ ] Файл проигрывается после скачивания

### 8.7 Взаимный разбор кода
- [ ] (B) читает lab/ (compose, конфиги, bench/, attack/) и может объяснить, что делает каждый этап — гайд: docs/code_walkthrough.md
- [ ] (A) читает ml/ (explore, train, plots) и может объяснить проверку утечки и три test-набора
- [ ] Вопросы друг другу записать; найденные ошибки исправить до тега submission

### 8.8 AI use
- [ ] (A и B) колонка «Что я проверил» в AI_USE.md заполнена во всех строках
- [ ] AI-use statement в приложении соответствует AI_USE.md (перечислены все разделы, где писал ИИ)
- [ ] Нет ссылок на непрочитанные статьи

### 8.9 Загрузка
- [ ] 4 файла с правильными именами (TeamName одинаковый везде)
- [ ] Загружено до дедлайна; оба проверили, что система приняла файлы

## Совместная работа
- [x] Git-репозиторий github.com/BaYa06/final-security, CLAUDE.md с контекстом для Claude у A (2026-12-06)
- [x] A клонирует репозиторий и проверяет, что её Claude читает CLAUDE.md
