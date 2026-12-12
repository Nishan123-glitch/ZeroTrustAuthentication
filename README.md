# 🛡️ Quantum Cyber: 3-Layer Zero-Trust Security Architecture with Quantum-Inspired Machine Learning

Quantum Cyber is an end-to-end, multi-layered security framework designed to protect computing devices against identity cloning, firmware tampering, session hijacking, and insider threats.

---

## 🌟 Architecture Overview

The system operates across **three coordinated security layers**:

```
+-----------------------------------------------------------------------------------------+
|                               QUANTUM CYBER SECURITY GATE                               |
+-----------------------------------------------------------------------------------------+
       |
       v
+-------------------------------+       [Gate 1: Hardware-Intrinsic Identity]
|  Layer 1: Software PUF Auth   | ----> Challenge-Response Pairs (CRP)
|  (Arbiter Delay + Fuzzy Extr) |       Key Derivation via Repetition Codes & HMAC
+-------------------------------+
       |
       |  (Root PUF Key K_PUF)
       v
+-------------------------------+       [Gate 2: Platform Integrity & Sealing]
|  Layer 2: TPM 2.0 Binding     | ----> Platform Configuration Registers (PCR 0..23)
|  (PCR Sealing & Attestation)  |       AES-256-GCM Cryptographic Binding & Tamper Detection
+-------------------------------+
       |
       |  (Trusted Boot / Unsealed Session)
       v
+-------------------------------+       [Gate 3: Continuous Zero-Trust Telemetry]
|  Layer 3: Behavioral Biometrics| ----> Keystroke Dynamics (Hold Time, Flight Time, WPM)
|  & Continuous Trust Scoring   |       Mouse Dynamics (Velocity, Curvature, Jerk)
+-------------------------------+
       |
       |  (Feature Vector X_t)
       v
+-----------------------------------------------------------------------------------------+
|                  ⚛️ STEP 7: QUANTUM-INSPIRED MACHINE LEARNING (QML)                      |
|  - PennyLane Variational Quantum Classifier (VQC) with default.qubit simulator           |
|  - Quantum Feature Map: Angle Embedding with Hadamard Superposition                     |
|  - Quantum Entanglement: Circular CNOT Ring Topology                                    |
|  - Measurement: Pauli-Z Expectation Value -> Continuous Validity Probability            |
+-----------------------------------------------------------------------------------------+
       |
       v
+-----------------------------------------------------------------------------------------+
|                        CONTINUOUS TRUST SCORE ENGINE [0 - 100]                          |
|  - Trust >= 75:  TRUSTED (Full Access)                                                  |
|  - 50 <= T < 75: ELEVATED RISK (Warning / Layer 1 PUF Re-authentication triggered)       |
|  - Trust < 50:   IMPOSTOR LOCKED (Session Quarantined, Keys Evicted, Laptop Locked)     |
+-----------------------------------------------------------------------------------------+
```

---

## 🎮 Aegis-Q Sovereign Command Console (Real-World Application)

Quantum Cyber is now integrated into a fully functional, highly interactive real-world enterprise/defense platform: **Aegis-Q Sovereign Command**.

### 🌟 Key Application Features:
1. **Persistent Zero-Trust HUD (Always Visible across every module)**:
   - Dynamic Circular **Trust Score Gauge** (0–100) with color transitions:
     - 🟢 **TRUSTED** ($\ge 75$)
     - 🟡 **ELEVATED RISK** ($50 - 74$)
     - 🔴 **IMPOSTOR LOCKED** ($< 50$)
   - Live **SVG Sparkline** showing the last 25 real-time trust evaluations.
   - Live indicator pills for **Layer 1 PUF** (hardware seed, latency), **Layer 2 TPM** (PCR state), and **Layer 3 QML** (PennyLane 4-Qubit VQC).
   - **Reviewer Simulation Toolbar**: Switch personas (`Legitimate Operator`, `Impostor: Aggressive`, `Impostor: Hesitant`, `Synthetic Bot`), inject kernel rootkit attacks to corrupt PCR 14, trigger step-up PUF verification, or emergency reset.
2. **Interactive Functional Modules**:
   - 🛰️ **Tactical Fleet & Radar**: Drag-and-drop tactical assets (drones, orbital satellites, cyber nodes) on an active radar canvas to dispatch movement orders.
   - 💰 **Sovereign Treasury Desk**: Slider-driven strategic asset transfers with multi-tier clearance gates ($10K to $2M). High-value transfers are automatically blocked if trust drops or PCRs are tampered.
   - 📡 **Quantum Encrypted Intelligence Wire**: Draft and transmit tactical cables using Post-Quantum Kyber-1024, Quantum One-Time Pad, or TPM-sealed AES-GCM while natural keystroke dynamics are continuously harvested.
   - 🔬 **Security Architecture Lab**: Interactive CRP generator, fuzzy extractor noise slider (0–15%), live 24-PCR register viewer, and PennyLane quantum circuit ASCII diagram.
   - 📜 **Cyber Threat Audit Matrix**: Searchable, filterable real-time event ledger recording every authentication, telemetry evaluation, and security decision.
3. **Browser-Level Biometric Capture**:
   - `web/static/js/biometrics.js` actively measures real user keystroke hold times, flight times, typing cadence (WPM), mouse velocity, acceleration, jerk, and path curvature, feeding them into the Quantum Variational Circuit!

### 🚀 How to Launch the Application:
```powershell
cd "C:\Users\nisha\Downloads\Desktop\Quantum Cyber"
& .venv\Scripts\python.exe start_app.py
```
Open **`http://127.0.0.1:8080`** in your browser.

