"""Shared evaluation: every model is scored by this one function.

Each call appends one row to reports/results.csv.
"""

import json
import subprocess
from datetime import datetime

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

from src.data import LABELS, ROOT

RESULTS_PATH = ROOT / "reports" / "results.csv"


def git_commit() -> str:
    """Short hash of the current commit, so each result row points at the code that produced it."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True, cwd=ROOT,
        )
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def evaluate(
    y_true,
    y_pred,
    *,
    model: str,
    split: str,
    settings: dict | None = None,
    log: bool = True,
    allow_test: bool = False,
) -> dict:
    if "test" in split and not allow_test:
        raise ValueError(f"{split!r} is a test split; test sets stay frozen until S8")

    y_true, y_pred = list(y_true), list(y_pred)
    if len(y_true) != len(y_pred):
        raise ValueError(f"length mismatch: {len(y_true)} true vs {len(y_pred)} predicted")
    unknown = (set(y_true) | set(y_pred)) - set(LABELS)
    if unknown:
        raise ValueError(f"labels outside {LABELS}: {unknown}")

    per_class = f1_score(y_true, y_pred, labels=LABELS, average=None, zero_division=0)
    row = {
        "date": datetime.now().isoformat(timespec="seconds"),
        "model": model,
        "split": split,
        "n": len(y_true),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, labels=LABELS,
                                          average="macro", zero_division=0)), 4),
        **{f"f1_{label}": round(float(s), 4) for label, s in zip(LABELS, per_class)},
        "settings": json.dumps(settings or {}, sort_keys=True),
        "commit": git_commit(),
    }

    if log:
        RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame([row]).to_csv(
            RESULTS_PATH, mode="a", header=not RESULTS_PATH.exists(), index=False
        )

    row["confusion"] = confusion_matrix(y_true, y_pred, labels=LABELS)
    return row