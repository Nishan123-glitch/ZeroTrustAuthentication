"""Generates the comprehensive Quantum Cyber Jupyter Notebook."""

import json
import os

notebook = {
    "cells": [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# 🛡️ Quantum Cyber: 3-Layer Zero-Trust Security Architecture\n",
                "### Continuous Behavioral Biometrics & Quantum-Inspired Machine Learning (QML)\n",
                "---\n",
                "**Project Architecture:**\n",
                "1. **Layer 1:** Hardware-Intrinsic Software PUF (Physically Unclonable Function) Authentication.\n",
                "2. **Layer 2:** TPM 2.0 Platform Configuration Register (PCR) Sealing & Cryptographic Binding.\n",
                "3. **Layer 3:** Continuous Behavioral Biometrics (Keystroke & Mouse Dynamics) & Dynamic Trust Scoring.\n",
                "4. **Step 7:** Quantum-Inspired Machine Learning (PennyLane Variational Quantum Classifier - VQC)."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Step 1: Environment & Dependency Verification\n",
                "import os, sys\n",
                "sys.path.append(os.path.abspath('..'))\n",
                "os.environ['MPLCONFIGDIR'] = os.path.abspath('../.cache')\n",
                "\n",
                "import pennylane as qml\n",
                "import sklearn\n",
                "import cryptography\n",
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "\n",
                "print(f\"✅ PennyLane QML Version: {qml.__version__}\")\n",
                "print(f\"✅ Scikit-Learn Version:  {sklearn.__version__}\")\n",
                "print(f\"✅ Cryptography Version:  {cryptography.__version__}\")\n",
                "print(\"🚀 Environment ready for Quantum Cyber execution!\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 🔐 Layer 1: Software PUF (Physically Unclonable Function)\n",
                "Physical silicon micro-variations are emulated via sub-microsecond CPU timing jitter and host entropy.\n",
                "A **Fuzzy Extractor** (`Gen`, `Rep`) with error-correcting codes extracts a stable 256-bit cryptographic root key despite thermal/temporal operational noise."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "from src.layer1_puf.puf_service import PUFAuthenticationService\n",
                "from src.layer1_puf.arbiter_puf import ArbiterPUF\n",
                "\n",
                "puf_service = PUFAuthenticationService(n_stages=64, repetition_factor=5)\n",
                "enrollment = puf_service.enroll_device()\n",
                "\n",
                "print(f\"Device Intrinsic PUF Seed: {enrollment['device_seed']}\")\n",
                "print(f\"Root PUF Key Fingerprint:  {enrollment['key_fingerprint']}\")\n",
                "print(f\"Helper Data Codeword:      {enrollment['codeword_length']} bits\")\n",
                "\n",
                "# Evaluate Reliability & Uniqueness\n",
                "test_ch = puf_service.puf.generate_random_challenges(128, seed=42)\n",
                "reliability = puf_service.puf.evaluate_reliability(test_ch, num_trials=30)\n",
                "rogue_puf = ArbiterPUF(n_stages=64, device_seed=0xDEADBEEF12345678)\n",
                "uniqueness = ArbiterPUF.evaluate_uniqueness(puf_service.puf, rogue_puf, test_ch)\n",
                "\n",
                "print(f\"Intra-Device Reliability (Noise-resistant): {reliability:.2f}%\")\n",
                "print(f\"Inter-Device Uniqueness (Device-bound):     {uniqueness:.2f}%\")\n",
                "\n",
                "# Authenticate & Derive Session Token\n",
                "auth_ok, auth_data = puf_service.authenticate_device()\n",
                "print(f\"PUF Authentication: {'PASSED' if auth_ok else 'FAILED'} (Latency: {auth_data['puf_latency_ms']:.2f} ms)\")\n",
                "puf_root_key = auth_data['root_key']"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 🔒 Layer 2: TPM 2.0 Platform Configuration Register (PCR) Binding\n",
                "The Layer 1 PUF Key is sealed to the laptop's hardware Platform Configuration Registers (PCRs).\n",
                "If an attacker tampers with the BIOS, OS Kernel, Bootloader, or attempts VM injection, PCR values diverge and the TPM **refuses to unseal the key**."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "from src.layer2_tpm.tpm_service import TPMBindingService\n",
                "\n",
                "tpm = TPMBindingService()\n",
                "\n",
                "# 1. Read PCRs\n",
                "print(\"--- TPM 2.0 Baseline PCR State ---\")\n",
                "for reg, val in tpm.pcr_bank.get_summary().items():\n",
                "    print(f\"{reg:<45}: {val}\")\n",
                "\n",
                "# 2. Seal Layer 1 PUF Key\n",
                "seal_result = tpm.seal_puf_key(puf_root_key, pcr_indices=[0, 1, 4, 7, 14, 15])\n",
                "print(f\"\\n[+] Key Sealed to PCR Policy {seal_result['pcr_policy']}\")\n",
                "print(f\"    Policy Digest: {seal_result['policy_digest']}\")\n",
                "\n",
                "# 3. Normal Unseal\n",
                "ok, unsealed_key, rep = tpm.verify_and_unseal()\n",
                "print(f\"\\n[+] Unseal on Healthy Machine: {ok} -> {rep['message']}\")\n",
                "assert unsealed_key == puf_root_key\n",
                "\n",
                "# 4. Simulate Evil Maid / Kernel Tamper Attack\n",
                "tpm.simulate_platform_tamper(14, \"MALICIOUS_KERNEL_HOOK\")\n",
                "tamper_ok, _, tamper_rep = tpm.verify_and_unseal()\n",
                "print(f\"[!] Unseal After Platform Attack: {tamper_ok} -> {tamper_rep['message']}\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## ⌨️ Layer 3: Behavioral Biometrics Dataset (Keystroke & Mouse Dynamics)\n",
                "Continuous monitoring of laptop user interactions: hold times, flight times, typing cadence (WPM), mouse speed, curvature, and jerk."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "df = pd.read_csv('../data/behavioral_biometrics.csv')\n",
                "print(f\"Total behavioral telemetry samples: {len(df)}\")\n",
                "print(df['user_profile'].value_counts())\n",
                "display(df.head(4))\n",
                "\n",
                "# Visualization of Keystroke vs Mouse Dynamics\n",
                "fig, axes = plt.subplots(1, 2, figsize=(14, 5))\n",
                "for profile, group in df.groupby('user_profile'):\n",
                "    axes[0].scatter(group['mean_hold_time_ms'], group['mean_flight_time_ms'], alpha=0.5, label=profile, s=15)\n",
                "axes[0].set_title('Keystroke Dynamics: Hold Time vs Flight Time')\n",
                "axes[0].set_xlabel('Mean Hold Time (ms)')\n",
                "axes[0].set_ylabel('Mean Flight Time (ms)')\n",
                "axes[0].legend()\n",
                "axes[0].grid(True, linestyle='--', alpha=0.5)\n",
                "\n",
                "for profile, group in df.groupby('user_profile'):\n",
                "    axes[1].scatter(group['mouse_speed_mean'], group['mouse_curvature_ratio'], alpha=0.5, label=profile, s=15)\n",
                "axes[1].set_title('Mouse Dynamics: Speed vs Curvature Ratio')\n",
                "axes[1].set_xlabel('Mouse Velocity (px/s)')\n",
                "axes[1].set_ylabel('Curvature Ratio (Actual / Direct Distance)')\n",
                "axes[1].legend()\n",
                "axes[1].grid(True, linestyle='--', alpha=0.5)\n",
                "\n",
                "plt.tight_layout()\n",
                "plt.show()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 🤖 Classical Machine Learning Baseline\n",
                "Random Forest & SVM classifiers trained to differentiate Valid Laptop Users from Impostors."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "from src.layer3_biometrics.ml_classifier import ClassicalBehavioralClassifier\n",
                "\n",
                "classical_rf = ClassicalBehavioralClassifier(model_type='random_forest')\n",
                "rf_metrics = classical_rf.train(df)\n",
                "print(\"Classical Random Forest Performance:\")\n",
                "for k, v in rf_metrics.items():\n",
                "    print(f\"  - {k:<12}: {v:.4f}\")"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## ⚛️ Step 7: Inspired Quantum Machine Learning (QML)\n",
                "We transform the classical ML model into a **Variational Quantum Classifier (VQC)** using PennyLane.\n",
                "- **Quantum State Encoding:** Biometric features are mapped into quantum state amplitudes and angles.\n",
                "- **Entanglement Layer:** Circular CNOT entangling gates capture non-linear inter-dependencies between keystroke cadence and mouse trajectory.\n",
                "- **Measurement:** Pauli-Z expectation values provide expressible quantum probability boundaries."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "from src.layer3_biometrics.quantum_classifier import QuantumBehavioralClassifier\n",
                "\n",
                "qml_clf = QuantumBehavioralClassifier(n_qubits=4, n_layers=2, learning_rate=0.08)\n",
                "\n",
                "print(\"--- Variational Quantum Circuit Architecture ---\")\n",
                "print(qml_clf.get_circuit_diagram())\n",
                "\n",
                "# Train QML Model\n",
                "print(\"\\nTraining Variational Quantum Classifier (VQC)...\\n\")\n",
                "q_metrics = qml_clf.train(df, n_epochs=5, max_samples=200)\n",
                "for k, v in q_metrics.items():\n",
                "    print(f\"  - {k:<16}: {v:.4f}\" if isinstance(v, float) else f\"  - {k:<16}: {v}\")\n",
                "\n",
                "# Plot Quantum Loss Convergence\n",
                "plt.figure(figsize=(7, 4))\n",
                "plt.plot(range(1, len(qml_clf.loss_history) + 1), qml_clf.loss_history, 'o-', color='purple', linewidth=2)\n",
                "plt.title('Variational Quantum Circuit (VQC) Loss Convergence')\n",
                "plt.xlabel('Epoch')\n",
                "plt.ylabel('Quantum Binary Cross-Entropy Loss')\n",
                "plt.grid(True, linestyle='--', alpha=0.5)\n",
                "plt.show()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 📈 Continuous Trust Scoring & Impostor Threat Neutralization\n",
                "Continuous dynamic trust scoring in action: as the legitimate user works, Trust Score stays high (> 85%).\n",
                "When an impostor takes over, the Trust Score plummets below the threshold (50%), triggering an immediate session lock."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "from src.layer3_biometrics.trust_engine import ContinuousTrustEngine, SecurityState\n",
                "\n",
                "trust_engine = ContinuousTrustEngine(initial_score=92.0, momentum=0.82)\n",
                "history_scores = []\n",
                "labels = []\n",
                "\n",
                "# Phase 1: Valid User typing (4 steps)\n",
                "valid_rows = df[df['is_valid_user'] == 1].iloc[:4]\n",
                "for idx, row in valid_rows.iterrows():\n",
                "    _, prob = qml_clf.predict_sample(row.to_dict())\n",
                "    rec = trust_engine.update(prob, 'Legitimate_User')\n",
                "    history_scores.append(rec['trust_score'])\n",
                "    labels.append('Owner')\n",
                "    print(f\"Owner Session: Trust = {rec['trust_score']:.1f} | Status = {rec['state']}\")\n",
                "\n",
                "# Phase 2: Impostor Intrusion (4 steps)\n",
                "impostor_rows = df[df['user_profile'] == 'Impostor_Aggressive'].iloc[:4]\n",
                "for idx, row in impostor_rows.iterrows():\n",
                "    _, prob = qml_clf.predict_sample(row.to_dict())\n",
                "    rec = trust_engine.update(prob, 'Impostor')\n",
                "    history_scores.append(rec['trust_score'])\n",
                "    labels.append('Impostor')\n",
                "    print(f\"Impostor Session: Trust = {rec['trust_score']:.1f} | Status = {rec['state']} | Action: {rec['action_required']}\")\n",
                "\n",
                "# Plot Trust Score Timeline\n",
                "plt.figure(figsize=(10, 4.5))\n",
                "plt.plot(range(1, len(history_scores) + 1), history_scores, marker='s', color='navy', linewidth=2.5, label='Trust Score')\n",
                "plt.axhline(75, color='green', linestyle='--', label='Trusted Threshold (75)')\n",
                "plt.axhline(50, color='red', linestyle='--', label='Quarantine Threshold (50)')\n",
                "plt.fill_between(range(1, 5), 0, 100, color='green', alpha=0.1, label='Owner Active')\n",
                "plt.fill_between(range(4, 9), 0, 100, color='red', alpha=0.1, label='Impostor Takeover')\n",
                "plt.title('Dynamic Continuous Trust Score Trajectory')\n",
                "plt.xlabel('Time Step (Telemetric Sample Window)')\n",
                "plt.ylabel('Trust Score [0 - 100]')\n",
                "plt.ylim(30, 100)\n",
                "plt.legend(loc='lower left')\n",
                "plt.grid(True, linestyle='--', alpha=0.5)\n",
                "plt.show()"
            ]
        }
    ],
    "metadata": {
        "kernelspec": {
            "display_name": "Quantum Cyber (Python 3.12)",
            "language": "python",
            "name": "quantum-cyber"
        },
        "language_info": {
            "codemirror_mode": {"name": "ipython", "version": 3},
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbformat": 4,
            "nbformat_minor": 2
        }
    },
    "nbformat": 4,
    "nbformat_minor": 2
}

out_path = os.path.join(os.path.dirname(__file__), "notebooks", "Quantum_Cyber_3Layer_Architecture.ipynb")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=2)

print(f"Jupyter Notebook successfully created at: {out_path}")
