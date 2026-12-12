"""
Master Pipeline: Quantum Cyber 3-Layer Security Orchestrator
Coordinates:
  Layer 1: Software PUF Authentication
  Layer 2: TPM-Binded PCR Integrity & Cryptographic Sealing
  Layer 3: Behavioral Biometrics Continuous Trust Scoring (Classical ML & Quantum-Inspired ML)
"""

import time
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from ..layer1_puf.puf_service import PUFAuthenticationService
from ..layer2_tpm.tpm_service import TPMBindingService
from ..layer3_biometrics.ml_classifier import ClassicalBehavioralClassifier
from ..layer3_biometrics.quantum_classifier import QuantumBehavioralClassifier
from ..layer3_biometrics.trust_engine import ContinuousTrustEngine, SecurityState

class QuantumCyberSecurityGate:
    """
    Unified 3-Layer Security Gate for Laptop & Commercial Application Access Control.
    """
    def __init__(self, use_quantum: bool = True):
        self.use_quantum = use_quantum

        # Layer 1: Software PUF
        self.puf_service = PUFAuthenticationService()

        # Layer 2: TPM Binding
        self.tpm_service = TPMBindingService()

        # Layer 3: Behavioral Biometrics (Classical & Quantum)
        self.classical_clf = ClassicalBehavioralClassifier(model_type="random_forest")
        self.quantum_clf = QuantumBehavioralClassifier(n_qubits=4, n_layers=2)
        self.trust_engine = ContinuousTrustEngine(initial_score=90.0)

        self.is_initialized = False

    def initialize_system(self, training_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Performs baseline enrollment:
        1. Enrolls Layer 1 PUF device
        2. Seals Layer 1 Root PUF key to Layer 2 TPM Platform Configuration Registers (PCRs)
        3. Trains Layer 3 Classical & Quantum Behavioral Biometrics Models
        """
        # 1. Layer 1 Enrollment
        puf_enrollment = self.puf_service.enroll_device()

        # 2. Layer 2 Sealing
        puf_key = self.puf_service.root_puf_key
        tpm_sealing = self.tpm_service.seal_puf_key(puf_key)

        # 3. Layer 3 Training
        classical_metrics = self.classical_clf.train(training_data)
        qml_metrics = self.quantum_clf.train(training_data, n_epochs=6, max_samples=250)

        self.is_initialized = True

        return {
            "status": "INITIALIZED",
            "layer1_puf": puf_enrollment,
            "layer2_tpm": tpm_sealing,
            "layer3_classical_metrics": classical_metrics,
            "layer3_quantum_metrics": qml_metrics
        }

    def verify_static_perimeter(self) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Executes Gate 1 (PUF) and Gate 2 (TPM).
        Both must pass to establish a boot/login session.
        """
        # Gate 1: Software PUF Authentication
        puf_ok, puf_data = self.puf_service.authenticate_device()
        if not puf_ok:
            return False, "GATE_1_FAILED: PUF Challenge-Response Mismatch", {"puf": puf_data}

        # Gate 2: TPM Platform Integrity Verification & Unsealing
        tpm_ok, unsealed_key, tpm_data = self.tpm_service.verify_and_unseal()
        if not tpm_ok:
            return False, "GATE_2_FAILED: TPM PCR Platform Integrity Violation", {
                "puf": puf_data,
                "tpm": tpm_data
            }

        # Verify key equivalence
        if unsealed_key != puf_data["root_key"]:
            return False, "GATE_2_FAILED: Cryptographic binding failure between PUF and TPM", {}

        return True, "STATIC_PERIMETER_PASSED", {
            "puf": puf_data,
            "tpm": tpm_data
        }

    def process_behavioral_telemetry(self, telemetry_sample: Dict[str, float]) -> Dict[str, Any]:
        """
        Gate 3: Processes continuous keystroke/mouse dynamics sample using Classical or Quantum ML.
        Updates Continuous Trust Score and returns active security state.
        """
        if self.use_quantum:
            pred, validity_prob = self.quantum_clf.predict_sample(telemetry_sample)
            model_used = "Quantum_Inspired_VQC"
        else:
            pred, validity_prob = self.classical_clf.predict_sample(telemetry_sample)
            model_used = "Classical_Random_Forest"

        trust_entry = self.trust_engine.update(validity_prob, event_source=model_used)

        return {
            "model_used": model_used,
            "valid_user_prediction": bool(pred == 1),
            "validity_probability": round(validity_prob, 4),
            "trust_score": trust_entry["trust_score"],
            "security_state": trust_entry["state"],
            "action": trust_entry["action_required"]
        }
