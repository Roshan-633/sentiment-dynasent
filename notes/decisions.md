# Decisions

Format: decision / alternatives / why / evidence. One entry per choice, newest at the bottom.

## 2026-12-03: Python 3.13 in a venv
- **Decision:** venv with Python 3.13.
- **Alternatives:** conda; Python 3.14 (already installed).
- **Why:** Colab runs 3.13, so local and Colab match; venv is built in and Colab uses pip, not conda; ML libraries add support for new Python versions late.
- **Evidence:** Colab `python --version` → 3.13.18; local venv → 3.13.17 (same major.minor, so the same packages install).

## 2026-12-03: Exact pins, top-level packages only
- **Decision:** `requirements.txt` lists only the packages the code imports directly (numpy, pandas, matplotlib, scikit-learn), each pinned with `==` to the version installed in the venv.
- **Alternatives:** `pip freeze > requirements.txt` (pins everything); unpinned or `>=` versions.
- **Why:** `pip freeze` also pins transitive dependencies (e.g. scipy, which scikit-learn needs and pip resolves on its own) and Windows-only packages (e.g. colorama, installed by ipython only on Windows), which a Linux machine doesn't need; some such packages have no Linux build at all and make the install fail.
- **Evidence:** versions read from `pip freeze` filtered to these packages; `pip install -r requirements-dev.txt` reported every line as "already satisfied".

## 2026-12-03: Two requirements files
- **Decision:** `requirements.txt` for the project code (used everywhere, including Colab) and `requirements-dev.txt` (`-r requirements.txt` plus `ipykernel`) for the laptop only.
- **Alternatives:** one file containing everything; two independent files with the core list copied into both.
- **Why:** VS Code needs `ipykernel` to run notebooks in the venv. Colab ships its own Jupyter, and installing a different `ipykernel` there could break its notebook runtime. `-r` means the core list is written once, and one command installs everything on the laptop.
- **Evidence:** `ipykernel==7.4.0` is installed only in the local venv.

## 2026-12-03: PyTorch deferred to S3
- **Decision:** no torch in the requirements yet; it gets added and pinned in S3, when the BiGRU first needs it.
- **Alternatives:** pin torch now, the same way as the other libraries.
- **Why:** on the laptop, pip installs a CPU build. Colab has torch preinstalled, built for its GPU (CUDA). A pinned version that differs from Colab's would make pip download a different multi-GB build that may not match Colab's drivers. General rule: add a library when its first real use arrives, and pin it then.
- **Evidence:** to collect in S3: Colab's preinstalled `torch.__version__`.

## 2026-12-03: Archived the original notebook
- **Decision:** kept `Sentiment_prediction_clean.ipynb` as `archive/Sentiment_prediction.ipynb` and deleted the duplicate `Sentiment_prediction.ipynb`.
- **Alternatives:** delete both and rely on git history; leave both at the repo root.
- **Why:** both copies had identical code, so one is enough. The clean copy is the one GitHub renders, because its widget metadata was removed. Keeping it visible in `archive/` lets a reviewer compare the original with the rebuilt project without digging through git history. It was moved with `git mv`, so its history follows it.
- **Evidence:** commit `c6bea27` (`rename ... (100%)`).

## 2026-12-05: Standard-library urllib for the download, not requests
- **Decision:** download the dataset with `urllib.request` (built into Python).
- **Alternatives:** `requests` (third-party, nicer API).
- **Why:** the script makes a single download from a public URL, which `urllib` handles in one call. Every dependency must be installed, pinned and kept compatible on every machine, so one is only added when it saves real work. `requests` would be worth it for authenticated APIs, retries or many calls; none apply here.
- **Evidence:** `requirements.txt` unchanged by this step.

## 2026-12-05: Data fetched by a script, never committed
- **Decision:** `src/download_data.py` downloads DynaSent into `data/`, which is gitignored.
- **Alternatives:** commit the dataset files to the repo.
- **Why:** git keeps every committed file in history forever, so every clone would carry the dataset; GitHub limits large files, and the same rule will cover model checkpoints later; the authors' repo is the source of truth (license, versions), and a copy could drift from it. The script plus the row check gives everyone the identical data with one command.
- **Evidence:** after running the script, `git status` does not list `data/`.

