"""
Quantum Cyber: 3-Layer Security Architecture Prototype Runner
Demonstrates all 7 Core Project Capabilities:
1. Environment & Architecture Overview
2. Layer 1: Software PUF Authentication & Fuzzy Key Extraction
3. Layer 2: TPM 2.0 PCR Sealing & Platform Binding
4. Layer 3: Behavioral Biometrics Pattern Dataset (5,000 samples)
5. Layer 3: Classical Machine Learning Classification (Random Forest / SVM)
6. Step 7: Quantum-Inspired Machine Learning (PennyLane Variational Quantum Classifier - VQC)
7. End-to-End Continuous Trust Scoring & Impostor Threat Neutralization
"""

import os
import sys
import time
import pandas as pd
import numpy as np

# Set cache dir to avoid matplotlib warnings
os.environ["MPLCONFIGDIR"] = os.path.join(os.path.dirname(__file__), ".cache")

# Add project root to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.layer1_puf.puf_service import PUFAuthenticationService
from src.layer1_puf.arbiter_puf import ArbiterPUF
from src.layer2_tpm.tpm_service import TPMBindingService
from src.layer3_biometrics.ml_classifier import ClassicalBehavioralClassifier
from src.layer3_biometrics.quantum_classifier import QuantumBehavioralClassifier
from src.layer3_biometrics.trust_engine import ContinuousTrustEngine, SecurityState
from src.pipeline.master_security_gate import QuantumCyberSecurityGate

def print_banner():
    banner = """
================================================================================
           QUANTUM CYBER: 3-LAYER QUANTUM-INSPIRED SECURITY ARCHITECTURE
                     Continuous Zero-Trust Laptop Protection
================================================================================
  [Layer 1] Hardware-Intrinsic Software PUF (Physically Unclonable Function)
  [Layer 2] TPM 2.0 Cryptographic PCR Binding & State-Sealed Storage
  [Layer 3] Laptop Behavioral Biometrics with Continuous Trust Scoring
  [QML]     Quantum-Inspired Machine Learning (PennyLane Variational Circuit)
================================================================================
"""
    print(banner)

def demo_layer1():
    print("\n" + "="*80)
    print(" [STAGE 1] LAYER 1: SOFTWARE PUF (PHYSICALLY UNCLONABLE FUNCTION)")
    print("="*80)
    puf_service = PUFAuthenticationService(n_stages=64, repetition_factor=5)

    print("[+] Step 1.1: Harvesting sub-microsecond CPU jitter & platform entropy...")
    enrollment = puf_service.enroll_device()
    print(f"    - Device Intrinsic PUF Seed: {enrollment['device_seed']}")
    print(f"    - Challenge Stages:          {enrollment['stages']} bits")
    print(f"    - Helper Data Codeword:      {enrollment['codeword_length']} bits")
    print(f"    - Root PUF Key Fingerprint:  {enrollment['key_fingerprint']}")

    print("\n[+] Step 1.2: Evaluating Intra-Device Reliability vs Inter-Device Uniqueness...")
    test_ch = puf_service.puf.generate_random_challenges(128, seed=42)
    rel = puf_service.puf.evaluate_reliability(test_ch, num_trials=30)
    puf_rogue = ArbiterPUF(n_stages=64, device_seed=0xDEADBEEF12345678)
    uniq = ArbiterPUF.evaluate_uniqueness(puf_service.puf, puf_rogue, test_ch)
    print(f"    - Intra-Device Reliability (under thermal/bus noise): {rel:.2f}% (Target: >95%)")
    print(f"    - Inter-Device Uniqueness (different hardware):       {uniq:.2f}% (Target: ~50%)")

    print("\n[+] Step 1.3: Real-Time Operational Authentication via Fuzzy Extractor...")
    ok, auth_data = puf_service.authenticate_device()
    print(f"    - Authentication Result:     {'PASSED' if ok else 'FAILED'}")
    print(f"    - Cryptographic Token:       {auth_data['session_token'][:32]}...")
    print(f"    - Execution Latency:         {auth_data['puf_latency_ms']:.3f} ms")
    return puf_service, auth_data["root_key"]

def demo_layer2(puf_root_key: bytes):
    print("\n" + "="*80)
    print(" [STAGE 2] LAYER 2: TPM 2.0 PLATFORM INTEGRITY & BINDING")
    print("="*80)
    tpm = TPMBindingService()

    print("[+] Step 2.1: Reading Baseline TPM Platform Configuration Registers (PCRs)...")
    for k, v in tpm.pcr_bank.get_summary().items():
        print(f"    - {k:<45}: {v}")

    print("\n[+] Step 2.2: Sealing Layer 1 PUF Key inside TPM Secure Vault...")
    seal_res = tpm.seal_puf_key(puf_root_key, pcr_indices=[0, 1, 4, 7, 14, 15])
    print(f"    - PCR Policy Target Indices: {seal_res['pcr_policy']}")
    print(f"    - Platform Policy Digest:    {seal_res['policy_digest']}")
    print(f"    - Sealed Ciphertext Sample:  {seal_res['vault_ciphertext_sample']}")
    print(f"    - Cryptographic Cipher:      AES-256-GCM + HKDF-SHA256")

    print("\n[+] Step 2.3: Unsealing on Validated Golden Platform...")
    ok_unseal, unsealed_key, rep = tpm.verify_and_unseal()
    print(f"    - Status:                    {'SUCCESS' if ok_unseal else 'FAILED'}")
    print(f"    - Message:                   {rep['message']}")
    print(f"    - Key Match with Layer 1:    {unsealed_key == puf_root_key}")

    print("\n[+] Step 2.4: Simulating Attack / Evil Maid Platform Tamper (Altering Kernel PCR 14)...")
    tpm.simulate_platform_tamper(14, "MALICIOUS_KERNEL_ROOTKIT_INJECTED")
    ok_tamper, _, rep_tamper = tpm.verify_and_unseal()
    print(f"    - Tampered Unseal Status:    {'SUCCESS' if ok_tamper else 'REJECTED (ATTACK BLOCKED)'}")
    print(f"    - TPM Security Alert:        {rep_tamper['message']}")

