# P13 MQTT-Lock: securing an IoT broker

Mini-project for the course Cyber Attacks and Defences.

## Layout
- `ml/` – ML part (dataset exploration, training, plots); dependencies in `ml/requirements.txt`
- `results/` – measurement results (`results.csv`, `setup.md`), metrics and figures
- `evidence/` – screenshots, logs, captures from the lab
- `docs/` – report skeleton, slides outline, related work table
- `data/` – MQTTset dataset (not committed, see `.gitignore`)
- `models/` – trained models (not committed)

## results.csv format (agreed with A)
Columns in order: `stage,run,latency_ms,cpu_percent,notes`.
`stage` is one of: baseline, auth, acl, tls, mtls, limits. At least 3 runs per stage.
Dot as decimal separator, UTF-8. Rows with `notes=EXAMPLE_REMOVE` are templates and are ignored by `ml/plots.py`.
`latency_ms` is the mean per run excluding the first 10 messages (warm-up); raw files keep all messages.
Stages are cumulative. Connection time is in `results/connect.csv` (`stage,run,connect_ms,notes`). Full rules: `CLAUDE.md`.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r ml/requirements.txt
```
On macOS xgboost also needs OpenMP: `brew install libomp`.

Dataset (not in git, ~8.9 GB): download MQTTset from Kaggle
(https://www.kaggle.com/datasets/cnrieiit/mqttset) and unpack it into `archive/`,
so that these files exist:
- `archive/Data/FINAL_CSV/train70_reduced.csv`
- `archive/Data/FINAL_CSV/test30_reduced.csv`

## Run
```bash
.venv/bin/python ml/explore.py archive/Data/FINAL_CSV/train70_reduced.csv  # dataset overview
.venv/bin/python ml/train.py    # models -> results/metrics.json, results/confusion_*.png, models/
.venv/bin/python ml/plots.py    # figures -> results/figures/, results/summary.csv, results/summary.md
```

## Report and slides PDF
Text: `docs/report.md`, slides: `docs/slides.html`. Needs Google Chrome (macOS path in `docs/build_pdf.py`)
and the `markdown` package (in `ml/requirements.txt`).
```bash
.venv/bin/python docs/build_pdf.py            # -> submission/CAD_MiniProject_P13_MQTT_{Report,Slides}.pdf
.venv/bin/python docs/build_pdf.py --final    # refuses while TODO/DRAFT is left in the text
```