## 2026-12-05: Split-size check as an acceptance test, with an exit code
- **Decision:** after extracting, the script counts the rows in every split, compares them with the known counts, and exits with code 1 on any mismatch or missing file.
- **Alternatives:** trust the download; only print counts and check them by eye.
- **Why:** a truncated or changed download would otherwise silently corrupt every later result. A nonzero exit code lets whatever runs the script (a Colab cell, CI, an Airflow task) stop automatically instead of continuing on bad data.
- **Evidence:** first run printed OK for all 7 files with exit code 0; a deliberately wrong expected count produced MISMATCH and exit code 1.

## 2026-12-07: Three-class training; mixed and no-majority rows dropped
- **Decision:** train on gold labels negative / neutral / positive only; drop rows labelled mixed or with no majority (NaN) via `keep_three_classes` in `src/data.py`.
- **Alternatives:** four classes including mixed; keep the no-majority rows with some fallback label.
- **Why:** the official dev/test sets and the paper's results are three-class (mixed exists only in train files), so a three-class model keeps results comparable. No-majority rows have no agreed answer and would add label noise as hard labels; their votes remain usable for soft-label training (S7). **Limitation:** the model must choose one of three labels even for genuinely mixed sentences. This goes in the model card, and "mixed sentiment" is an error-analysis category in S5. Detecting mixed sentences (e.g. close positive and negative probabilities) is a possible later experiment, testable on held-out mixed rows.
- **Evidence:** 93,553 of 112,994 train rows kept (82.8%); 01_eda.ipynb.

## 2026-12-07: Macro-F1 as main metric (confirmed by EDA)
- **Decision:** macro-F1 on dev/test, plus per-class F1 and a confusion matrix.
- **Alternatives:** accuracy; weighted F1.
- **Why:** train is imbalanced (about half neutral after filtering) while dev/test are balanced; macro-F1 weights every class equally, so a model that over-predicts neutral cannot look good. Class weights in training are left as an experiment for S2/S3.
- **Evidence:** reports/figures/01_class_balance.png.

## 2026-12-07: EDA on train and dev only
- **Decision:** analysis never looks inside the test sets beyond row counts.
- **Alternatives:** explore all splits.
- **Why:** choices made after looking at test data quietly fit the test set (data snooping), and the final test score stops being an honest estimate.
- **Evidence:** —

## 2026-12-07: Notebooks vs pipeline
- **Decision:** scripts in `src/` are the pipeline. Analysis notebooks import from `src/` (repo root added to `sys.path` in the setup cell); `src/` never depends on a notebook. Colab notebooks will be thin launchers in their own `colab/` folder.
- **Alternatives:** self-contained notebooks with their own loading code; a proper installable package now (`pyproject.toml` + `pip install -e .`).
- **Why:** one shared loader means the EDA describes exactly the data the models train on; duplicated logic drifts (a notebook-only file search would have picked up the `__MACOSX` junk the script already filtered). Packaging is deferred to S8, where it is the whole job.
- **Evidence:** —

## 2026-12-07: Keep 3/5-agreement rows in training (for now)
- **Decision:** train on all three-class rows, including those where only 3 of 5 workers chose the gold label.
- **Alternatives:** keep only rows with at least 4/5 agreement; replace hard labels with soft labels from the vote proportions.
- **Why:** the dev sets contain no 3/5 rows at all, while 43% of Round 1 train and 30% of Round 2 train do, so the model learns from noisier labels than it is graded on. Dropping those rows would remove a large share of training data on an untested assumption. The baseline keeps all rows; whether filtering helps is tested as an S5 ablation (≥ 4/5 rows only), and soft labels are the S7 experiment.
- **Evidence:** every train/dev row has exactly 5 votes; reports/figures/02_agreement.png; 01_eda.ipynb.

