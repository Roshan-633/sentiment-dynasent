# Progress

- 2026-12-03 (S0, part 1): renamed repo to sentiment-dynasent; Python 3.13 venv; restructured folders + .gitignore; archived original notebook; pinned requirements; started decisions.md. Next: Step 6 (download_data.py).

- 2026-12-05 (S0, part 2): download_data.py (idempotent, row-count check, exit code); README skeleton; fresh-clone test passed. S0 done. Next: S1 data understanding.

- 2026-12-06 (S1, session 1): fixed macOS junk in extraction; src/data.py (load_split, keep_three_classes); 01_eda notebook with class-balance figure; label + notebook decisions logged. Next: lengths, R1 vs R2, annotator agreement, review leakage check.

- 2026-12-07 (S1, session 2): verified 5 votes per row; agreement analysis (dev sets have no 3/5 rows); sentence-length analysis R1 vs R2; figures 02 and 03; agreement decision logged. Next: over-50-words share + longest sentence, Part D (star rating vs label, model_0 errors), Part E (leakage check), README Data section.

- 2026-12-08 (S1, session 3): stars vs label (inverted pattern), model_0 at chance on R1 dev, over-50 share, leakage check (63% review overlap, generic duplicates); README Data section; split and max-length decisions. S1 done. Next: S2 evaluation + baselines.

- 2026-12-09 (S2, session 1): src/evaluate.py (macro-F1, per-class F1, confusion matrix, results.csv with commit hash, test guard); majority baseline: macro-F1 0.1667 on R1 and R2 dev, matching the hand calculation. Next: TF-IDF + Logistic Regression.

- 2026-12-09 (S2, session 2): TF-IDF + LR baselines (word, word balanced, word+char balanced); balanced weights fix the neutral bias (R1 negative recall 0.39 → 0.64); best baseline macro-F1 R1 0.7101 / R2 0.5458, an R1–R2 gap of about 0.16. Next: 02_baselines notebook (confusion matrices, top words per class) + README Results.

- - 2026-12-09 (S2, session 3): 02_baselines notebook (comparison, confusion matrices, top words); refit reproduces logged scores exactly; R2 negatives hardest (30% predicted positive); README Results section. S2 done. Next: S3 BiGRU.