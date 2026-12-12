"""
One-Click Launcher for Aegis-Q Sovereign Command Platform
Initializes the 3-Layer Quantum Security Gate and starts the interactive web server.
"""

import os
import sys
import webbrowser
import threading
import time

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from web.server import run_server

def open_browser(url: str, delay_sec: float = 1.5):
    time.sleep(delay_sec)
    print(f"[+] Opening Aegis-Q Console in browser: {url}")
    webbrowser.open(url)

def main():
    port = 8080
    url = f"http://127.0.0.1:{port}"

    print("=" * 80)
    print("   AEGIS-Q: SOVEREIGN COMMAND CONSOLE & 3-LAYER QUANTUM ZERO-TRUST")
    print("=" * 80)
    print(f"[*] Starting local server at {url}...")
    print(f"[*] Layer 1: Hardware-Intrinsic Software PUF (Arbiter Delay + Fuzzy Extractor)")
    print(f"[*] Layer 2: TPM 2.0 PCR Sealing & Cryptographic Platform Binding")
    print(f"[*] Layer 3: Continuous Behavioral Biometrics & Dynamic Trust Scoring")
    print(f"[*] Step 7:  PennyLane Variational Quantum Classifier (4-Qubit VQC)")
    print("=" * 80)

    # Launch browser in a background thread
    threading.Thread(target=open_browser, args=(url, 1.2), daemon=True).start()

    # Run the server (blocking)
    run_server(port)

if __name__ == "__main__":
    main()
