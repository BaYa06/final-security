"""Quick look at MQTTset CSV files before training.

Usage:
    python ml/explore.py archive/Data/FINAL_CSV/train70_reduced.csv [more.csv ...]
"""
import sys

import pandas as pd

TARGET = "target"  # label column name, seen in the CSV header


def explore(path):
    print("=" * 70)
    print("FILE:", path)
    # low_memory=False: read the whole file before guessing types,
    # otherwise mixed hex/number columns get inconsistent dtypes
    df = pd.read_csv(path, low_memory=False)

    print(f"\nShape: {df.shape[0]} rows x {df.shape[1]} columns")

    # One table instead of three prints: type, missing values, distinct values.
    # Distinct count = 1 means the column is constant and useless for a model.
    info = pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "missing": df.isna().sum(),
        "n_unique": df.nunique(),
    })
    print("\nColumns (dtype, missing values, distinct values):")
    print(info.to_string())

    constant = info.index[info["n_unique"] <= 1].tolist()
    print(f"\nConstant columns ({len(constant)}):", constant)

    # Text (str) columns must be encoded before training, so list them separately
    text_cols = df.select_dtypes(include="str").columns.drop(TARGET, errors="ignore")
    print("\nNon-numeric feature columns:", list(text_cols))
    for col in text_cols:
        print(f"  {col}: examples {df[col].dropna().unique()[:5].tolist()}")

    # Exact duplicate rows inflate scores if copies land in both train and test
    print(f"\nDuplicate rows inside this file: {df.duplicated().sum()}")

    print("\nClass distribution:")
    counts = df[TARGET].value_counts()
    print(pd.DataFrame({"count": counts,
                        "percent": (counts / len(df) * 100).round(2)}).to_string())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        explore(p)
