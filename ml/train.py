"""Train intrusion-detection models on MQTTset (official train70/test30 _reduced split).

Two tasks: binary (legitimate vs attack) and multiclass (6 classes).
Three test sets: the official test file, its "unseen" part
(rows whose feature vector never appears in train), and its "unambiguous" part
(rows whose feature vector has one label in the data), because the official
split shares many identical rows with train (see leakage check below).

Usage:
    python ml/train.py            # LR + RF + XGBoost
    python ml/train.py --no-xgb   # skip XGBoost
"""
import json
import sys
import time
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")  # save PNGs without opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score,
                             confusion_matrix, precision_recall_fscore_support)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "archive/Data/FINAL_CSV"
TRAIN_CSV = DATA / "train70_reduced.csv"
TEST_CSV = DATA / "test30_reduced.csv"
RESULTS = ROOT / "results"
MODELS = ROOT / "models"

TARGET = "target"
NORMAL = "legitimate"
SEED = 42  # fixed so runs are repeatable

# Hex bit-flag columns: the number itself is meaningful, so parse, don't one-hot
HEX_COLS = ["tcp.flags", "mqtt.conack.flags", "mqtt.conflags", "mqtt.hdrflags"]
# Raw payload: ~35k unique hex strings, lets a model memorise messages; length is in mqtt.len
DROP_COLS = ["mqtt.msg"]


def clean(df):
    df = df.drop(columns=DROP_COLS)
    for col in HEX_COLS:
        # int(x, 16) reads both "0x00000018" and plain "0"
        df[col] = df[col].astype(str).map(lambda x: int(x, 16))
    # only two values: "0" (field absent) or "MQTT"
    df["mqtt.protoname"] = (df["mqtt.protoname"] == "MQTT").astype(int)
    return df


def load_and_clean():
    train = clean(pd.read_csv(TRAIN_CSV, low_memory=False))
    test = clean(pd.read_csv(TEST_CSV, low_memory=False))

    # Constant columns decided on train only, so test never influences preprocessing
    features = [c for c in train.columns if c != TARGET]
    constant = [c for c in features if train[c].nunique() <= 1]
    features = [c for c in features if c not in constant]
    return train, test, features, constant


def leakage_check(train, test, features):
    """Mark test rows whose exact feature vector also appears in train."""
    seen = train[features].drop_duplicates()
    merged = test[features].merge(seen, how="left", indicator=True)
    in_train = (merged["_merge"] == "both").to_numpy()

    # Same features with different labels: no model can get these all right.
    # Test labels are used here only to split the evaluation, never for training.
    both = pd.concat([train, test])
    labels_per_vector = both.groupby(features)[TARGET].nunique()
    conflict_vectors = labels_per_vector[labels_per_vector > 1].reset_index()[features]
    merged = test[features].merge(conflict_vectors, how="left", indicator=True)
    ambiguous = (merged["_merge"] == "both").to_numpy()

    info = {
        "train_rows": len(train),
        "train_duplicate_rows": int(train.duplicated().sum()),
        "test_rows": len(test),
        "test_rows_seen_in_train": int(in_train.sum()),
        "test_rows_seen_in_train_pct": round(float(in_train.mean() * 100), 2),
        "seen_in_train_pct_by_class": (
            pd.Series(in_train, index=test.index).groupby(test[TARGET]).mean()
            .mul(100).round(2).to_dict()),
        "feature_vectors_with_conflicting_labels": len(conflict_vectors),
        "test_rows_ambiguous": int(ambiguous.sum()),
        "test_rows_ambiguous_pct": round(float(ambiguous.mean() * 100), 2),
    }
    return in_train, ambiguous, info


def make_models(n_classes, use_xgb):
    # Scaling matters only for LR; trees don't care about feature scale
    models = {
        "logreg": make_pipeline(StandardScaler(),
                                LogisticRegression(max_iter=2000, random_state=SEED)),
        "random_forest": RandomForestClassifier(n_estimators=100, n_jobs=-1,
                                                random_state=SEED),
    }
    if use_xgb:
        objective = "binary:logistic" if n_classes == 2 else "multi:softprob"
        models["xgboost"] = XGBClassifier(objective=objective, n_estimators=200,
                                          n_jobs=-1, random_state=SEED)
    return models


