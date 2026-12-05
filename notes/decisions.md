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
- **Why:** `pip freeze` also pins transitive dependencies (e.g. scipy, which scikit-learn needs and pip resolves on its own) and Windows-only packages (e.g. pywin32, pulled in by Jupyter) that fail to install on Colab (Linux). Loose versions let a future install pick different versions and silently change results. Exact pins on top-level packages keep the recipe both reproducible and portable.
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