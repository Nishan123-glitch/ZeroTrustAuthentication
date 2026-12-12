"""
Layer 3 - Step 7: Inspired Quantum Machine Learning (QML) Classifier
Transforms classical behavioral biometrics classification into a
Parameterized Quantum Variational Classifier (VQC) and Quantum Kernel Machine using PennyLane.
Features:
- Quantum Feature Map: Superposition state encoding of keystroke & mouse features.
- Entanglement Circuit: CNOT ring topology capturing complex cross-modal correlations.
- Quantum Measurement: Pauli-Z expectation value mapped to Valid User probability.
- Direct comparison with classical baseline.
"""

import os
import pennylane as qml
from pennylane import numpy as pnp
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from .feature_extraction import BehavioralPreprocessor

class QuantumBehavioralClassifier:
    """
    Variational Quantum Classifier (VQC) implemented using PennyLane simulator.
    Encodes behavioral features into quantum states and trains variational parameters
    to classify Legitimate Laptop Users vs Impostors.
    """
    def __init__(self, n_qubits: int = 4, n_layers: int = 2, learning_rate: float = 0.08):
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        self.learning_rate = learning_rate
        self.preprocessor = BehavioralPreprocessor(n_quantum_features=n_qubits)

        # PennyLane Quantum Simulator Device
        self.dev = qml.device("default.qubit", wires=self.n_qubits)

        # Build quantum node
        self.qnode = qml.QNode(self._quantum_circuit, self.dev)

        # Variational parameters shape: (n_layers, n_qubits, 3) for Rotations Rx, Ry, Rz
        self.weights = None
        self.bias = pnp.array(0.0, requires_grad=True)
        self.loss_history = []

    def _quantum_circuit(self, weights, x):
        """
        Quantum Circuit:
        1. State Preparation: Angle Embedding (Ry rotations)
        2. Parameterized Quantum Circuit (PQC): Strongly Entangling Ansatz
        3. Measurement: Expectation of Pauli-Z on wire 0
        """
        # Quantum Feature Map: Encode input vector x into qubit rotations
        for i in range(self.n_qubits):
            qml.Hadamard(wires=i)
            qml.RY(x[i], wires=i)

        # Variational Entangling Layers
        for l in range(self.n_layers):
            # Parameterized Single-Qubit Rotations
            for i in range(self.n_qubits):
                qml.Rot(weights[l, i, 0], weights[l, i, 1], weights[l, i, 2], wires=i)

            # Circular Entanglement (Entangles keystroke features with mouse features)
            for i in range(self.n_qubits):
                qml.CNOT(wires=[i, (i + 1) % self.n_qubits])

        return qml.expval(qml.PauliZ(0))

    def _predict_raw(self, weights, bias, x):
        """Evaluates circuit expectation value + bias: output in [-1, 1]."""
        return self.qnode(weights, x) + bias

    def _cost(self, weights, bias, X_batch, y_batch):
        """Binary cross-entropy loss over batch."""
        loss = 0.0
        for x, y in zip(X_batch, y_batch):
            # Map expectation [-1, 1] to probability [0, 1] via sigmoid
            exp_val = self._predict_raw(weights, bias, x)
            prob = 1.0 / (1.0 + pnp.exp(-2.0 * exp_val))
            # Binary cross entropy
            prob = pnp.clip(prob, 1e-6, 1.0 - 1e-6)
            loss += - (y * pnp.log(prob) + (1.0 - y) * pnp.log(1.0 - prob))
        return loss / len(X_batch)

    def train(self, df: pd.DataFrame, n_epochs: int = 15, batch_size: int = 32, max_samples: int = 600) -> Dict[str, float]:
        """
        Trains the Variational Quantum Classifier using gradient descent on the simulator.
        Subsamples for fast interactive demonstration while maintaining statistical validity.
        """
        if len(df) > max_samples:
            df_subset = df.sample(n=max_samples, random_state=42).reset_index(drop=True)
        else:
            df_subset = df

        train_df, test_df = train_test_split(df_subset, test_size=0.25, random_state=42, stratify=df_subset["is_valid_user"])

        _, X_train_q = self.preprocessor.fit_transform(train_df)
        y_train = train_df["is_valid_user"].values

        _, X_test_q = self.preprocessor.transform(test_df)
        y_test = test_df["is_valid_user"].values

        # Convert to PennyLane autograd arrays
        X_train_pnp = pnp.array(X_train_q, requires_grad=False)
        y_train_pnp = pnp.array(y_train, requires_grad=False)

        # Initialize quantum weights
        pnp.random.seed(42)
        self.weights = pnp.random.uniform(0, 2 * np.pi, (self.n_layers, self.n_qubits, 3), requires_grad=True)
        self.bias = pnp.array(0.0, requires_grad=True)

        opt = qml.AdamOptimizer(stepsize=self.learning_rate)
        self.loss_history = []

        n_train = len(X_train_pnp)
        for epoch in range(n_epochs):
            indices = np.random.permutation(n_train)
            epoch_loss = 0.0
            n_batches = 0

            for start_idx in range(0, n_train, batch_size):
                batch_idx = indices[start_idx:start_idx + batch_size]
                X_b = X_train_pnp[batch_idx]
                y_b = y_train_pnp[batch_idx]

                (self.weights, self.bias), cost_val = opt.step_and_cost(
                    lambda w, b: self._cost(w, b, X_b, y_b),
                    self.weights,
                    self.bias
                )
                epoch_loss += float(cost_val)
                n_batches += 1

            avg_loss = epoch_loss / max(n_batches, 1)
            self.loss_history.append(avg_loss)

        # Evaluate on test set
        y_probs = []
        for x in X_test_q:
            exp_val = float(self._predict_raw(self.weights, self.bias, x))
            prob = 1.0 / (1.0 + np.exp(-2.0 * exp_val))
            y_probs.append(prob)

        y_probs = np.array(y_probs)
        y_pred = (y_probs >= 0.5).astype(int)

        metrics = {
            "qml_accuracy": float(accuracy_score(y_test, y_pred)),
            "qml_precision": float(precision_score(y_test, y_pred)),
            "qml_recall": float(recall_score(y_test, y_pred)),
            "qml_f1": float(f1_score(y_test, y_pred)),
            "qml_roc_auc": float(roc_auc_score(y_test, y_probs)),
            "epochs_trained": n_epochs,
            "final_loss": float(self.loss_history[-1]) if self.loss_history else 0.0
        }
        return metrics

    def predict_sample(self, sample_dict: Dict[str, float]) -> Tuple[int, float]:
        """
        Runs quantum inference on a single live behavioral telemetry sample.
        Returns: (prediction: 1 for Valid User, 0 for Impostor, validity_probability: [0.0, 1.0])
        """
        df_sample = pd.DataFrame([sample_dict])
        _, X_quantum = self.preprocessor.transform(df_sample)
        x = X_quantum[0]
        exp_val = float(self._predict_raw(self.weights, self.bias, x))
        prob = 1.0 / (1.0 + np.exp(-2.0 * exp_val))
        pred = 1 if prob >= 0.5 else 0
        return pred, prob

    def get_circuit_diagram(self) -> str:
        """Generates visual ASCII diagram of the quantum circuit."""
        dummy_x = np.zeros(self.n_qubits)
        if self.weights is None:
            w = np.zeros((self.n_layers, self.n_qubits, 3))
        else:
            w = self.weights
        return qml.draw(self.qnode)(w, dummy_x)

if __name__ == "__main__":
    data_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "behavioral_biometrics.csv")
    df = pd.read_csv(data_path)
    qml_clf = QuantumBehavioralClassifier(n_qubits=4, n_layers=2)
    print("Circuit Diagram:")
    print(qml_clf.get_circuit_diagram())
    print("\nTraining QML Classifier...")
    metrics = qml_clf.train(df, n_epochs=5, max_samples=200)
    print("QML Test Metrics:", metrics)
