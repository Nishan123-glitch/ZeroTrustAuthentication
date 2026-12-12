"""
Integration test for Aegis-Q Web Server & REST Endpoints.
Starts the server in a background thread and validates all API responses.
"""

import os
import sys
import time
import json
import threading
import urllib.request
import urllib.error

# Ensure project root is in path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from web.server import run_server

def test_web_stack():
    port = 8199
    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()

    # Wait for server and QML initialization
    base_url = f"http://127.0.0.1:{port}"
    server_ready = False
    for attempt in range(25):
        try:
            with urllib.request.urlopen(f"{base_url}/api/status", timeout=1) as r:
                if r.status == 200:
                    server_ready = True
                    break
        except Exception:
            time.sleep(1)

    assert server_ready, "Server failed to start in time!"

    # 1. Test GET / (HTML index)
    with urllib.request.urlopen(f"{base_url}/") as response:
        html = response.read().decode("utf-8")
        assert "Aegis-Q Sovereign Command" in html
        print("✅ Static Index HTML served successfully!")

    # 2. Test GET /css/style.css
    with urllib.request.urlopen(f"{base_url}/css/style.css") as response:
        css = response.read().decode("utf-8")
        assert ".security-hud" in css
        print("✅ Static CSS served successfully!")

    # 3. Test GET /api/status
    with urllib.request.urlopen(f"{base_url}/api/status") as response:
        status = json.loads(response.read().decode("utf-8"))
        assert "trust_score" in status
        assert status["security_state"] == "TRUSTED"
        assert status["layer1_puf"]["status"] == "BOUND_AND_ACTIVE"
        print(f"✅ GET /api/status OK: Trust = {status['trust_score']}, State = {status['security_state']}")

    # 4. Test POST /api/telemetry (Legitimate user interaction)
    telemetry_data = {
        "mean_hold_time_ms": 82.0,
        "mean_flight_time_ms": 128.0,
        "typing_speed_wpm": 68.0,
        "mouse_speed_mean": 420.0,
        "mouse_curvature_ratio": 1.22
    }
    req = urllib.request.Request(
        f"{base_url}/api/telemetry",
        data=json.dumps(telemetry_data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as response:
        res = json.loads(response.read().decode("utf-8"))
        assert "validity_probability" in res
        assert "trust_score" in res
        print(f"✅ POST /api/telemetry OK: QML Valid Prob = {res['validity_probability']}, Trust = {res['trust_score']}")

    # 5. Test POST /api/action/puf-verify (Step-Up PUF challenge)
    req_puf = urllib.request.Request(
        f"{base_url}/api/action/puf-verify",
        data=b"{}",
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req_puf) as response:
        puf_res = json.loads(response.read().decode("utf-8"))
        assert puf_res["success"] is True
        print(f"✅ POST /api/action/puf-verify OK: Latency = {puf_res['latency_ms']:.2f}ms")

    # 6. Test Domain Operation Execution (Tactical Dispatch)
    op_data = {
        "operation_type": "LAUNCH_RECON_DRONE",
        "target": "Sector-7 Grid",
        "required_clearance": "CONFIDENTIAL"
    }
    req_op = urllib.request.Request(
        f"{base_url}/api/action/execute-operation",
        data=json.dumps(op_data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req_op) as response:
        op_res = json.loads(response.read().decode("utf-8"))
        assert op_res["approved"] is True
        print(f"✅ POST /api/action/execute-operation OK: Approved = {op_res['approved']}")

    # 7. Test TPM Tampering simulation
    req_tpm = urllib.request.Request(
        f"{base_url}/api/action/tpm-tamper",
        data=json.dumps({"event": "ROOTKIT_TEST_INJECTION"}).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req_tpm) as response:
        tpm_res = json.loads(response.read().decode("utf-8"))
        assert tpm_res["tampered"] is True
        assert tpm_res["unseal_status"] == "FAILED"
        print(f"✅ POST /api/action/tpm-tamper OK: Tampered = {tpm_res['tampered']}, PCR 14 changed, unseal failed!")

    # 8. Test Operation Blocked after Tampering
    try:
        urllib.request.urlopen(req_op)
        assert False, "Should have been blocked!"
    except urllib.error.HTTPError as e:
        assert e.code == 403
        print("✅ Operation blocked after tampering with HTTP 403 as expected!")

    # 9. Test TPM Golden State Restoration
    req_restore = urllib.request.Request(
        f"{base_url}/api/action/tpm-restore",
        data=b"{}",
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req_restore) as response:
        restore_res = json.loads(response.read().decode("utf-8"))
        assert restore_res["restored"] is True
        print("✅ POST /api/action/tpm-restore OK: Golden state restored!")

    print("\n" + "="*80)
    print(" 🌟 ALL WEB & SECURITY INTEGRATION TESTS PASSED 100%!")
    print("="*80)

if __name__ == "__main__":
    test_web_stack()
