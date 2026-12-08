# sentiment-dynasent

Three-class sentence-level sentiment classification (positive / neutral / negative) on **DynaSent v1.1**, a deliberately hard, partly adversarial benchmark.

> **Status (Dec 2026): rebuild in progress.** The original 2025 notebook and README are kept in [`archive/`](archive/). Their reported score was not computed on a proper evaluation split and is retired.

## Problem
Classify an English sentence as positive, neutral or negative. DynaSent is built to be hard for models:
- **Round 1:** naturally occurring Yelp review sentences that fooled a strong RoBERTa-based model.
- **Round 2:** sentences written by crowdworkers specifically to fool an even stronger model.

Each sentence has five crowdworker labels plus a majority ("gold") label.

## Data
DynaSent v1.1 (Potts et al., 2021), licensed CC BY 4.0. It is downloaded by a script and never committed to this repo. The script verifies the row count of every file:

| File | Rows |
|---|---:|
| round01-yelp-train | 94,459 |
| round01-yelp-dev | 3,600 |
| round01-yelp-test | 3,600 |
| round02-dynabench-train | 18,535 |
| round02-dynabench-dev | 720 |
| round02-dynabench-test | 720 |
| sst-dev-validated (external check) | 1,101 |

Training will use only rows whose gold label is positive, neutral or negative. Rows labelled mixed or without a majority are dropped; the exact count is recorded in the data-analysis stage.

### Key findings (from [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb), train and dev only)
- **Labels:** every sentence has 5 crowdworker votes; the gold label is the one chosen by at least 3, otherwise there is no majority.
- **Training data used:** positive / neutral / negative only. Mixed and no-majority rows are dropped, leaving 93,553 of 112,994 train rows (82.8%), 86% of them from Round 1.
- **Imbalance:** after filtering, train is about half neutral (50.8%) while dev and test are balanced, so the main metric is macro-F1.
- **Label agreement:** the dev sets contain no 3-of-5 votes; 43% of Round 1 train and 30% of Round 2 train rows have only 3 of 5. Training labels are noisier than evaluation labels.
- **Hard by design:** the authors' Round-1 model scores 53.0% on Round 1 train but 33.3% on Round 1 dev, which is chance level for three balanced classes.
- **Sentence ≠ review:** Round 1 sentences come only from 1- and 5-star reviews, and 34% of kept sentences from 1-star reviews are positive.
- **Round 1 vs Round 2:** Round 2 is positive-heavy, 18% mixed before filtering, and more compact (99th percentile 31 words vs 40). Under 0.3% of sentences exceed 50 words.
- **Caveat (official splits):** splits are by sentence, not by review: about 63% of Round 1 dev and test sentences come from a review that also has sentences in train. The official splits are kept for comparability with the paper.

![Gold-label distribution per split](reports/figures/01_class_balance.png)
![Votes for the gold label](reports/figures/02_agreement.png)


## Approach
- **Protocol:** train on Round 1 + Round 2 train; tune and early-stop on the dev sets; evaluate on the test sets **once, at the end**.
- **Metric:** macro-F1, plus per-class F1 and a confusion matrix, reported separately for Round 1 and Round 2.
- **Models:** majority-class and TF-IDF + Logistic Regression baselines → BiGRU with GloVe and masked attention → fine-tuned DistilBERT / RoBERTa.
- ✅ baselines done

## Results
Dev-set scores only. The test sets are evaluated once, at the end of the project. Every number below is logged by code in [`reports/results.csv`](reports/results.csv).

| Model | R1 dev macro-F1 | R2 dev macro-F1 |
|---|---:|---:|
| Majority class | 0.167 | 0.167 |
| TF-IDF (word 1–2) + LR | 0.617 | 0.552 |
| TF-IDF (word 1–2) + LR, balanced | 0.698 | 0.538 |
| **TF-IDF (word 1–2 + char 2–5) + LR, balanced** | **0.710** | **0.546** |

![Baseline comparison](reports/figures/05_baseline_comparison.png)

- **Class weighting** fixes the neutral bias from the imbalanced training data (R1 negative recall 0.39 → 0.64).
- **The adversarial gap:** the best baseline scores about 0.16 lower on Round 2 than on Round 1. On R2 it often flips polarity (30% of negatives predicted positive), because sentences written to fool models use words of one polarity to mean the other, which word counts cannot capture.
- **For context:** the authors' own Round-1 model scores at chance (0.333) on R1 dev, because that set was selected against it specifically.
- Differences of a few hundredths on R2 dev (720 sentences) are within noise.

## How to run
Requires Python 3.13. Commands shown for Windows PowerShell.

```
git clone https://github.com/Roshan-633/sentiment-dynasent.git
cd sentiment-dynasent
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python src/download_data.py
```
The last command downloads DynaSent into `data/` and prints a row-count check for every file.

On Linux/macOS/Colab, create and activate the venv with `python3 -m venv .venv` and `source .venv/bin/activate`, and install `requirements.txt` instead.

## Project structure
```
archive/     original 2025 notebook and README
notebooks/   analysis notebooks (from the data-analysis stage onward)
reports/     results.csv and figures
src/         scripts: download_data.py (more to come)
notes/       decisions.md (why each choice was made), progress.md
```

## Next steps
1. BiGRU (fixed) → transformer → ablations and error analysis

## Citation
Christopher Potts, Zhengxuan Wu, Atticus Geiger, Douwe Kiela. *DynaSent: A Dynamic Benchmark for Sentiment Analysis.* ACL 2021. arXiv:2012.15349.