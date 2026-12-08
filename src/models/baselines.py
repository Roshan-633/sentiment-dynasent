"""Baseline models. TF-IDF + Logistic Regression is added in S2 session 2."""

from sklearn.dummy import DummyClassifier


def majority_baseline() -> DummyClassifier:
    """Always predicts the most frequent class seen in training."""
    return DummyClassifier(strategy="most_frequent")