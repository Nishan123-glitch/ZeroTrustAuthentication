"""
Layer 3: Behavioral Biometrics Feature Extractor & Preprocessor
Normalizes keystroke and mouse dynamics and performs quantum-compatible dimensionality reduction.
"""

import numpy as np
import pandas as pd
from typing import Tuple, List
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

FEATURE_COLUMNS = [
    "mean_hold_time_ms",
    "std_hold_time_ms",
    "mean_flight_time_ms",
    "std_flight_time_ms",
    "typing_speed_wpm",
    "mouse_speed_mean",
    "mouse_curvature_ratio",
    "mouse_jerk_mean",
    "click_duration_ms",
    "error_correction_rate"
]

class BehavioralPreprocessor:
    """
    Standardizes laptop behavioral biometric features and projects them into
    a compact representation for classical and quantum feature maps.
    """
    def __init__(self, n_quantum_features: int = 4):
        self.scaler = StandardScaler()
        self.n_quantum_features = n_quantum_features
        self.pca = PCA(n_components=n_quantum_features)
        self.is_fitted = False

    def fit(self, X: pd.DataFrame) -> "BehavioralPreprocessor":
        features = X[FEATURE_COLUMNS].values
        scaled = self.scaler.fit_transform(features)
        self.pca.fit(scaled)
        self.is_fitted = True
        return self

    def transform(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Transforms input DataFrame into:
        1. X_scaled: (N, 10) for classical ML (Random Forest, SVM)
        2. X_quantum: (N, n_quantum_features) mapped to [-pi, pi] for quantum angle embedding
        """
        if not self.is_fitted:
            raise RuntimeError("Preprocessor must be fitted first.")

        features = X[FEATURE_COLUMNS].values
        X_scaled = self.scaler.transform(features)

        # PCA projection
        X_pca = self.pca.transform(X_scaled)

        # Map to [-pi, pi] for quantum rotation gates
        # Using tanh projection to bound without extreme clipping
        X_quantum = np.pi * np.tanh(X_pca / 2.0)

        return X_scaled, X_quantum

    def fit_transform(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        return self.fit(X).transform(X)

if __name__ == "__main__":
    from ..data.dataset_generator import generate_behavioral_dataset
    df = generate_behavioral_dataset(100)
    prep = BehavioralPreprocessor(n_quantum_features=4)
    sc, q = prep.fit_transform(df)
    print("Classical scaled shape:", sc.shape)
    print("Quantum features shape:", q.shape)
