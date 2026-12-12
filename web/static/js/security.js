/**
 * ============================================================================
 * AEGIS-Q: SECURITY UI & ZERO-TRUST HUD CONTROLLER
 * Manages continuous trust score visualization, layer status pills,
 * threat alerts, and reviewer attack simulation controls.
 * ============================================================================
 */

class SecurityUIManager {
  constructor() {
    this.trustScore = 90.0;
    this.securityState = "TRUSTED";
    this.historyScores = [];
    this.pcrTampered = false;
    this.userMode = "owner";

    this.initDOM();
    this.bindEvents();
    this.fetchInitialStatus();
    this.startStatusPoller();
  }

  initDOM() {
    // Gauge elements
    this.gaugeProgress = document.getElementById("hudGaugeProgress");
    this.gaugeNumber = document.getElementById("hudGaugeNumber");
    this.stateBadge = document.getElementById("hudStateBadge");
    this.sparklinePath = document.getElementById("hudSparklinePath");

    // Layer status elements
    this.pufDot = document.getElementById("hudPufDot");
    this.pufStatusText = document.getElementById("hudPufStatusText");
    this.tpmDot = document.getElementById("hudTpmDot");
    this.tpmStatusText = document.getElementById("hudTpmStatusText");
    this.qmlDot = document.getElementById("hudQmlDot");
    this.qmlStatusText = document.getElementById("hudQmlStatusText");

    // Persona selector
    this.personaSelector = document.getElementById("hudPersonaSelector");

    // Modals
    this.lockdownModal = document.getElementById("lockdownModal");
    this.lockdownTitle = document.getElementById("lockdownTitle");
    this.lockdownReason = document.getElementById("lockdownReason");

    // Step-up Challenge Modal
    this.stepUpModal = document.getElementById("stepUpModal");
    this.stepUpReason = document.getElementById("stepUpReason");

    // Telemetry toast
    this.toastText = document.getElementById("telemetryToastText");
  }

  bindEvents() {
    // Persona change dropdown
    if (this.personaSelector) {
      this.personaSelector.addEventListener("change", (e) => {
        this.setUserMode(e.target.value);
      });
    }

    // Step-Up PUF challenge button in modal
    const btnModalPuf = document.getElementById("btnModalPufVerify");
    if (btnModalPuf) {
      btnModalPuf.addEventListener("click", () => this.verifyPuf());
    }

    // Admin reset in lockdown modal
    const btnModalReset = document.getElementById("btnModalReset");
    if (btnModalReset) {
      btnModalReset.addEventListener("click", () => this.resetSession());
    }
  }

  async fetchInitialStatus() {
    try {
      const res = await fetch("/api/status");
      if (res.ok) {
        const data = await res.json();
        this.updateFromStatusData(data);
      }
    } catch (err) {
      console.error("[SecurityUI] Status fetch failed:", err);
    }
  }

  startStatusPoller() {
    setInterval(async () => {
      try {
        const res = await fetch("/api/status");
        if (res.ok) {
          const data = await res.json();
          this.updateFromStatusData(data);
        }
      } catch (e) {}
    }, 2500);
  }

  updateFromStatusData(data) {
    this.trustScore = data.trust_score;
    this.securityState = data.security_state;
    this.pcrTampered = data.pcr_tampered;
    this.userMode = data.user_mode;

    if (this.personaSelector) {
      this.personaSelector.value = this.userMode;
    }

    if (data.sparkline_history) {
      this.historyScores = data.sparkline_history.map(h => h.score);
    }

    this.renderHUD();
  }

  handleTelemetryResponse(telemetryResult, clientMetrics) {
    this.trustScore = telemetryResult.trust_score;
    this.securityState = telemetryResult.security_state;

    this.historyScores.push(this.trustScore);
    if (this.historyScores.length > 25) this.historyScores.shift();

    this.renderHUD();

    // Update floating telemetry toast
    if (this.toastText) {
      const prob = (telemetryResult.validity_probability * 100).toFixed(1);
      this.toastText.textContent = `QML Valid Prob: ${prob}% | Model: ${telemetryResult.model_used} | Keystrokes: ${clientMetrics.total_keystrokes_captured}`;
    }
  }

