#!/usr/bin/env python3
"""Recompute latency_ms and p95 in results CSVs from raw files, excluding warm-up messages."""
import csv, os, re, statistics, sys

WARMUP = 10  # agreed with B: first 10 messages of each run are excluded

def raw_path(out, stage, run):
    # same naming rule as bench/measure.py
    prefix = os.path.splitext(os.path.basename(out))[0]
    name = f"{stage}_run{run}.csv" if prefix == "results" else f"{prefix}_{stage}_run{run}.csv"
    return os.path.join(os.path.dirname(out), "raw", name)

for out in sys.argv[1:]:
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    for r in rows:
        values = [float(x["latency_ms"]) for x in csv.DictReader(open(raw_path(out, r["stage"], r["run"])))]
        stats = values[WARMUP:]
        old = r["latency_ms"]
        r["latency_ms"] = f"{statistics.mean(stats):.2f}"
        p95 = statistics.quantiles(stats, n=20)[18]
        notes = re.sub(r"p95_ms=[^;]*", f"p95_ms={p95:.2f}", r["notes"])
        notes = re.sub(r";?warmup=\d+", "", notes)
        r["notes"] = notes.replace(f"p95_ms={p95:.2f}", f"p95_ms={p95:.2f};warmup={WARMUP}")
        print(f"{out}: {r['stage']} run {r['run']}: latency {old} -> {r['latency_ms']}")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["stage", "run", "latency_ms", "cpu_percent", "notes"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
