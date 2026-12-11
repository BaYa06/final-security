# Разбор кода для защиты (план 8.7): lab/ и ml/

Гайд-помощник (ИИ, 2026-12-11). Читай код рядом, файл за файлом; отмечай [x], когда можешь объяснить сам,
не глядя сюда. На защите спрашивают про код, а не про этот файл.

## Часть 1. lab/ (писала A, B должен понимать)

### Как всё связано
- [ ] `lab/docker-compose.yml`: два контейнера, `mosquitto` и `sensors`, в сети 172.28.0.0/24.
  Конфиг брокера выбирается переменной `STAGE`: монтируется `broker/config/${STAGE}.conf` как mosquitto.conf.
  Порт брокера открыт только на 192.168.128.10 (лабораторная сеть), `MQTT_PORT` 1883 или 8883.
- [ ] `lab/.env.example`: какие переменные менять для этапов tls/mtls/limits (порт 8883, `MQTT_TLS=1`, `MQTT_CLIENT_CERTS=1`).

### Конфиги этапов (`lab/broker/config/`), каждый следующий включает предыдущий
| Файл | Ключевые строки | Что закрывает |
|---|---|---|
| baseline.conf | `allow_anonymous true`, порт 1883 | ничего (намеренно) |
| auth.conf | `allow_anonymous false`, `password_file` | анонимный доступ |
| acl.conf + `acl` | `acl_file`; `pattern write sensors/%u/telemetry`; команды клапану только у `controller` | подмену данных, команды от чужих учёток, чтение $SYS |
| tls.conf | `listener 8883`, `cafile/certfile/keyfile`, `tls_version tlsv1.2` | перехват паролей и данных в сети, поддельный брокер |
| mtls.conf | `require_certificate true`, `use_identity_as_username true` | вход по украденному паролю без сертификата |
| limits.conf | `max_connections 20`, `max_packet_size 1024`, `max_queued_messages 100`, `max_inflight_messages 20` | исчерпание ресурсов, большие пакеты |

- [ ] Почему в `acl` есть `%u`? (подставляется имя пользователя → каждый датчик пишет только в свой топик)
- [ ] Почему в mtls пароль не используется? (имя берётся из CN сертификата)
- [ ] Почему `tls_version tlsv1.2`, а в evidence согласован TLSv1.3? (это минимальная версия; проверь в доке Mosquitto или спроси A)

### Скрипты (`lab/scripts/`)
- [ ] `make_creds.sh`: случайные пароли устройствам (`openssl rand -hex 16`) + специально слабый `operator:sunshine` для теста brute force; не перезаписывает существующий файл.
- [ ] `make_passwd.sh`: хеширует пароли утилитой `mosquitto_passwd` из того же образа брокера; владелец uid 1883 (пользователь mosquitto в контейнере).
- [ ] `install_acl.sh`: копия ACL с правами брокера (`acl.installed`, не в git).
- [ ] `make_certs.sh`: свой CA (ключ в secrets/) и сертификат брокера с subjectAltName = IP 192.168.128.10 — иначе клиент не примет сертификат по IP.
- [ ] `make_client_certs.sh`: по сертификату на каждую учётку, CN = имя пользователя, `extendedKeyUsage=clientAuth`.
- [ ] `limits_firewall.sh`: iptables в цепочке DOCKER-USER, только на интерфейсе лаборатории: не более 20 новых соединений/мин и 32 kB/s с одного IP. Почему первое правило «пакеты/с» не сработало? (в одном TCP-пакете много MQTT-сообщений — см. results/setup.md)

### Датчики (`lab/sensors/sensor.py`)
- [ ] 5 потоков-датчиков публикуют JSON раз в секунду в `sensors/<id>/telemetry`, QoS 0.
- [ ] `actuator()`: клапан подписан на `actuators/valve-01/cmd`, выполняет команду и публикует состояние (retain).
- [ ] Пароль берётся из смонтированного файла; при TLS проверяется сертификат брокера, при mTLS добавляется свой.

