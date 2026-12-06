"""Load DynaSent v1.1 splits as pandas DataFrames.

Run `python src/download_data.py` first.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"

SPLITS = {
    "r1_train": "round01-yelp-train",
    "r1_dev": "round01-yelp-dev",
    "r1_test": "round01-yelp-test",
    "r2_train": "round02-dynabench-train",
    "r2_dev": "round02-dynabench-dev",
    "r2_test": "round02-dynabench-test",
    "sst_dev": "sst-dev-validated",
}

LABELS = ["negative", "neutral", "positive"]


def find_file(key: str) -> Path:
    matches = list(RAW_DIR.rglob(f"*{key}.jsonl"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"expected 1 file for {key!r}, found {len(matches)}: {matches}"
        )
    return matches[0]


def load_split(name: str) -> pd.DataFrame:
    if name not in SPLITS:
        raise ValueError(f"unknown split {name!r}; choose from {list(SPLITS)}")
    df = pd.read_json(find_file(SPLITS[name]), lines=True)
    df["split"] = name
    return df

def keep_three_classes(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows whose gold label is 'mixed' or missing (no majority)."""
    return df[df["gold_label"].isin(LABELS)].reset_index(drop=True)