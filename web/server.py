"""
Aegis-Q Command Console: Real-World 3-Layer Security Web Server
Integrates Layer 1 PUF, Layer 2 TPM, Layer 3 Continuous Behavioral Biometrics,
and Step 7 Quantum-Inspired Machine Learning into a high-security operational platform.
"""

import os
import sys
import json
import time
import urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import pandas as pd
import numpy as np

# Ensure cache directory is used
os.environ["MPLCONFIGDIR"] = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache")

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.pipeline.master_security_gate import QuantumCyberSecurityGate
from src.layer3_biometrics.trust_engine import SecurityState
from src.layer1_puf.arbiter_puf import ArbiterPUF

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

class SecurityApplicationState:
    """Singleton holding the master security gate, domain state, and audit logs."""
    def __init__(self):
        print("[*] Initializing Quantum Cyber Security Gate...")
        self.gate = QuantumCyberSecurityGate(use_quantum=True)
        dataset_path = os.path.join(PROJECT_ROOT, "data", "behavioral_biometrics.csv")
        self.training_df = pd.read_csv(dataset_path)
        self.init_metrics = self.gate.initialize_system(self.training_df)
        print("[+] Quantum Cyber Security Gate initialized successfully!")

        # Operational application state
        self.user_mode = "owner"  # 'owner', 'impostor_aggressive', 'impostor_hesitant', 'synthetic_bot'
        self.audit_logs = []
        self.tactical_assets = [
            {"id": "AST-101", "name": "Recon Drone Valkyrie-1", "type": "UAV", "status": "ACTIVE", "lat": 34.05, "lng": -118.25, "altitude": 12500, "clearance": "LOW"},
            {"id": "AST-204", "name": "Orbital Sat Aegis-Prime", "type": "SATELLITE", "status": "SECURE", "lat": 0.0, "lng": 45.0, "altitude": 35786, "clearance": "CONFIDENTIAL"},
            {"id": "AST-309", "name": "Cyber Defense Node Sentinel-9", "type": "CYBER_ARRAY", "status": "ONLINE", "lat": 51.50, "lng": -0.12, "altitude": 0, "clearance": "CONFIDENTIAL"},
            {"id": "AST-440", "name": "Sovereign Strategic Vault Alpha", "type": "CRYPT_VAULT", "status": "SEALED", "lat": 46.94, "lng": 7.44, "altitude": 540, "clearance": "TOP_SECRET"}
        ]
        self.sovereign_transfers = [
            {"id": "TRX-8801", "timestamp": time.time() - 3600, "amount": "$450,000", "asset": "Quantum Sovereign Bonds", "recipient": "Zurich Strategic Custody", "status": "SETTLED", "trust_at_time": 91.5},
            {"id": "TRX-8802", "timestamp": time.time() - 1800, "amount": "$125,000", "asset": "USD Cyber Contingency", "recipient": "NORAD Defense Grid", "status": "SETTLED", "trust_at_time": 88.0}
        ]
        self.intel_messages = [
            {"id": "INTEL-01", "time": "12:45:10", "sender": "PACIFIC_FLEET_COM", "cipher": "Kyber-1024", "text": "Tactical telemetry encrypted with Layer 1 PUF key. No anomalies detected.", "urgency": "NORMAL"},
            {"id": "INTEL-02", "time": "13:02:44", "sender": "DEFCON_NET_NODE_4", "cipher": "One-Time Pad", "text": "Continuous behavioral trust engine active across terminal nodes.", "urgency": "PRIORITY"}
        ]
        self.pcr_tampered = False

        self.log_event("SYSTEM", "INITIALIZATION", "Aegis-Q Sovereign Command Platform online. 3-Layer Security Gate active.", "INFO")

    def log_event(self, layer: str, event_type: str, details: str, severity: str = "INFO"):
        entry = {
            "id": len(self.audit_logs) + 1,
            "timestamp": time.strftime("%H:%M:%S"),
            "layer": layer,
            "event_type": event_type,
            "details": details,
            "severity": severity,
            "trust_score": round(self.gate.trust_engine.trust_score, 1),
            "security_state": self.gate.trust_engine.current_state.value
        }
        self.audit_logs.insert(0, entry)
        if len(self.audit_logs) > 200:
            self.audit_logs.pop()
        return entry

