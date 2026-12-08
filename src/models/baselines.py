"""Baseline models. TF-IDF + Logistic Regression is added in S2 session 2."""

from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline, make_union


def majority_baseline() -> DummyClassifier:
    """Always predicts the most frequent class seen in training."""
    return DummyClassifier(strategy="most_frequent")

def tfidf_lr(use_char: bool = False, class_weight: str | None = None, C: float = 1.0) -> Pipeline:
    """TF-IDF features (word 1-2 grams, optionally + char 2-5 grams) -> Logistic Regression."""
    word = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    if use_char:
        char = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=3, sublinear_tf=True)
        features = make_union(word, char)
    else:
        features = word
    clf = LogisticRegression(C=C, class_weight=class_weight, max_iter=2000)
    return make_pipeline(features, clf)