## 2026-12-08: Keep the official splits despite review overlap
- **Decision:** use DynaSent's published train/dev/test splits unchanged.
- **Alternatives:** re-split by review_id so no review spans train and evaluation.
- **Why:** the splits are the benchmark; re-splitting would make results incomparable with the paper and other work. The overlap is documented instead, and its effect is measured in S5 (scores on dev sentences whose review is in train vs. not).
- **Evidence:** 62.7% of R1 dev and 63.7% of R1 test sentences share a review with R1 train; identical sentences across splits are few and generic ("amazing!", "it was ok.").

## 2026-12-08: Provisional max length of 50 words for the BiGRU
- **Decision:** cap BiGRU input at 50 words (to confirm in S3 after text cleaning).
- **Alternatives:** the full length (up to 258 words) with dynamic padding; a lower cap.
- **Why:** only 0.28% of R1 train/dev sentences and almost no R2 sentences exceed 50 words, so the cap loses almost nothing while keeping batches small. Transformer limits are set separately in S4 (subword tokens are longer than words).
- **Evidence:** over-50 table in 01_eda.ipynb.

## 2026-12-09: One shared evaluation function, logged to results.csv
- **Decision:** every model is scored by `evaluate()` in `src/evaluate.py`, which appends one row per (model, split) to `reports/results.csv` with date, settings and git commit. Test splits are refused unless `allow_test=True` (S8 only). Results are produced by scripts (`python -m src....`), never by notebooks.
- **Alternatives:** metrics computed separately in each notebook; an experiment tracker such as MLflow; no commit column.
- **Why:** identical metrics and label order make models comparable; the commit hash tells apart results with the same settings but different code (e.g. bug fixes in S3), provided code is committed before each logged run; the test guard enforces the frozen-test rule in code. MLflow would be overkill for a solo project.
- **Evidence:** the majority baseline matched the hand-computed values (accuracy 0.3333, macro-F1 0.1667 on both dev sets).

## 2026-12-09: Run pipeline scripts as modules (`python -m src.<script>`)
- **Decision:** run every pipeline script from the repo root as `python -m src.<script>` (e.g. `python -m src.train_baselines`).
- **Alternatives:** `python src/<script>.py`; making the project an installable package (`pip install -e .`).
- **Why:** `python src/x.py` puts `src/` on Python's search path, so `from src.data import ...` fails. `-m` puts the repo root on the path, so all `src.` imports work from scripts, notebooks and Colab alike. Packaging is the cleaner long-term fix, deferred to S8. (`download_data.py` imports nothing from `src`, so `python src/download_data.py` still works.)
- **Evidence:** `python -m src.train_baselines` runs; the imports resolve.

## 2026-12-09: class_weight="balanced" for Logistic Regression
- **Decision:** use balanced class weights (each class weighted by n_rows / (3 × class_count)).
- **Alternatives:** no weighting.
- **Why:** train is 50.8% neutral but dev is balanced. Without weights the model over-predicts neutral (R1 dev negative recall 0.39, with 562 of 1,200 negatives called neutral). Balanced weights raised R1 dev macro-F1 from 0.6166 to 0.6977 (well beyond noise of about ±0.008 at n=3,600). R2 dev fell from 0.5517 to 0.5382, which is within noise (about ±0.019 at n=720); a possible cause is that weights computed on R1-dominated train downweight R2's rarer neutrals.
- **Evidence:** results.csv rows tfidf_word and tfidf_word_bal (commit d433e59).

## 2026-12-09: Best baseline = TF-IDF word 1-2 + char 2-5 grams, balanced LR
- **Decision:** `tfidf_word_char_bal` is the reference baseline for S3 onward.
- **Alternatives:** word n-grams only (5× faster to train).
- **Why:** highest macro-F1 on both dev sets (R1 0.7101, R2 0.5458). The gain over word-only is small: R1 +0.012, about the noise level; R2 +0.008, within noise. The training cost (36 s vs 7 s) is negligible. All TF-IDF variants are effectively tied on R2 dev (0.538–0.552), so model differences there need a paired test (planned for S5).
- **Evidence:** results.csv rows tfidf_word_bal and tfidf_word_char_bal (commits d433e59, b6f84b6).