  renderHUD() {
    // 1. Update Trust Score Number
    if (this.gaugeNumber) {
      this.gaugeNumber.textContent = Math.round(this.trustScore);
    }

    // 2. Radial Gauge SVG calculation (perimeter = 2 * PI * 25 = 157)
    if (this.gaugeProgress) {
      const maxOffset = 157;
      const progressOffset = maxOffset - (this.trustScore / 100) * maxOffset;
      this.gaugeProgress.style.strokeDashoffset = progressOffset;

      // Color transitions
      if (this.trustScore >= 75) {
        this.gaugeProgress.style.stroke = "var(--status-green)";
        if (this.stateBadge) {
          this.stateBadge.textContent = "TRUSTED";
          this.stateBadge.style.color = "var(--status-green)";
          this.stateBadge.style.borderColor = "var(--status-green)";
          this.stateBadge.style.background = "rgba(16, 185, 129, 0.2)";
        }
      } else if (this.trustScore >= 50) {
        this.gaugeProgress.style.stroke = "var(--status-amber)";
        if (this.stateBadge) {
          this.stateBadge.textContent = "ELEVATED RISK";
          this.stateBadge.style.color = "var(--status-amber)";
          this.stateBadge.style.borderColor = "var(--status-amber)";
          this.stateBadge.style.background = "rgba(245, 158, 11, 0.2)";
        }
      } else {
        this.gaugeProgress.style.stroke = "var(--status-red)";
        if (this.stateBadge) {
          this.stateBadge.textContent = "IMPOSTOR LOCKED";
          this.stateBadge.style.color = "var(--status-red)";
          this.stateBadge.style.borderColor = "var(--status-red)";
          this.stateBadge.style.background = "rgba(239, 68, 68, 0.2)";
        }
      }
    }

    // 3. Render Sparkline SVG Path
    this.renderSparkline();

    // 4. Update Layer Pills
    if (this.pufDot && this.pufStatusText) {
      this.pufDot.className = "indicator-dot";
      this.pufStatusText.textContent = "0x79A8... (Bound)";
    }

    if (this.tpmDot && this.tpmStatusText) {
      if (this.pcrTampered) {
        this.tpmDot.className = "indicator-dot red";
        this.tpmStatusText.textContent = "PCR 14 TAMPERED";
      } else {
        this.tpmDot.className = "indicator-dot";
        this.tpmStatusText.textContent = "PCRs Locked [0..15]";
      }
    }

    if (this.qmlDot && this.qmlStatusText) {
      if (this.trustScore < 50) {
        this.qmlDot.className = "indicator-dot red";
        this.qmlStatusText.textContent = "Anomalous Biometrics";
      } else if (this.trustScore < 75) {
        this.qmlDot.className = "indicator-dot amber";
        this.qmlStatusText.textContent = "Variance Detected";
      } else {
        this.qmlDot.className = "indicator-dot";
        this.qmlStatusText.textContent = "PennyLane 4-Qubit VQC";
      }
    }

    // 5. Evaluate Modal Alerts
    this.checkSecurityModals();
  }

  renderSparkline() {
    if (!this.sparklinePath || this.historyScores.length < 2) return;
    const width = 100;
    const height = 22;
    const minVal = 30;
    const maxVal = 100;

    const points = this.historyScores.map((val, idx) => {
      const x = (idx / (this.historyScores.length - 1)) * width;
      const normalized = Math.max(0, Math.min(1, (val - minVal) / (maxVal - minVal)));
      const y = height - normalized * height;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    });

    this.sparklinePath.setAttribute("d", "M" + points.join(" L"));

    // Color sparkline based on current score
    if (this.trustScore >= 75) {
      this.sparklinePath.style.stroke = "var(--status-green)";
    } else if (this.trustScore >= 50) {
      this.sparklinePath.style.stroke = "var(--status-amber)";
    } else {
      this.sparklinePath.style.stroke = "var(--status-red)";
    }
  }

