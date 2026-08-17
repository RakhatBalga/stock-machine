import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression


class ExplainableSignalModel:
    """Future supervised layer; heuristic labels remain authoritative until validated training data exists."""
    def __init__(self) -> None:
        self.model = LogisticRegression(max_iter=1_000)

    def fit(self, features: pd.DataFrame, labels: pd.Series) -> None:
        self.model.fit(features, labels)

    def explain(self, features: pd.DataFrame, labels: pd.Series) -> dict:
        importance = permutation_importance(self.model, features, labels, n_repeats=10, random_state=42)
        return {column: float(score) for column, score in zip(features.columns, importance.importances_mean, strict=True)}
