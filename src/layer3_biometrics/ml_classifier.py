"""
Layer 3: Classical Machine Learning Behavioral Biometrics Classifier
Trains Random Forest and Support Vector Machine models to distinguish
Valid Laptop Users from Impostors and outputs calibrated confidence probabilities.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from .feature_extraction import BehavioralPreprocessor, FEATURE_COLUMNS

class ClassicalBehavioralClassifier:
    """
    Classical Machine Learning baseline for continuous laptop biometric authentication.
    """
    def __init__(self, model_type: str = "random_forest"):
        self.model_type = model_type.lower()
        self.preprocessor = BehavioralPreprocessor()

        if self.model_type == "random_forest":
            self.model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
        elif self.model_type == "svm":
            self.model = SVC(kernel="rbf", probability=True, C=1.0, random_state=42)
        else:
            raise ValueError(f"Unknown model_type: {model_type}. Choose 'random_forest' or 'svm'.")

    def train(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Fits preprocessor and trains classifier on behavioral dataset.
        Returns evaluation metrics on test split.
        """
        train_df, test_df = train_test_split(df, test_size=0.25, random_state=42, stratify=df["is_valid_user"])

        X_train_scaled, _ = self.preprocessor.fit_transform(train_df)
        y_train = train_df["is_valid_user"].values

        X_test_scaled, _ = self.preprocessor.transform(test_df)
        y_test = test_df["is_valid_user"].values

        self.model.fit(X_train_scaled, y_train)

        y_pred = self.model.predict(X_test_scaled)
        y_proba = self.model.predict_proba(X_test_scaled)[:, 1]

        metrics = {
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "precision": float(precision_score(y_test, y_pred)),
            "recall": float(recall_score(y_test, y_pred)),
            "f1": float(f1_score(y_test, y_pred)),
            "roc_auc": float(roc_auc_score(y_test, y_proba))
        }
        return metrics

    def predict_sample(self, sample_dict: Dict[str, float]) -> Tuple[int, float]:
        """
        Predicts whether a single behavioral sample is from a Valid User (1) or Impostor (0)
        and outputs the validity probability P(Valid User).
        """
        df_sample = pd.DataFrame([sample_dict])
        X_scaled, _ = self.preprocessor.transform(df_sample)
        pred = int(self.model.predict(X_scaled)[0])
        prob = float(self.model.predict_proba(X_scaled)[0, 1])
        return pred, prob

if __name__ == "__main__":
    import os
    data_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "behavioral_biometrics.csv")
    df = pd.read_csv(data_path)
    clf = ClassicalBehavioralClassifier(model_type="random_forest")
    metrics = clf.train(df)
    print("Classical Random Forest Test Metrics:")
    for k, v in metrics.items():
        print(f"  {k}: {v:.4f}")