### Замеры (`lab/bench/`)
- [ ] `measure.py`: подписчик и издатель на одном хосте (одни часы → не нужна синхронизация); 10 msg/s, 60 с;
  задержка = время приёма − `ts` в сообщении; первые 10 сообщений не входят в среднее (прогрев), raw хранит все.
  CPU: `psutil` процесса mosquitto раз в секунду (PID через `docker inspect`). Не даёт записать один stage/run дважды.
- [ ] `connect_time.py`: 5 прогревочных + 50 замеренных подключений; новый клиент каждый раз (полный TLS handshake);
  `connect_ms` = от `connect()` до CONNACK, `sock_ms` = до готовности сокета.
- [ ] `recompute_warmup.py`: пересчитывает latency из raw, если правило прогрева изменится.

### Атаки (`lab/attack/`, запускались с Kali)
- [ ] `flood.py`: публикация с заданной частотой; жёсткие лимиты scope (≤ 2000 msg/s, ≤ 60 с, только 192.168.128.10).
- [ ] `bruteforce.py`: перебор паролей по словарю, ≤ 10 попыток/с и ≤ 1000 слов; успех = CONNACK без ошибки.
- [ ] Зачем проверки scope в коде? (атака не может уйти за согласованные адрес и интенсивность)

## Часть 2. ml/ (твой код)

### `ml/explore.py`
- [ ] Для каждого CSV: размер, тип/пропуски/число уникальных значений по колонкам, константные колонки,
  текстовые колонки с примерами, число дубликатов, распределение классов.
- [ ] Почему `low_memory=False`? (иначе pandas угадывает тип по кускам, hex-колонки получают разные типы)

### `ml/train.py`
- [ ] `clean()`: удаляет `mqtt.msg`; 4 hex-колонки → int (`int(x, 16)` читает и "0x18", и "0"); `mqtt.protoname` → 0/1.
- [ ] `load_and_clean()`: константные колонки определяются **только по train** — тест не влияет на предобработку.
- [ ] `leakage_check()`:
  - `in_train`: merge test с уникальными векторами train, `indicator=True` → строка «both» = вектор уже был в train;
  - `ambiguous`: groupby по всем признакам в train+test, `nunique()` метки > 1 → один вектор с разными метками;
  - метки теста используются только чтобы разделить оценку, не для обучения.
- [ ] `make_models()`: StandardScaler нужен только LR (деревьям масштаб не важен); RF 100 деревьев, XGBoost 200; seed 42.
- [ ] `evaluate()`: accuracy, precision/recall/F1 macro и по классам; FPR по классам one-vs-rest;
  `false_alarm_rate_legitimate` = доля легитимных строк, принятых за любую атаку (главное для IDS).
- [ ] `save_confusion()`: матрица нормирована по строкам — классы отличаются по размеру в ~270 раз.
- [ ] `main()`: две постановки (binary: legitimate / attack), LabelEncoder (XGBoost хочет метки 0..k−1),
  обучение один раз, затем оценка на трёх масках: official / unseen (`~in_train`) / unambiguous (`~ambiguous`).
- [ ] Почему unseen почти целиком dos? (у dos только 31.2 % строк есть в train, у legitimate 98.43 % — metrics.json)

### `ml/plots.py`
- [ ] Читает results.csv, connect.csv, flood.csv, metrics.json; отбрасывает строки `EXAMPLE_REMOVE`, неизвестные этапы, нечисловые значения (и пишет об этом).
- [ ] Среднее и выборочное SD (ddof=1, n = 3 прогона) по этапам; графики с точками отдельных прогонов.
- [ ] Пишет results/figures/*.png, summary.csv, summary.md.

### `docs/build_pdf.py`
- [ ] Markdown → HTML (пакет `markdown`), подписи рисунков из alt-текста, печать в PDF через Chrome headless.
- [ ] `--final` не даёт собрать PDF, пока в тексте есть TODO или DRAFT.

## Вопросы друг другу (план 8.7)
- [ ] B → A: … (запиши свои вопросы при чтении lab/)
- [ ] A → B: …
