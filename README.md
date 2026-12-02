# sentiment-dynasent

Three-class sentiment classification (positive / neutral / negative) on the DynaSent v1.1 dataset.

> **Status: being rebuilt (Dec 2026).** The original 2025 notebook and README are kept in `archive/` for reference. Their reported score was not computed on a proper evaluation split and is retired. New results will appear here only once they are reproducible from this repo.

## Plan
- Baselines: majority class, TF-IDF + Logistic Regression
- BiGRU with GloVe embeddings and masked attention
- Fine-tuned transformer (DistilBERT, then RoBERTa)
- Evaluation on the official DynaSent dev/test splits: macro-F1, per-class F1, confusion matrix

## Setup (Windows, so far)
```
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

## Data
DynaSent v1.1 (Potts et al., 2020), licensed CC BY 4.0. A download script is coming next.