def evaluate(y_true, y_pred, class_names):
    labels = list(range(len(class_names)))
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    p, r, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, zero_division=0)
    pm, rm, f1m, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="macro", zero_division=0)

    # FPR per class (one-vs-rest): share of rows NOT of this class predicted as it
    fp = cm.sum(axis=0) - np.diag(cm)
    tn = cm.sum() - cm.sum(axis=0) - cm.sum(axis=1) + np.diag(cm)
    fpr = fp / np.maximum(fp + tn, 1)

    # Operational FPR for an IDS: legitimate traffic raised as any attack
    normal = class_names.index(NORMAL)
    normal_total = cm[normal].sum()
    false_alarm = (normal_total - cm[normal, normal]) / max(normal_total, 1)

    return {
        "n": int(len(y_true)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision_macro": float(pm),
        "recall_macro": float(rm),
        "f1_macro": float(f1m),
        "fpr_macro": float(fpr.mean()),
        "false_alarm_rate_legitimate": float(false_alarm),
        "per_class": {
            name: {"precision": float(p[i]), "recall": float(r[i]), "f1": float(f1[i]),
                   "fpr": float(fpr[i]), "support": int(support[i])}
            for i, name in enumerate(class_names)},
        "confusion_matrix": cm.tolist(),
    }


def save_confusion(cm, class_names, title, path):
    cm = np.array(cm)
    # Row-normalised: classes differ ~270x in size, raw counts would hide small ones
    norm = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(7, 6))
    ConfusionMatrixDisplay(norm, display_labels=class_names).plot(
        ax=ax, cmap="Blues", values_format=".2f", colorbar=False)
    ax.set_title(title + "\n(row-normalised: share of each true class)")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    use_xgb = "--no-xgb" not in sys.argv
    RESULTS.mkdir(exist_ok=True)
    MODELS.mkdir(exist_ok=True)

    train, test, features, constant = load_and_clean()
    in_train, ambiguous, leak = leakage_check(train, test, features)
    print("Leakage check:", json.dumps(leak, indent=2))

    X_train = train[features].to_numpy(dtype=float)
    X_test = test[features].to_numpy(dtype=float)
    test_sets = {
        "official": np.ones(len(test), dtype=bool),
        "unseen": ~in_train,          # feature vector never seen in train
        "unambiguous": ~ambiguous,    # feature vector has a single label in the data
    }

    tasks = {
        "binary": test[TARGET].ne(NORMAL).map({False: NORMAL, True: "attack"}),
        "multiclass": test[TARGET],
    }
    train_labels = {
        "binary": train[TARGET].ne(NORMAL).map({False: NORMAL, True: "attack"}),
        "multiclass": train[TARGET],
    }

    report = {
        "data": {"train_file": TRAIN_CSV.name, "test_file": TEST_CSV.name,
                 "features": features, "dropped_constant": constant,
                 "dropped_other": DROP_COLS, "leakage": leak},
        "results": {},
    }

    for task, y_test_raw in tasks.items():
        # XGBoost needs labels 0..k-1, so encode names to integers
        enc = LabelEncoder().fit(train_labels[task])
        class_names = list(enc.classes_)
        y_train = enc.transform(train_labels[task])
        y_test = enc.transform(y_test_raw)
        report["results"][task] = {}

        for name, model in make_models(len(class_names), use_xgb).items():
            t0 = time.perf_counter()
            model.fit(X_train, y_train)
            train_s = time.perf_counter() - t0

            t0 = time.perf_counter()
            y_pred = model.predict(X_test)
            infer_s = time.perf_counter() - t0

            entry = {"train_time_s": train_s, "inference_time_s": infer_s,
                     "inference_us_per_row": infer_s / len(X_test) * 1e6}
            for set_name, mask in test_sets.items():
                m = evaluate(y_test[mask], y_pred[mask], class_names)
                entry[set_name] = m
                save_confusion(m["confusion_matrix"], class_names,
                               f"{task} / {name} / {set_name} test (n={m['n']})",
                               RESULTS / f"confusion_{task}_{name}_{set_name}.png")
                print(f"{task:10s} {name:13s} {set_name:11s} n={m['n']:6d} "
                      f"acc={m['accuracy']:.4f} f1_macro={m['f1_macro']:.4f} "
                      f"false_alarm={m['false_alarm_rate_legitimate']:.4f}")
            print(f"{'':24s} train {train_s:.1f}s, inference {infer_s:.2f}s")

            report["results"][task][name] = entry
            joblib.dump({"model": model, "features": features, "classes": class_names},
                        MODELS / f"{task}_{name}.joblib")

    with open(RESULTS / "metrics.json", "w") as f:
        json.dump(report, f, indent=2)
    print("Saved results/metrics.json, results/confusion_*.png, models/*.joblib")


if __name__ == "__main__":
    main()
