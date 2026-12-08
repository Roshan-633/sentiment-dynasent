"""Train one baseline on R1 + R2 train (3 classes) and score it on R1 and R2 dev.

Run from the repo root, choosing a model:
    python -m src.train_baselines tfidf_word
"""

import argparse
import time

import pandas as pd

from src.data import keep_three_classes, load_split
from src.evaluate import evaluate
from src.models.baselines import majority_baseline, tfidf_lr

DEV_SPLITS = ["r1_dev", "r2_dev"]

CONFIGS = {
    "majority": {},
    "tfidf_word": {"use_char": False, "class_weight": None},
    "tfidf_word_bal": {"use_char": False, "class_weight": "balanced"},
    "tfidf_word_char_bal": {"use_char": True, "class_weight": "balanced"},
}

def load_train() -> pd.DataFrame:
    train = pd.concat([load_split("r1_train"), load_split("r2_train")], ignore_index=True)
    return keep_three_classes(train)

def build(name: str):
    return majority_baseline() if name == "majority" else tfidf_lr(**CONFIGS[name])

def main() -> None:
    parser = argparse.ArgumentParser(description="Train one baseline and score it on R1/R2 dev.")
    parser.add_argument("model", choices=list(CONFIGS))
    args = parser.parse_args()

    train = load_train()
    model = build(args.model)
    start = time.perf_counter()
    model.fit(train["sentence"], train["gold_label"])
    print(f"{args.model}: trained on {len(train):,} rows in {time.perf_counter() - start:.0f}s")

    settings = {"train": "r1_train+r2_train", **CONFIGS[args.model]}
    for split in DEV_SPLITS:
        dev = keep_three_classes(load_split(split))
        row = evaluate(dev["gold_label"], model.predict(dev["sentence"]),
                       model=args.model, split=split, settings=settings)
        print(f"{split}: acc={row['accuracy']:.4f}  macro-F1={row['macro_f1']:.4f}  "
              f"F1 neg/neu/pos={row['f1_negative']:.3f}/{row['f1_neutral']:.3f}/{row['f1_positive']:.3f}")
        print(row["confusion"])

if __name__ == "__main__":
    main()