---

## 📁 Project Structure

```
Quantum Cyber/
├── .venv/                         # UV-managed Python 3.12 environment
├── data/
│   ├── behavioral_biometrics.csv  # 5,000 real-world behavioral telemetry samples
│   └── dataset_generator.py       # Benchmark synthetic data generator
├── src/
│   ├── layer1_puf/
│   │   ├── arbiter_puf.py         # Multi-stage Arbiter PUF model with delay weights & noise
│   │   ├── fuzzy_extractor.py     # Fuzzy Extractor (Gen & Rep) with error-correcting codes
│   │   ├── hardware_entropy.py    # Sub-microsecond CPU timing jitter harvester
│   │   └── puf_service.py         # Layer 1 Authentication & Challenge-Response Service
│   ├── layer2_tpm/
│   │   ├── tpm_pcr.py             # TPM 2.0 24-register PCR bank & SHA-256 extension
│   │   ├── tpm_crypto.py          # Storage Root Key (SRK) and PCR Policy Sealing/Unsealing
│   │   └── tpm_service.py         # Layer 2 TPM Binding Service & Platform Tamper Simulator
│   ├── layer3_biometrics/
│   │   ├── feature_extraction.py  # Keystroke & mouse feature preprocessor & PCA mapping
│   │   ├── ml_classifier.py       # Classical Machine Learning baseline (Random Forest / SVM)
│   │   ├── quantum_classifier.py  # Quantum-Inspired Machine Learning (PennyLane VQC)
│   │   └── trust_engine.py        # Sliding-window Continuous Trust Score State Machine
│   └── pipeline/
│       └── master_security_gate.py# Master Orchestrator linking Layer 1 + 2 + 3
├── notebooks/
│   └── Quantum_Cyber_3Layer_Architecture.ipynb  # Interactive review notebook
├── tests/
│   └── test_all.py                # Comprehensive test suite (100% passing)
├── run_demo.py                    # Complete end-to-end presentation demo script
├── README.md                      # This documentation
└── REVIEW_PRESENTATION_GUIDE.md   # Presentation script for your online review
```

---

## 🚀 How to Run

### Option 1: Run the Complete Prototype Demo (CLI)
From the `Quantum Cyber` directory:
```powershell
& .venv\Scripts\python.exe run_demo.py
```
This runs all 7 stages with colorized and formatted output, demonstrating:
1. PUF Enrollment & Noise-resistant key reproduction.
2. TPM PCR Sealing & Evil-Maid tamper rejection.
3. Dataset loading & Classical ML training.
4. PennyLane Quantum Circuit visualization & VQC training.
5. Live continuous trust score tracking transitioning from Legitimate User to Impostor Threat Neutralization.

### Option 2: Open and Run the Jupyter Notebook
Start Jupyter Notebook using the virtual environment:
```powershell
& .venv\Scripts\python.exe -m jupyter notebook notebooks\Quantum_Cyber_3Layer_Architecture.ipynb
```
Select the **`Quantum Cyber (Python 3.12)`** kernel from the top-right kernel dropdown.

### Option 3: Run the Automated Unit Tests
```powershell
& .venv\Scripts\python.exe tests\test_all.py
```

---

## 🔬 Technical Details of the 3 Layers

### Layer 1: Software PUF (Physically Unclonable Function)
- Emulates hardware micro-variations using CPU cycle counter jitter (`rdtsc` / `time.perf_counter_ns`) mixed with hardware device markers.
- Multi-stage Arbiter delay path model calculates cumulative delay difference:
  $$\Delta(C) = \vec{\omega}^T \vec{\Phi}(C) + \epsilon_{noise}$$
- A **Fuzzy Extractor** guarantees 100% reproducible 256-bit cryptographic keys across queries despite operational noise, using repetition codes and HMAC-SHA256 verification.

### Layer 2: TPM 2.0 PCR Binding
- Adheres to TCG TPM 2.0 specifications.
- Seals the Layer 1 PUF key using AES-256-GCM and HKDF-SHA256 bound to Platform Configuration Registers:
  - PCR 0: BIOS / Firmware
  - PCR 1: Motherboard configuration
  - PCR 4: Boot Manager
  - PCR 7: Secure Boot
  - PCR 14: OS Kernel integrity
  - PCR 15: Security Application state
- Any platform modification (kernel rootkit, memory injection, unauthorized OS boot) changes the PCR policy digest, causing the TPM to immediately refuse unsealing.

### Layer 3: Continuous Behavioral Biometrics
- Continuously extracts 10 keystroke and mouse dynamics metrics:
  - Hold time mean & standard deviation
  - Flight time mean & standard deviation
  - Typing speed (WPM)
  - Mouse movement velocity, trajectory curvature, and jerk
  - Click duration and error correction rate (backspace ratio)
- Evaluated against a benchmark dataset of 5,000 samples covering Legitimate Users and 3 Impostor profiles (Aggressive, Hesitant, Synthetic Bot).

### Step 7: Quantum-Inspired Machine Learning (PennyLane VQC)
- Features are projected into a 4-qubit Hilbert space using Angle Embedding with Hadamard superpositions.
- A strongly entangling parameterized quantum circuit (PQC) applies rotational gates ($R_x, R_y, R_z$) and circular CNOT entanglement to capture deep cross-modal correlations between typing cadence and cursor movement.
- Trained with Adam optimizer on quantum simulator `default.qubit` to generate continuous validity probabilities.
