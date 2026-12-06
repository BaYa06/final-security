# Slides outline: P13 MQTT-Lock: securing an IoT broker

Имя файла при сдаче: `CAD_MiniProject_P13_<TeamName>_Slides.pdf`.
План на 10 слайдов (можно сжать до 8: объединить 3+4 и 7+8).
Чисел здесь нет: их берём только из results/summary.md и results/metrics.json после финальных прогонов.
TODO: уточнить у преподавателя длительность презентации (сейчас считаю ~1 мин на слайд).

| # | Слайд | Что показать | Откуда материал | Кто |
|---|---|---|---|---|
| 1 | Title | Название проекта, команда, курс, дата | report_skeleton.md → 1 | B |
| 2 | Problem | Почему брокер MQTT по умолчанию уязвим, к чему это ведёт в IoT; цель проекта (1 строка) | Отчёт → 3 Introduction; 1–2 ссылки из related_work_table.md | B |
| 3 | Lab | Схема лаборатории: брокер Mosquitto в Docker, клиенты, атакующий | Рисунок из отчёта → 5; docker-compose от A | A |
| 4 | Attacks | Какие атаки воспроизвели на baseline, 1 доказательство (скриншот/лог) | evidence/; отчёт → 6 | A |
| 5 | Countermeasures | Лестница этапов baseline → auth → acl → tls → mtls → limits; таблица атака × защита | Отчёт → 7.1–7.6 | A |
| 6 | Results: attacks | Какие атаки закрыты на каком этапе (таблица ✓/✗) | Отчёт → 8.2 | A |
| 7 | Results: cost | Графики latency и CPU по этапам | results/figures/stage_latency_ms.png, stage_cpu_percent.png | A или B |
| 8 | ML detection | Данные и модели в 1 строку; график F1-macro; 1 confusion matrix (худший класс) | results/figures/ml_f1_macro.png, results/confusion_multiclass_*_official.png | B |
| 9 | Lessons & limits | 2–3 вывода и 2–3 ограничения (утечка в MQTTset, Docker на одном хосте, число прогонов) | Отчёт → 9 Discussion (писать после него) | вместе |
| 10 | Conclusion | Ответы на вопросы проекта, future work, ссылка на репозиторий / демо | Отчёт → 10; Demo.mp4 | вместе |

## Правила оформления
- Один главный посыл на слайд, он же заголовок слайда (утверждение, а не тема), пишем после получения результатов.
- Рисунки берём готовые из results/figures/ (PNG 200 dpi), не перерисовываем.
- На слайде с ML обязательно указать, на каком test-наборе число (official / unseen / unambiguous).
- Ссылки на источники мелким шрифтом внизу слайда, в формате IEEE как в отчёте.
- Запасные слайды (после 10, не показывать без вопроса): таблица по классам из metrics.json, проверка утечки.
