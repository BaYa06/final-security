"""Summarise A's broker measurements and the ML metrics into figures and tables.

Reads  results/results.csv  (stage,run,latency_ms,cpu_percent,notes)
       results/connect.csv  (stage,run,connect_ms,notes; notes has sock_ms=...)
       results/flood.csv    (same columns as results.csv; notes has flood_rate=, scenario=, fw=)
       results/metrics.json (written by ml/train.py)
Writes <out>/figures/*.png, <out>/summary.csv, <out>/summary.md

Usage:
    python ml/plots.py
    python ml/plots.py --results other.csv --connect other_c.csv --out /tmp/test   # for testing
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save PNGs without opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
STAGES = ["baseline", "auth", "acl", "tls", "mtls", "limits"]  # agreed order with A
MIN_RUNS = 3
EXAMPLE_TAG = "EXAMPLE_REMOVE"

# Colours from the dataviz reference palette: one series -> one hue, no legend needed
SERIES = ["#257de0", "#f47230", "#00b894"]
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e5e5e5"

METRICS = {"latency_ms": "Latency (ms)", "cpu_percent": "Broker CPU (%)"}
# sock_ms (TCP + TLS handshake) is part of connect_ms; it goes to the table, not to a figure
CONNECT_METRICS = {"connect_ms": "Connect time to CONNACK (ms)", "sock_ms": "Socket ready (ms)"}
CONNECT_PLOTTED = ["connect_ms"]


def load_results(path, metrics):
    """Return clean rows plus a list of human-readable problems."""
    columns = ["stage", "run", *[m for m in metrics if m != "sock_ms"], "notes"]
    empty = pd.DataFrame(columns=list(dict.fromkeys(columns + list(metrics))))  # no duplicate names
    problems = []
    if not path.exists():
        return empty, [f"{path} not found"]

    df = pd.read_csv(path, dtype={"notes": str})
    if list(df.columns) != columns:
        problems.append(f"{path.name}: columns are {list(df.columns)}, expected {columns}")
        missing = [c for c in columns if c not in df.columns]
        if missing:
            return empty, problems
    if "sock_ms" in metrics:
        # notes look like "n=50;...;sock_ms=9.897"
        df["sock_ms"] = df["notes"].str.extract(r"sock_ms=([^;]+)", expand=False)

    # Template rows must never reach a figure
    is_example = df["notes"].fillna("").str.contains(EXAMPLE_TAG)
    if is_example.any():
        problems.append(f"ignored {is_example.sum()} {EXAMPLE_TAG} row(s)")
    df = df[~is_example].copy()

    unknown = sorted(set(df["stage"]) - set(STAGES))
    if unknown:
        problems.append(f"ignored rows with unknown stage(s): {unknown}")
        df = df[df["stage"].isin(STAGES)]

    # A typo like "12,5" becomes NaN here instead of crashing; report it
    for col in metrics:
        before = df[col].notna().sum()
        df[col] = pd.to_numeric(df[col], errors="coerce")
        bad = before - df[col].notna().sum()
        if bad:
            problems.append(f"{path.name}: {bad} non-numeric value(s) in {col} ignored")
    return df, problems


def summarise(df, metrics):
    # Sample std (ddof=1): runs are a sample of possible runs; NaN when n=1
    rows = []
    for stage in STAGES:
        part = df[df["stage"] == stage]
        row = {"stage": stage}
        for col in metrics:
            # n per metric: a non-numeric value removes one run from this metric only
            row[f"{col}_n"] = int(part[col].notna().sum())
            row[f"{col}_mean"] = part[col].mean()
            row[f"{col}_std"] = part[col].std(ddof=1)
        rows.append(row)
    return pd.DataFrame(rows)


def style_axes(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(TEXT_2)
    ax.tick_params(colors=TEXT_2)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def plot_stage_metric(df, summary, col, label, path):
    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(STAGES))
    means = summary[f"{col}_mean"].to_numpy()
    stds = summary[f"{col}_std"].to_numpy()

    ax.bar(x, np.nan_to_num(means), width=0.45, color=SERIES[0])
    ax.errorbar(x, means, yerr=stds, fmt="none", ecolor=TEXT, capsize=4, linewidth=1)
    # Individual runs: with only ~3 runs the reader should see the raw points
    for i, stage in enumerate(STAGES):
        vals = df.loc[df["stage"] == stage, col].dropna()
        ax.scatter(np.full(len(vals), i), vals, s=14, color="white",
                   edgecolors=TEXT, linewidths=0.8, zorder=3)

    top = np.nanmax(means + np.nan_to_num(stds)) if np.isfinite(means).any() else 1
    for i, (m, n) in enumerate(zip(means, summary[f"{col}_n"])):
        if np.isnan(m):
            ax.text(i, top * 0.02, "no data", ha="center", va="bottom",
                    color=TEXT_2, fontsize=9, style="italic")
        else:
            ax.text(i, top * 1.04, f"{m:.2f}\nn={n}", ha="center", va="bottom",
                    color=TEXT, fontsize=8)

    ax.set_xticks(x, STAGES)
    ax.set_xlabel("Hardening stage (cumulative)", color=TEXT)
    ax.set_ylabel(label, color=TEXT)
    ax.set_ylim(0, top * 1.25)
    ax.set_title(f"{label} by stage: mean ± 1 SD, dots = runs", color=TEXT, fontsize=11)
    style_axes(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def load_flood(path):
    """flood.csv rows with the key=value pairs from notes as their own columns."""
    if not path.exists():
        return None
    df = pd.read_csv(path, dtype={"notes": str})
    notes = df["notes"].fillna("").map(
        lambda n: dict(kv.split("=", 1) for kv in n.split(";") if "=" in kv))
    df = df.join(pd.DataFrame(list(notes), index=df.index))
    df["flood_rate"] = pd.to_numeric(df.get("flood_rate"), errors="coerce")
    for col in ("scenario", "fw"):
        if col not in df:
            df[col] = np.nan
    return df


def plot_flood_panels(x_labels, df, title, xlabel, path):
    """Two panels side by side (latency, CPU): different units never share an axis."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    x = np.arange(len(df))
    for ax, (col, label) in zip(axes, METRICS.items()):
        bars = ax.bar(x, df[col], width=0.45, color=SERIES[0])
        ax.bar_label(bars, fmt="%.2f", fontsize=8, color=TEXT, padding=2)
        ax.set_xticks(x, x_labels)
        ax.set_xlabel(xlabel, color=TEXT)
        ax.set_ylabel(label, color=TEXT)
        ax.set_ylim(0, df[col].max() * 1.2)
        style_axes(ax)
    fig.suptitle(title + " (one run per bar)", color=TEXT, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def flood_figures(df, figs):
    """Rate sweep on baseline, and the compromised-device scenario. Returns md lines."""
    md = []
    sweep = df[df["scenario"].isna() & df["flood_rate"].notna()].sort_values("flood_rate")
    if len(sweep):
        labels = [f"{int(r)}" for r in sweep["flood_rate"]]
        plot_flood_panels(labels, sweep, "Probe latency and broker CPU under flood, stage "
                          + "/".join(sweep["stage"].unique()), "Flood rate (msg/s)",
                          figs / "flood_rate_sweep.png")
    comp = df[df["scenario"] == "compromised_device"]
    if len(comp):
        # Label only from the data: stage, run and firewall rule if notes give it
        labels = [f"{r.stage} run {r.run}" + (f"\nfw={r.fw}" if isinstance(r.fw, str) else "")
                  for r in comp.itertuples()]
        plot_flood_panels(labels, comp, "Flood from a compromised device at "
                          + "/".join(f"{int(v)}" for v in comp["flood_rate"].unique()) + " msg/s",
                          "Stage / run", figs / "flood_compromised_device.png")
    cols = ["stage", "run", "flood_rate", "scenario", "fw", "latency_ms", "cpu_percent"]
    md += ["## Flood tests (from flood.csv, one run per row)", "",
           "Conditions: results/setup.md. Rows without scenario: rate sweep.", "",
           to_md(df[cols], 2), ""]
    return md


def load_ml(path):
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def ml_table(report):
    rows = []
    for task, models in report["results"].items():
        for model, entry in models.items():
            for test_set, m in entry.items():
                if not isinstance(m, dict):
                    continue  # timing fields are plain numbers
                rows.append({"task": task, "model": model, "test_set": test_set,
                             "n": m["n"], "accuracy": m["accuracy"],
                             "f1_macro": m["f1_macro"],
                             "false_alarm_rate": m["false_alarm_rate_legitimate"],
                             "train_time_s": entry["train_time_s"],
                             "inference_us_per_row": entry["inference_us_per_row"]})
    return pd.DataFrame(rows)


def plot_ml(table, path):
    tasks = list(table["task"].unique())
    sets = list(table["test_set"].unique())
    fig, axes = plt.subplots(1, len(tasks), figsize=(10, 4.6), sharey=True)
    axes = np.atleast_1d(axes)
    width = 0.8 / len(sets)
    for ax, task in zip(axes, tasks):
        part = table[table["task"] == task]
        models = list(part["model"].unique())
        x = np.arange(len(models))
        for j, s in enumerate(sets):
            vals = [part[(part.model == m) & (part.test_set == s)]["f1_macro"].iloc[0]
                    for m in models]
            # 2px-ish gap between neighbouring bars keeps them readable
            bars = ax.bar(x + (j - (len(sets) - 1) / 2) * width, vals, width * 0.9,
                          color=SERIES[j], label=s)
            ax.bar_label(bars, fmt="%.3f", fontsize=6, color=TEXT, padding=2)
        ax.set_xticks(x, models)
        ax.set_title(task, color=TEXT, fontsize=11)
        ax.set_ylim(0, 1.1)
        style_axes(ax)
    axes[0].set_ylabel("F1-macro (0–1)", color=TEXT)
    # Legend above the panels so it never covers bars
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="test set", ncol=len(sets), frameon=False,
               loc="upper center", bbox_to_anchor=(0.5, 0.93))
    fig.suptitle("ML models on MQTTset (train70/test30 _reduced)", color=TEXT)
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def to_md(df, digits):
    """Markdown table without the extra 'tabulate' dependency."""
    def fmt(v):
        if isinstance(v, float):
            return "–" if np.isnan(v) else f"{v:.{digits}f}"
        return str(v)
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=ROOT / "results/results.csv")
    ap.add_argument("--connect", type=Path, default=ROOT / "results/connect.csv")
    ap.add_argument("--flood", type=Path, default=ROOT / "results/flood.csv")
    ap.add_argument("--metrics", type=Path, default=ROOT / "results/metrics.json")
    ap.add_argument("--out", type=Path, default=ROOT / "results")
    args = ap.parse_args()
    figs = args.out / "figures"
    figs.mkdir(parents=True, exist_ok=True)

    df, problems = load_results(args.results, METRICS)
    cdf, cproblems = load_results(args.connect, CONNECT_METRICS)
    problems += cproblems
    summary = summarise(df, METRICS)
    csummary = summarise(cdf, CONNECT_METRICS)

    # Say exactly what is still missing, so it can be sent to A
    for table, metrics in ((summary, METRICS), (csummary, CONNECT_METRICS)):
        for _, r in table.iterrows():
            for col in metrics:
                n = r[f"{col}_n"]
                if n == 0:
                    problems.append(f"stage '{r['stage']}': no {col} values")
                elif n < MIN_RUNS:
                    problems.append(f"stage '{r['stage']}': {n} {col} value(s), need >= {MIN_RUNS}")

    md = ["# Summary", "",
          f"Sources: `{args.results.name}`, `{args.connect.name}`. Mean ± sample SD (ddof=1) over runs.", ""]
    has_main = summary["latency_ms_n"].sum() > 0
    has_connect = csummary["connect_ms_n"].sum() > 0
    if has_main:
        for col, label in METRICS.items():
            plot_stage_metric(df, summary, col, label, figs / f"stage_{col}.png")
        md += ["## Message latency and broker CPU by stage", "", to_md(summary, 3), ""]
    if has_connect:
        for col in CONNECT_PLOTTED:
            plot_stage_metric(cdf, csummary, col, CONNECT_METRICS[col], figs / f"stage_{col}.png")
        md += ["## Connect time by stage", "",
               "connect_ms: connect() call to CONNACK; sock_ms: until socket ready "
               "(TCP + TLS handshake), part of connect_ms. See results/setup.md.", "",
               to_md(csummary, 3), ""]
    if has_main or has_connect:
        # One row per stage, all measurements side by side
        summary.merge(csummary, on="stage").to_csv(args.out / "summary.csv", index=False)
    else:
        problems.append("no real measurement rows: stage figures and summary.csv not written")

    flood = load_flood(args.flood)
    if flood is None:
        problems.append(f"{args.flood} not found: flood figures skipped")
    else:
        md += flood_figures(flood, figs)

    report = load_ml(args.metrics)
    if report is None:
        problems.append(f"{args.metrics} not found: ML figure skipped")
    else:
        table = ml_table(report)
        plot_ml(table, figs / "ml_f1_macro.png")
        md += ["## ML models (from metrics.json)", "",
               to_md(table, 4), ""]

    md += ["## Problems / missing data", ""] + [f"- {p}" for p in problems or ["none"]]
    (args.out / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print("Problems / missing data:")
    for p in problems or ["none"]:
        print("  -", p)
    print(f"Wrote {figs}/, {args.out / 'summary.md'}")


if __name__ == "__main__":
    main()