def demo_layer3_and_qml():
    print("\n" + "="*80)
    print(" [STAGE 3 & 4] LAYER 3: BEHAVIORAL BIOMETRICS & QUANTUM-INSPIRED ML")
    print("="*80)
    data_path = os.path.join(BASE_DIR, "data", "behavioral_biometrics.csv")
    df = pd.read_csv(data_path)
    print(f"[+] Step 3.1: Loaded Behavioral Biometrics Dataset ({len(df)} samples)")
    print(f"    Profiles: {dict(df['user_profile'].value_counts())}")

    print("\n[+] Step 3.2: Training Classical ML Baseline (Random Forest)...")
    classical_clf = ClassicalBehavioralClassifier(model_type="random_forest")
    c_metrics = classical_clf.train(df)
    for metric, val in c_metrics.items():
        print(f"    - Classical {metric:<12}: {val:.4f}")

    print("\n[+] Step 3.3: Quantum-Inspired Machine Learning (PennyLane VQC)...")
    qml_clf = QuantumBehavioralClassifier(n_qubits=4, n_layers=2, learning_rate=0.08)
    print("    - Quantum Device: PennyLane 'default.qubit' (4 Qubits)")
    print("    - Quantum Feature Map: Angle Embedding with Hadamard Superposition")
    print("    - Quantum Entanglement: Circular CNOT Ring Topology")
    print("\nQuantum Circuit Architecture:")
    print(qml_clf.get_circuit_diagram())

    print("\n[+] Step 3.4: Training Variational Quantum Classifier (VQC)...")
    q_metrics = qml_clf.train(df, n_epochs=5, max_samples=200)
    for metric, val in q_metrics.items():
        print(f"    - {metric:<16}: {val:.4f}" if isinstance(val, float) else f"    - {metric:<16}: {val}")

    return classical_clf, qml_clf, df

def demo_continuous_trust_simulation(classical_clf, qml_clf, df):
    print("\n" + "="*80)
    print(" [STAGE 5] CONTINUOUS ZERO-TRUST SCORE SIMULATION & THREAT DETECTION")
    print("="*80)

    trust_engine = ContinuousTrustEngine(initial_score=92.0, momentum=0.82)
    print(f"Initial Trust Score: {trust_engine.trust_score:.1f} | State: {trust_engine.current_state.value}")

    valid_samples = df[df["is_valid_user"] == 1].iloc[:4]
    impostor_samples = df[df["user_profile"] == "Impostor_Aggressive"].iloc[:4]

    print("\n>>> PHASE A: Legitimate Laptop Owner Working Normally...")
    for idx, row in valid_samples.iterrows():
        sample_dict = row.to_dict()
        pred, prob = qml_clf.predict_sample(sample_dict)
        rec = trust_engine.update(prob, event_source="Quantum_VQC_Legitimate_Typing")
        print(f"  [Sample {idx}] QML Valid Prob: {prob:.4f} | Dynamic Trust Score: {rec['trust_score']:>5.1f} | Status: {rec['state']:<14} | Action: {rec['action_required']}")
        time.sleep(0.05)

    print("\n>>> PHASE B: Owner Leaves Laptop Unattended -> Impostor Takes Control...")
    for idx, row in impostor_samples.iterrows():
        sample_dict = row.to_dict()
        pred, prob = qml_clf.predict_sample(sample_dict)
        rec = trust_engine.update(prob, event_source="Quantum_VQC_Impostor_Detected")
        print(f"  [Sample {idx}] QML Valid Prob: {prob:.4f} | Dynamic Trust Score: {rec['trust_score']:>5.1f} | Status: {rec['state']:<14} | Action: {rec['action_required']}")
        time.sleep(0.05)

    print(f"\nFinal State: {trust_engine.current_state.value}")
    if trust_engine.current_state == SecurityState.IMPOSTOR_LOCKED:
        print("[!] SECURITY PROTOCOL TRIGGERED: Session Frozen, Encryption Keys Evicted, Laptop Locked.")

def main():
    print_banner()
    puf_service, puf_key = demo_layer1()
    demo_layer2(puf_key)
    c_clf, q_clf, df = demo_layer3_and_qml()
    demo_continuous_trust_simulation(c_clf, q_clf, df)
    print("\n" + "="*80)
    print(" ALL 7 PROTOTYPE PHASES EXECUTED SUCCESSFULLY!")
    print(" Ready for tomorrow's review presentation.")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
