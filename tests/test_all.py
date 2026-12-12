"""
Automated Test Suite for Quantum Cyber
Verifies all 3 Layers and Quantum-Inspired ML components.
"""

import os
import sys
import unittest
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.layer1_puf.puf_service import PUFAuthenticationService
from src.layer1_puf.arbiter_puf import ArbiterPUF
from src.layer2_tpm.tpm_service import TPMBindingService
from src.layer3_biometrics.ml_classifier import ClassicalBehavioralClassifier
from src.layer3_biometrics.quantum_classifier import QuantumBehavioralClassifier
from src.layer3_biometrics.trust_engine import ContinuousTrustEngine, SecurityState
from src.pipeline.master_security_gate import QuantumCyberSecurityGate

class TestQuantumCyber(unittest.TestCase):

    def test_layer1_puf(self):
        """Test Layer 1 PUF Enrollment, Noise tolerance & Key Reproduction."""
        puf_service = PUFAuthenticationService(n_stages=64, repetition_factor=5)
        enrollment = puf_service.enroll_device()
        self.assertEqual(enrollment["status"], "ENROLLED")
        self.assertIsNotNone(puf_service.root_puf_key)

        ok, auth_data = puf_service.authenticate_device()
        self.assertTrue(ok)
        self.assertEqual(auth_data["root_key"], puf_service.root_puf_key)

    def test_layer2_tpm_integrity_and_tampering(self):
        """Test Layer 2 TPM Sealing, Valid Unseal, and Rejection on Tampering."""
        tpm = TPMBindingService()
        dummy_puf_key = b"TEST_PUF_KEY_BYTES_32_LENGTH_012"

        seal_res = tpm.seal_puf_key(dummy_puf_key)
        self.assertEqual(seal_res["status"], "SEALED")

        # Unseal on untampered platform
        ok, unsealed_key, rep = tpm.verify_and_unseal()
        self.assertTrue(ok)
        self.assertEqual(unsealed_key, dummy_puf_key)

        # Simulate tampering
        tpm.simulate_platform_tamper(14, "TAMPER_TEST_PAYLOAD")
        tamper_ok, _, tamper_rep = tpm.verify_and_unseal()
        self.assertFalse(tamper_ok)

    def test_layer3_behavioral_biometrics(self):
        """Test Layer 3 Dataset loading and Classical Random Forest training."""
        data_path = os.path.join(BASE_DIR, "data", "behavioral_biometrics.csv")
        df = pd.read_csv(data_path)
        self.assertGreaterEqual(len(df), 1000)

        clf = ClassicalBehavioralClassifier(model_type="random_forest")
        metrics = clf.train(df)
        self.assertGreater(metrics["accuracy"], 0.90)

    def test_quantum_classifier(self):
        """Test Step 7 Quantum-Inspired Variational Quantum Classifier (PennyLane)."""
        data_path = os.path.join(BASE_DIR, "data", "behavioral_biometrics.csv")
        df = pd.read_csv(data_path)

        qml_clf = QuantumBehavioralClassifier(n_qubits=4, n_layers=2)
        metrics = qml_clf.train(df, n_epochs=3, max_samples=150)
        self.assertIn("qml_accuracy", metrics)
        self.assertGreater(metrics["qml_accuracy"], 0.85)

    def test_trust_score_engine(self):
        """Test Continuous Trust Score decay and threat escalation."""
        engine = ContinuousTrustEngine(initial_score=90.0)
        self.assertEqual(engine.current_state, SecurityState.TRUSTED)

        # Feed 10 consecutive impostor anomalies
        for _ in range(10):
            engine.update(0.05, "Impostor_Detected")

        self.assertEqual(engine.current_state, SecurityState.IMPOSTOR_LOCKED)

if __name__ == "__main__":
    unittest.main()
