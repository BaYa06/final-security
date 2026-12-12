# AI use log (часть B)

Инструмент: Claude Code (модель Claude Opus 5.5).
Формат: дата | что сделал ИИ | что проверил я (заполняю сам).

| Дата | Что сделал ИИ | Что проверил я |
|---|---|---|
| 2026-12-05 | Создал структуру папок, plan.md, AI_USE.md, README.md, .gitignore, шаблон results/results.csv с примерами EXAMPLE_REMOVE | TODO |
| 2026-12-05 | Шаг 1: создал .venv, ml/requirements.txt с закреплёнными версиями, установил пакеты; проверка импорта: pandas, scikit-learn, matplotlib, seaborn, joblib OK, xgboost не загружается без libomp | TODO |
| 2026-12-05 | Шаг 1: после установки libomp (сделал я) проверил: xgboost 3.4.1 импортируется и обучается на тестовых случайных данных | TODO |
| 2026-12-05 | Шаг 2: добавил archive/ в .gitignore; написал ml/explore.py, запустил на train70/test30 (полные и _reduced); разовая проверка пересечения train/test для _reduced: 66.9% строк test есть в train, 1130 векторов признаков с >1 меткой | TODO |
| 2026-12-05 | Шаг 3: написал ml/train.py (очистка, LR/RF/XGBoost, бинарная и многоклассовая, оценка на official и unseen test, метрики, confusion PNG, модели); запускал дважды, результаты совпали; лог в results/train_log.txt. Разовая проверка (не в скрипте): 35.3% строк test имеют вектор признаков с >1 меткой, на них 7383 из 7808 ошибок RF multiclass | TODO |
| 2026-12-05 | Шаг 3 (доп.): в train.py добавлена оценка на однозначных строках (unambiguous), перезапуск, official/unseen числа не изменились | TODO |
| 2026-12-05 | Шаг 4: веб-поиск; создал каркас docs/related_work_table.md: только библиография 2 обязательных статей, ссылки на открытый текст, 3 кандидата 2022+ и 1 запасной (помечены "не проверено мной"), ссылка на статью MQTTset. Содержание статей не заполнял | TODO |
| 2026-12-05 | Шаг 5: написал ml/plots.py (latency/CPU по этапам: mean ± SD + точки прогонов; ML F1-macro по моделям и test-наборам; summary.csv/md; список недостающих данных). Тест на фейковом CSV в scratchpad нашёл ошибку подсчёта n при битом значении, исправлено; фейковые файлы удалены. Запуск на реальном results.csv: данных A пока нет, построен только ML-график | TODO |
| 2026-12-05 | Шаг 6: создал каркас docs/report_skeleton.md: 12 разделов, ориентир по объёму, источники материала, чек-листы; в Evaluation и Discussion только заголовки и вопросы-подсказки, без выводов и чисел | TODO |
| 2026-12-05 | Шаг 7: создал docs/slides_outline.md: 10 слайдов, для каждого что показать, откуда материал, кто делает; без чисел | TODO |
| 2026-12-06 | Проверил p13-results/ от A: формат results.csv верный, сверил latency_ms и p95 с raw/*.csv (совпадают; latency_ms = среднее по 600 сообщениям, включая первое 15–24 мс), пробный прогон plots.py во временную папку (работает, не хватает 5 этапов) | TODO |
| 2026-12-06 | По моей просьбе скопировал файлы A из p13-results/ в results/ (results.csv заменил шаблон, + setup.md, versions.md, raw/), сверил побайтно (cmp/diff), удалил p13-results/; запустил plots.py: построены графики baseline, summary.csv/md | TODO |
| 2026-12-06 | Создал CLAUDE.md (контекст и правила для Claude у A), git init, первый коммит и push в github.com/BaYa06/final-security по моей команде | TODO |
| 2026-12-06 | По моему подтверждению записал договорённости с A в CLAUDE.md, README, plan.md, report_skeleton.md: кумулятивные этапы, прогрев 10 сообщений, формат connect.csv, flood.csv, lab/, владельцы файлов в results/ | TODO |
| 2026-12-06 | A: пошагово помог установить Ubuntu и Kali в UTM, настроить сеть Host Only и статические IP | TODO |
| 2026-12-06 | A: написал lab/docker-compose.yml, baseline.conf, auth.conf, sensors/sensor.py, scripts/make_creds.sh и make_passwd.sh | TODO |
| 2026-12-06 | A: написал bench/measure.py (задержка + CPU), recompute_warmup.py, а для Kali flood.py и bruteforce.py с лимитами из scope | TODO |
| 2026-12-06 | A: нашёл свой баг в measure.py (flood-тест перезаписал raw baseline), исправил, baseline переснят | TODO |
| 2026-12-06 | A: составил текст scope statement (адреса и лимиты проверила и отправила я) | TODO |
| 2026-12-06 | A: перенёс лабораторию в lab/, .gitignore для секретов, дал команды коммитов (выполнила я) | TODO |
| 2026-12-06 | A: написал ACL (least privilege), acl.conf, учётку controller; тесты атакующего с паролем operator (команда, подмена, $SYS) | TODO |
| 2026-12-06 | A: разобрал по pcap время Connect→ConnAck при переборе (брокер не замедляет ответы, паузы на стороне клиента) | TODO |
| 2026-12-06 | A: команды для сбора доказательств (tshark → txt), переименовал скриншоты, evidence/README.md | TODO |
| 2026-12-06 | A: написал make_certs.sh (свой CA и сертификат брокера), tls.conf, TLS для датчиков, compose с портом из .env | TODO |
| 2026-12-06 | A: тесты TLS с Kali (nmap, недоверенный сертификат, украденный пароль), разбор записи (alert 48, нет MQTT в открытом виде) | TODO |
| 2026-12-06 | A: написал make_client_certs.sh, mtls.conf (require_certificate, use_identity_as_username), клиентские сертификаты для датчиков | TODO |
| 2026-12-06 | A: тесты mTLS с Kali (украденный пароль без сертификата, поддельный сертификат), разбор причин отказа в логе брокера | TODO |
| 2026-12-06 | A: написал limits.conf и limits_firewall.sh; первое правило (пакеты/с) оказалось неэффективным, заменил на байты/с после замера | TODO |
| 2026-12-06 | A: сценарий «скомпрометированное устройство» (украденный сертификат sensor-05), тесты max_packet_size и max_connections | TODO |
| 2026-12-06 | ИИ (A): написал lab/bench/connect_time.py, команды прогонов connect по 6 этапам, раздел Connect time в setup.md | TODO |
| 2026-12-07 | git pull данных A; сверил results/connect/flood.csv с raw (0 расхождений), проверил отсутствие секретов в git; добавил в plots.py connect.csv и графики flood (тест крайних случаев во временной папке нашёл и исправил ошибку); построил графики по 6 этапам; коммит и push по моей команде | TODO |
| 2026-12-07 | Записал решения (ML офлайн, файл docs/report_A_sections.md для A, распределение 8.x — предложение) в CLAUDE.md, report_skeleton.md, plan.md | TODO |
| 2026-12-07 | Шаг 8: чек-лист сдачи в plan.md (заморозка данных, проверка чисел, 4 файла с именами, Code.zip через git archive + проверка секретов, demo, взаимный разбор кода, AI use); коммит и push по моей команде | TODO |
| 2026-12-08 | Список недостающего по задачам; обновил устаревшие пункты plan.md (results.csv и connect.csv готовы); посмотрел первые 20 значений raw tls/mtls для пункта про прогрев | TODO |
| 2026-12-10 | (B) Отказался снимать правила курса из CLAUDE.md. Чистый клон + новый venv: train.py и plots.py воспроизвели все метрики (отличается только время); пробный Code.zip по HEAD: секретов нет, 28 МБ; создал docs/report_B_sections.md (факты с источниками для 7.7, где лежат данные для 8.3/8.4, таблица F1 по классам, черновик ссылок IEEE; текст не писал); README: датасет и libomp; plan.md: исправил 12→13 константных колонок и 12→18 confusion PNG | TODO |
| 2026-12-10 | (B) Прочитал PDF двух статей (archive/papers/, текст извлечён pypdf во временном окружении) и сделал пересказы со ссылками на страницы/таблицы: docs/reading_alotaibi2024.md, docs/reading_negesse2026.md; наблюдения ИИ отделены от утверждений авторов; авторы статей вписаны в черновик ссылок IEEE; README: ссылка Kaggle; plan.md: TeamName MQTT (ждёт A) | TODO |
| 2026-12-10 | (B) Проверил заполненную мной таблицу related_work_table.md (строки 1–2) по тексту статей: фактических ошибок нет; дал замечания, текст не правил | TODO |
| 2026-12-10 | (B) По моей просьбе поправил в related_work_table.md только фактическую часть: журнал и DOI в колонке Article, H2O и список моделей в Method (Alotaibi), «validation» и «mean per-class error» в Results (Alotaibi); Weak Points и My Notes не трогал | TODO |
| 2026-12-10 | (B) Коммит и push по моей команде: заметки к разделам B, пересказы статей, README (датасет), plan.md | TODO |
| 2026-12-10 | (B) Проверил мои Weak Points и My Notes по статьям и metrics.json (ошибок нет), вставил мой текст в related_work_table.md с двумя правками языка (their study and ours; mean per-class error) | TODO |
| 2026-12-10 | (B) Прочитал PDF Vaccari 2020 (MQTTset), сделал пересказ со ссылками на страницы docs/reading_vaccari2020.md; ссылка IEEE в report_B_sections.md; plan.md: решение о трёх источниках | TODO |
| 2026-12-11 | (B) По моей просьбе написал черновик раздела 7.7 (описание метода, англ.) в report_B_sections.md; факты сверены с ml/train.py и metrics.json; помечен как черновик ИИ | TODO |
| 2026-12-11 | (B) По моей просьбе «сделай задачи сам»: собрал docs/report.md (все разделы по порядку; черновики ИИ: 1 Introduction с RQ1–RQ3, 2 Related work по 3 прочитанным статьям, 5.7, AI-use statement части B; разделы A, 6 Evaluation, 7 Discussion, 8 Conclusion, Abstract — только TODO); docs/build_pdf.py (PDF через Chrome, проверка TODO/DRAFT); docs/slides.html (10 слайдов, числа из results/summary.md и evidence/README.md; заголовки-выводы и слайды 9–10 — TODO); docs/demo_script.md; docs/code_walkthrough.md; README, plan.md, CLAUDE.md; установил markdown 3.11.4 в .venv | TODO |
| 2026-12-11 | (B) Записал решения: вопросы к преподавателю — на наше усмотрение (правила в plan.md); RQ1–RQ3 оставлены; Related work на 3 статьях. Отказался писать 6.3, 6.4, заголовок слайда 8, снимать пометки DRAFT и заполнять «Что я проверил» за меня (правило курса и мои правила 1, 5, 6) | TODO |
| 2026-12-11 | (B) По моей команде убрал из docs/ и plan.md упоминания старого правила «ИИ не пишет разделы 8 и 9»; теперь везде ссылка на правила CLAUDE.md; в AI-use statement вместо «ИИ не писал Evaluation/Discussion» — TODO перечислить разделы, где писал ИИ | TODO |
| 2026-12-11 | (B) По моей просьбе написал разделы 6.3 (стоимость защит) и 6.4 (ML-детекция) в docs/report.md: числа из results/summary.md, metrics.json, flood.csv и evidence/ (число ошибок на неоднозначных строках посчитано из confusion matrix в metrics.json); помечены DRAFT AI; в AI-use statement добавлен список разделов, написанных ИИ; коммит и push по моей команде | TODO |
| 2026-12-11 | (B) По моей просьбе написал разделы 7 Discussion и 8 Conclusion в docs/report.md (по 6.3, 6.4, evidence/ и статьям [1]–[3]); помечены DRAFT AI; AI-use statement дополнен (разделы 7, 8) | TODO |
| 2026-12-11 | (B) По моей просьбе написал Abstract (150 слов, подсчёт wc -w) и слайды 9–10 (по разделам 7–8); помечены DRAFT AI; AI-use statement дополнен | TODO |
| 2026-12-12 | ИИ (A): чинил брокер после переустановки (команды по README), нашёл дыру в make_creds.sh, повторил подмену на baseline, сверил тексты и слайды B с данными, нарисовал docs/fig_lab_architecture.png, собрал факты для разделов A, написал черновик продолжения 4.2 [DRAFT AI] и предложил фактические правки к моим 3, 4, 5, 6.1, 6.2 | TODO |