  checkSecurityModals() {
    // If PCR is tampered or Trust Score < 50 -> LOCKDOWN
    if (this.pcrTampered || this.trustScore < 50) {
      if (this.lockdownModal && !this.lockdownModal.classList.contains("active")) {
        this.lockdownModal.classList.add("active");
        if (this.pcrTampered) {
          this.lockdownTitle.textContent = "TPM 2.0 PLATFORM INTEGRITY VIOLATION";
          this.lockdownReason.textContent = "Kernel PCR 14 hash mismatch detected. An unauthorized driver/rootkit has modified the execution space. Cryptographic session keys evicted from volatile memory.";
        } else {
          this.lockdownTitle.textContent = "ZERO-TRUST SESSION COMPROMISED";
          this.lockdownReason.textContent = "The Quantum Variational Biometrics Classifier detected anomalous keystroke cadence and erratic mouse trajectories. Trust score dropped below quarantine threshold (50%). Session frozen.";
        }
      }
    } else {
      if (this.lockdownModal) {
        this.lockdownModal.classList.remove("active");
      }
    }

    // If 50 <= Trust < 75 -> Step Up recommendation
    if (this.trustScore >= 50 && this.trustScore < 75 && !this.pcrTampered) {
      // High-risk state: warning indicator
      document.body.style.boxShadow = "inset 0 0 40px rgba(245, 158, 11, 0.15)";
    } else if (this.trustScore >= 75) {
      document.body.style.boxShadow = "none";
    }
  }

  // API Action triggers
  async verifyPuf() {
    try {
      const res = await fetch("/api/action/puf-verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" }
      });
      const data = await res.json();
      if (data.success) {
        this.trustScore = data.trust_score;
        this.securityState = data.state;
        this.renderHUD();
        this.showToast(`✅ Layer 1 PUF Verified: ${data.message} (Latency: ${data.latency_ms.toFixed(2)}ms)`);
        if (this.stepUpModal) this.stepUpModal.classList.remove("active");
      } else {
        alert("PUF Authentication Failed!");
      }
    } catch (err) {
      console.error(err);
    }
  }

  async tamperTpm() {
    try {
      const res = await fetch("/api/action/tpm-tamper", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ event: "KERNEL_INJECTION_ROOTKIT_DETECTED" })
      });
      const data = await res.json();
      this.pcrTampered = true;
      this.trustScore = data.trust_score;
      this.securityState = data.security_state;
      this.renderHUD();
      this.showToast(`🚨 TPM 2.0 PCR 14 Tampered: ${data.message}`);
    } catch (err) {
      console.error(err);
    }
  }

  async restoreTpm() {
    try {
      const res = await fetch("/api/action/tpm-restore", {
        method: "POST",
        headers: { "Content-Type": "application/json" }
      });
      const data = await res.json();
      this.pcrTampered = false;
      this.trustScore = data.trust_score;
      this.securityState = data.security_state;
      this.renderHUD();
      this.showToast(`✅ TPM Restored: ${data.message}`);
      if (this.lockdownModal) this.lockdownModal.classList.remove("active");
    } catch (err) {
      console.error(err);
    }
  }

  async setUserMode(mode) {
    this.userMode = mode;
    try {
      await fetch("/api/action/set-mode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode })
      });
      this.showToast(`👤 Operator Persona Switched to: ${mode.toUpperCase()}`);
    } catch (err) {
      console.error(err);
    }
  }

  async resetSession() {
    try {
      const res = await fetch("/api/action/reset-session", {
        method: "POST",
        headers: { "Content-Type": "application/json" }
      });
      const data = await res.json();
      this.trustScore = data.trust_score;
      this.securityState = data.security_state;
      this.userMode = data.user_mode;
      this.pcrTampered = false;
      this.renderHUD();
      if (this.lockdownModal) this.lockdownModal.classList.remove("active");
      this.showToast("🔄 Workstation Session Reset to Legitimate Owner Baseline.");
    } catch (err) {
      console.error(err);
    }
  }

  showToast(msg) {
    if (this.toastText) {
      this.toastText.textContent = msg;
    }
  }
}

// Global instance
window.SecurityUIManager = new SecurityUIManager();
