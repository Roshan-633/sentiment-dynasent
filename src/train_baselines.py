"""Train baselines on R1 + R2 train (3 classes) and score them on R1 and R2 dev.

Run from the repo root:
    python -m src.train_baselines
"""

import pandas as pd

from src.data import keep_three_classes, load_split
from src.evaluate import evaluate
from src.models.baselines import majority_baseline

DEV_SPLITS = ["r1_dev", "r2_dev"]


def load_train() -> pd.DataFrame:
    train = pd.concat([load_split("r1_train"), load_split("r2_train")], ignore_index=True)
    return keep_three_classes(train)


def main() -> None:
    train = load_train()
    print(f"train rows: {len(train):,}")

    model = majority_baseline()
    model.fit(train["sentence"], train["gold_label"])

    for split in DEV_SPLITS:
        dev = keep_three_classes(load_split(split))
        pred = model.predict(dev["sentence"])
        row = evaluate(
            dev["gold_label"], pred,
            model="majority", split=split,
            settings={"strategy": "most_frequent", "train": "r1_train+r2_train"},
        )
        print(f"{split}: n={row['n']}  acc={row['accuracy']:.4f}  macro-F1={row['macro_f1']:.4f}")
        print(row["confusion"])


if __name__ == "__main__":
    main()