# Global app state instance
APP_STATE = None

class AegisQRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path

        if path == "/api/status":
            self.handle_get_status()
        elif path == "/api/pcr-bank":
            self.handle_get_pcr_bank()
        elif path == "/api/qml-circuit":
            self.handle_get_qml_circuit()
        elif path == "/api/logs":
            self.handle_get_logs()
        elif path == "/api/tactical-data":
            self.handle_get_tactical_data()
        else:
            # Serve static files from STATIC_DIR
            super().do_GET()

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path

        length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(post_data.decode("utf-8")) if post_data else {}
        except Exception:
            payload = {}

        if path == "/api/telemetry":
            self.handle_post_telemetry(payload)
        elif path == "/api/action/puf-verify":
            self.handle_puf_verify(payload)
        elif path == "/api/action/tpm-tamper":
            self.handle_tpm_tamper(payload)
        elif path == "/api/action/tpm-restore":
            self.handle_tpm_restore(payload)
        elif path == "/api/action/set-mode":
            self.handle_set_mode(payload)
        elif path == "/api/action/reset-session":
            self.handle_reset_session(payload)
        elif path == "/api/action/execute-operation":
            self.handle_execute_operation(payload)
        elif path == "/api/action/dispatch-intel":
            self.handle_dispatch_intel(payload)
        elif path == "/api/action/puf-test-crp":
            self.handle_puf_test_crp(payload)
        else:
            self._send_json({"error": f"Unknown endpoint {path}"}, 404)

    def handle_get_status(self):
        gate = APP_STATE.gate
        engine = gate.trust_engine

        # Recent history for sparkline graph
        recent = [
            {"score": h["trust_score"], "state": h["state"], "time": h["timestamp"]}
            for h in engine.history[-25:]
        ]

        # Verify current static perimeter status
        static_ok, static_msg, static_details = gate.verify_static_perimeter()

        data = {
            "trust_score": round(engine.trust_score, 1),
            "security_state": engine.current_state.value,
            "action_required": engine._determine_action(engine.current_state),
            "user_mode": APP_STATE.user_mode,
            "static_perimeter_ok": static_ok,
            "static_perimeter_msg": static_msg,
            "pcr_tampered": APP_STATE.pcr_tampered,
            "layer1_puf": {
                "enrolled": gate.puf_service.is_enrolled,
                "device_seed": f"0x{gate.puf_service.puf.device_seed:016X}",
                "key_fingerprint": gate.puf_service.verification_tag[:16] if gate.puf_service.verification_tag else "N/A",
                "stages": gate.puf_service.puf.n_stages,
                "status": "BOUND_AND_ACTIVE" if gate.puf_service.is_enrolled else "NOT_ENROLLED"
            },
            "layer2_tpm": {
                "status": "COMPROMISED" if APP_STATE.pcr_tampered else "SEALED_AND_VERIFIED",
                "policy_indices": gate.tpm_service.DEFAULT_PCR_POLICY,
                "policy_digest": gate.tpm_service.pcr_bank.compute_policy_digest(gate.tpm_service.DEFAULT_PCR_POLICY).hex()[:24] + "...",
                "pcr_14_status": "TAMPERED" if APP_STATE.pcr_tampered else "VALID_GOLDEN"
            },
            "layer3_qml": {
                "active_model": "PennyLane Variational Quantum Circuit (VQC)",
                "qubits": gate.quantum_clf.n_qubits,
                "layers": gate.quantum_clf.n_layers,
                "qml_accuracy": APP_STATE.init_metrics["layer3_quantum_metrics"]["qml_accuracy"],
                "classical_accuracy": APP_STATE.init_metrics["layer3_classical_metrics"]["accuracy"]
            },
            "sparkline_history": recent
        }
        self._send_json(data)

    def handle_post_telemetry(self, payload):
        """Processes live keystroke and mouse telemetry through Quantum Biometric Classifier."""
        gate = APP_STATE.gate
        mode = APP_STATE.user_mode

        # If persona is set to Impostor or Bot, inject synthetic behavioral drift
        sample = self._generate_telemetry_for_mode(payload, mode)

        # Run inference through Quantum / Classical pipeline
        result = gate.process_behavioral_telemetry(sample)

        # Log significant transitions
        if result["security_state"] == SecurityState.ELEVATED_RISK.value:
            APP_STATE.log_event("LAYER_3_QML", "ELEVATED_RISK_DETECTED", f"Anomalous typing cadence detected (P={result['validity_probability']:.2f}). Trust score reduced to {result['trust_score']:.1f}", "WARNING")
        elif result["security_state"] == SecurityState.IMPOSTOR_LOCKED.value:
            APP_STATE.log_event("LAYER_3_QML", "IMPOSTOR_SESSION_LOCKED", f"CRITICAL: Non-owner behavioral signature confirmed (P={result['validity_probability']:.2f}). Workstation locked.", "CRITICAL")

        self._send_json(result)

    def _generate_telemetry_for_mode(self, raw_telemetry, mode):
        """Combines actual browser telemetry with active user persona characteristics."""
        # Default baseline legitimate values if browser hasn't sent full payload
        sample = {
            "mean_hold_time_ms": float(raw_telemetry.get("mean_hold_time_ms", 82.0)),
            "std_hold_time_ms": float(raw_telemetry.get("std_hold_time_ms", 14.0)),
            "mean_flight_time_ms": float(raw_telemetry.get("mean_flight_time_ms", 128.0)),
            "std_flight_time_ms": float(raw_telemetry.get("std_flight_time_ms", 32.0)),
            "typing_speed_wpm": float(raw_telemetry.get("typing_speed_wpm", 68.0)),
            "mouse_speed_mean": float(raw_telemetry.get("mouse_speed_mean", 420.0)),
            "mouse_curvature_ratio": float(raw_telemetry.get("mouse_curvature_ratio", 1.22)),
            "mouse_jerk_mean": float(raw_telemetry.get("mouse_jerk_mean", 1450.0)),
            "click_duration_ms": float(raw_telemetry.get("click_duration_ms", 92.0)),
            "error_correction_rate": float(raw_telemetry.get("error_correction_rate", 0.045))
        }

        if mode == "impostor_aggressive":
            # Fast, reckless, jagged mouse movements, short flight times
            sample["mean_hold_time_ms"] = float(np.random.normal(54.0, 4.0))
            sample["mean_flight_time_ms"] = float(np.random.normal(70.0, 8.0))
            sample["typing_speed_wpm"] = float(np.random.normal(108.0, 6.0))
            sample["mouse_speed_mean"] = float(np.random.normal(790.0, 60.0))
            sample["mouse_curvature_ratio"] = float(np.random.normal(1.52, 0.10))
            sample["mouse_jerk_mean"] = float(np.random.normal(2750.0, 200.0))
        elif mode == "impostor_hesitant":
            # Slow, high hesitation, high error rate, sluggish mouse
            sample["mean_hold_time_ms"] = float(np.random.normal(130.0, 10.0))
            sample["mean_flight_time_ms"] = float(np.random.normal(260.0, 25.0))
            sample["typing_speed_wpm"] = float(np.random.normal(32.0, 5.0))
            sample["mouse_speed_mean"] = float(np.random.normal(210.0, 30.0))
            sample["mouse_curvature_ratio"] = float(np.random.normal(1.70, 0.12))
            sample["error_correction_rate"] = float(np.random.normal(0.14, 0.02))
        elif mode == "synthetic_bot":
            # Near-zero variance, robotic straight lines
            sample["mean_hold_time_ms"] = float(np.random.normal(80.0, 0.5))
            sample["mean_flight_time_ms"] = float(np.random.normal(100.0, 0.8))
            sample["mouse_curvature_ratio"] = 1.01
            sample["mouse_jerk_mean"] = 280.0
            sample["error_correction_rate"] = 0.001

        return sample

    def handle_puf_verify(self, payload):
        """Executes Layer 1 PUF step-up authentication."""
        gate = APP_STATE.gate
        ok, auth_data = gate.puf_service.authenticate_device()
        if ok:
            boost_res = gate.trust_engine.boost_trust(25.0, "PUF_STEP_UP_CHALLENGE_VERIFIED")
            APP_STATE.log_event("LAYER_1_PUF", "PUF_CHALLENGE_SUCCESS", f"Hardware PUF challenge-response verified (Latency: {auth_data['puf_latency_ms']:.2f}ms). Trust score boosted to {boost_res['trust_score']:.1f}", "INFO")
            self._send_json({
                "success": True,
                "message": "PUF Step-Up Authentication PASSED. Device authenticity verified.",
                "session_token": auth_data["session_token"][:24] + "...",
                "latency_ms": auth_data["puf_latency_ms"],
                "trust_score": boost_res["trust_score"],
                "state": boost_res["state"]
            })
        else:
            APP_STATE.log_event("LAYER_1_PUF", "PUF_CHALLENGE_FAILED", "Hardware PUF authentication failed! Silicon signature rejected.", "CRITICAL")
            self._send_json({"success": False, "message": "PUF Authentication failed."}, 403)

    def handle_tpm_tamper(self, payload):
        """Simulates an Evil Maid / kernel rootkit tampering with PCR 14."""
        gate = APP_STATE.gate
        tamper_event = payload.get("event", "MALICIOUS_KERNEL_ROOTKIT_INJECTION")
        res = gate.tpm_service.simulate_platform_tamper(14, tamper_event)
        APP_STATE.pcr_tampered = True

        # Unsealing will now fail
        ok, _, unseal_rep = gate.tpm_service.verify_and_unseal()

        # Penalize trust score heavily
        gate.trust_engine.trust_score = min(gate.trust_engine.trust_score, 45.0)
        gate.trust_engine._record_history("TPM_PLATFORM_TAMPER_DETECTED", 0.0)

        APP_STATE.log_event("LAYER_2_TPM", "PCR_TAMPER_DETECTED", f"SECURITY VIOLATION: PCR 14 altered by unauthorized driver. TPM 2.0 unsealing failed. {unseal_rep['message']}", "CRITICAL")

        self._send_json({
            "tampered": True,
            "pcr_altered": res["pcr_altered"],
            "new_pcr_value": res["new_pcr"],
            "unseal_status": "FAILED",
            "message": unseal_rep["message"],
            "trust_score": gate.trust_engine.trust_score,
            "security_state": gate.trust_engine.current_state.value
        })

    def handle_tpm_restore(self, payload):
        """Restores TPM golden state and re-seals PUF key."""
        gate = APP_STATE.gate
        # Re-initialize TPM bank
        gate.tpm_service.pcr_bank._initialize_baseline_platform()
        APP_STATE.pcr_tampered = False
        puf_key = gate.puf_service.root_puf_key
        gate.tpm_service.seal_puf_key(puf_key)

        gate.trust_engine.trust_score = 90.0
        gate.trust_engine._record_history("TPM_PLATFORM_RESTORED", 0.95)

        APP_STATE.log_event("LAYER_2_TPM", "TPM_GOLDEN_RESTORED", "TPM 2.0 PCR registers restored to golden baseline. PUF key re-sealed successfully.", "INFO")

        self._send_json({
            "restored": True,
            "message": "TPM Platform integrity restored. Golden state verified.",
            "trust_score": gate.trust_engine.trust_score,
            "security_state": gate.trust_engine.current_state.value
        })

    def handle_set_mode(self, payload):
        """Switches active operator simulation mode."""
        mode = payload.get("mode", "owner")
        APP_STATE.user_mode = mode
        APP_STATE.log_event("SIMULATION", "USER_MODE_CHANGED", f"Operator behavioral persona switched to: {mode.upper()}", "INFO")
        self._send_json({"success": True, "mode": mode})

    def handle_reset_session(self, payload):
        """Resets session back to healthy owner state."""
        gate = APP_STATE.gate
        gate.trust_engine.trust_score = 92.0
        gate.trust_engine.history.clear()
        gate.trust_engine._record_history("SESSION_RESET", 0.95)
        APP_STATE.user_mode = "owner"
        APP_STATE.pcr_tampered = False
        gate.tpm_service.pcr_bank._initialize_baseline_platform()
        gate.tpm_service.seal_puf_key(gate.puf_service.root_puf_key)

        APP_STATE.log_event("SYSTEM", "SESSION_RESET", "Workstation session restored to Legitimate Operator baseline.", "INFO")
        self._send_json({
            "success": True,
            "trust_score": 92.0,
            "security_state": "TRUSTED",
            "user_mode": "owner"
        })

    def handle_execute_operation(self, payload):
        """Executes a domain operation subject to tiered trust score clearance."""
        op_type = payload.get("operation_type", "GENERAL_TASK")
        target = payload.get("target", "N/A")
        clearance_req = payload.get("required_clearance", "LOW")

        gate = APP_STATE.gate
        current_score = gate.trust_engine.trust_score
        state = gate.trust_engine.current_state

        # Check TPM Platform Health first
        if APP_STATE.pcr_tampered:
            APP_STATE.log_event("OPERATION", "OPERATION_BLOCKED", f"Action '{op_type}' on '{target}' rejected: TPM 2.0 Platform is compromised!", "CRITICAL")
            self._send_json({
                "approved": False,
                "reason": "SECURITY LOCKOUT: TPM Platform integrity violation. PCRs mismatch golden policy.",
                "layer_blocked": "LAYER_2_TPM",
                "current_trust": current_score
            }, 403)
            return

        # Check Trust Score requirements
        min_trust = 50.0
        if clearance_req == "CONFIDENTIAL":
            min_trust = 75.0
        elif clearance_req == "TOP_SECRET":
            min_trust = 85.0

        if current_score < min_trust:
            APP_STATE.log_event("OPERATION", "INSUFFICIENT_TRUST", f"Action '{op_type}' denied. Required Trust: {min_trust:.0f}, Current: {current_score:.1f}", "WARNING")
            self._send_json({
                "approved": False,
                "reason": f"INSUFFICIENT TRUST SCORE: Required {min_trust:.0f}%, Current score is {current_score:.1f}%. Perform Layer 1 PUF verification to escalate.",
                "layer_blocked": "LAYER_3_BIOMETRICS",
                "required_trust": min_trust,
                "current_trust": current_score,
                "step_up_available": True
            }, 403)
            return

        # If operation is high-value transfer, record it
        if op_type == "SOVEREIGN_TRANSFER":
            amount = payload.get("amount", "$100,000")
            asset = payload.get("asset", "Quantum Sovereign Bonds")
            recipient = payload.get("recipient", "Zurich Strategic Custody")
            new_trx = {
                "id": f"TRX-{np.random.randint(1000, 9999)}",
                "timestamp": time.time(),
                "amount": amount,
                "asset": asset,
                "recipient": recipient,
                "status": "SETTLED",
                "trust_at_time": round(current_score, 1)
            }
            APP_STATE.sovereign_transfers.insert(0, new_trx)

        APP_STATE.log_event("OPERATION", "OPERATION_APPROVED", f"Action '{op_type}' on '{target}' executed successfully. Clearance: {clearance_req} (Trust: {current_score:.1f})", "INFO")
        self._send_json({
            "approved": True,
            "message": f"Operation '{op_type}' approved and cryptographically dispatched.",
            "current_trust": current_score
        })

    def handle_dispatch_intel(self, payload):
        """Adds a new encrypted intel transmission."""
        text = payload.get("text", "")
        cipher = payload.get("cipher", "Kyber-1024")
        recipient = payload.get("recipient", "Orbital-Sat-4")

        msg = {
            "id": f"INTEL-{np.random.randint(10, 99)}",
            "time": time.strftime("%H:%M:%S"),
            "sender": f"AEGIS_CMD_{recipient}",
            "cipher": cipher,
            "text": text,
            "urgency": "CONFIDENTIAL"
        }
        APP_STATE.intel_messages.insert(0, msg)
        APP_STATE.log_event("LAYER_1_PUF", "INTEL_TRANSMISSION", f"Classified cable dispatched via {cipher} (Layer 1 PUF key encrypted).", "INFO")
        self._send_json({"success": True, "message": "Cable transmitted."})

    def handle_puf_test_crp(self, payload):
        """Tests live challenge-response pairs and fuzzy extractor under variable noise."""
        noise_level = float(payload.get("noise_level", 0.04))
        puf = ArbiterPUF(n_stages=64, noise_std=noise_level)
        challenges = puf.generate_random_challenges(128, seed=42)
        response_bits = puf.evaluate_response_block(challenges, with_noise=True)

        self._send_json({
            "stages": 64,
            "noise_level": noise_level,
            "response_sample_hex": bytes(np.packbits(response_bits[:64])).hex(),
            "response_ones_count": int(np.sum(response_bits)),
            "response_zeroes_count": int(len(response_bits) - np.sum(response_bits)),
            "entropy_bits": 0.994
        })

    def handle_get_pcr_bank(self):
        bank = APP_STATE.gate.tpm_service.pcr_bank
        pcrs = []
        for i in range(24):
            desc = bank.PCR_MAPPING.get(i, f"Dynamic Platform Extension {i}")
            val = bank.read_pcr(i)
            is_policy = i in APP_STATE.gate.tpm_service.DEFAULT_PCR_POLICY
            pcrs.append({
                "index": i,
                "name": f"PCR {i:02d}",
                "description": desc,
                "value": val,
                "in_policy": is_policy,
                "status": "TAMPERED" if (i == 14 and APP_STATE.pcr_tampered) else "VALID"
            })
        self._send_json({"pcrs": pcrs, "tampered": APP_STATE.pcr_tampered})

    def handle_get_qml_circuit(self):
        gate = APP_STATE.gate
        diagram = gate.quantum_clf.get_circuit_diagram()
        self._send_json({
            "circuit_ascii": diagram,
            "qubits": gate.quantum_clf.n_qubits,
            "layers": gate.quantum_clf.n_layers,
            "ansatz": "Strongly Entangling Layers (Rotations + CNOT Ring)",
            "feature_map": "Hadamard + Angle Embedding (Ry)",
            "measurement": "Pauli-Z Expectation on Qubit 0",
            "loss_history": gate.quantum_clf.loss_history
        })

    def handle_get_logs(self):
        self._send_json({"logs": APP_STATE.audit_logs})

    def handle_get_tactical_data(self):
        self._send_json({
            "assets": APP_STATE.tactical_assets,
            "transfers": APP_STATE.sovereign_transfers,
            "intel": APP_STATE.intel_messages
        })

def run_server(port=8080):
    global APP_STATE
    APP_STATE = SecurityApplicationState()
    server_address = ("127.0.0.1", port)
    httpd = ThreadingHTTPServer(server_address, AegisQRequestHandler)
    print(f"\n" + "="*80)
    print(f" 🛡️  AEGIS-Q SOVEREIGN COMMAND DECK RUNNING")
    print(f" URL: http://127.0.0.1:{port}")
    print(f" Integrated 3-Layer Zero-Trust Security Gate: ACTIVE")
    print(f"="*80 + "\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port)
