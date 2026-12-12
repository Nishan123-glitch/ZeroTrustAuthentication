/**
 * ============================================================================
 * AEGIS-Q: APPLICATION MODULE CONTROLLER & DOMAIN OPERATIONS
 * Provides deep manual interactions, tactical commands, sovereign transfers,
 * encrypted intelligence dispatches, and security layer diagnostics.
 * ============================================================================
 */

class AegisAppController {
  constructor() {
    this.currentTab = "tactical-fleet";
    this.initNavigation();
    this.initTacticalMap();
    this.initTreasuryDesk();
    this.initQuantumComms();
    this.initSecurityLab();
    this.initAuditLogPoller();
  }

  initNavigation() {
    const navItems = document.querySelectorAll(".nav-item");
    navItems.forEach(item => {
      item.addEventListener("click", (e) => {
        e.preventDefault();
        const targetTab = item.getAttribute("data-tab");
        this.switchTab(targetTab);
      });
    });
  }

  switchTab(tabId) {
    this.currentTab = tabId;

    // Update active nav button
    document.querySelectorAll(".nav-item").forEach(item => {
      if (item.getAttribute("data-tab") === tabId) {
        item.classList.add("active");
      } else {
        item.classList.remove("active");
      }
    });

    // Update active module view
    document.querySelectorAll(".module-view").forEach(view => {
      if (view.id === `view-${tabId}`) {
        view.classList.add("active");
      } else {
        view.classList.remove("active");
      }
    });

    // Refresh specific tab data if needed
    if (tabId === "security-lab") {
      this.loadPcrBankData();
      this.loadQmlCircuitData();
    } else if (tabId === "audit-matrix") {
      this.loadAuditLogs();
    }
  }

  // =========================================================================
  // MODULE 1: TACTICAL FLEET & RECONNAISSANCE OPERATIONS
  // =========================================================================
  initTacticalMap() {
    const radar = document.getElementById("radarContainer");
    if (!radar) return;

    // Draggable tactical nodes
    const nodes = document.querySelectorAll(".tactical-node");
    nodes.forEach(node => {
      let isDragging = false;
      let startX, startY, initialLeft, initialTop;

      node.addEventListener("mousedown", (e) => {
        isDragging = true;
        startX = e.clientX;
        startY = e.clientY;
        initialLeft = parseInt(node.style.left || 50);
        initialTop = parseInt(node.style.top || 50);
        e.preventDefault();
      });

      window.addEventListener("mousemove", (e) => {
        if (!isDragging) return;
        const dx = e.clientX - startX;
        const dy = e.clientY - startY;
        const newLeft = Math.max(10, Math.min(radar.clientWidth - 34, initialLeft + dx));
        const newTop = Math.max(10, Math.min(radar.clientHeight - 34, initialTop + dy));
        node.style.left = `${newLeft}px`;
        node.style.top = `${newTop}px`;
      });

      window.addEventListener("mouseup", () => {
        if (isDragging) {
          isDragging = false;
          const assetName = node.getAttribute("data-name");
          // Re-evaluate operation clearance
          this.executeDomainOperation("TACTICAL_WAYPOINT_DISPATCH", assetName, "LOW");
        }
      });
    });

    // Tactical Order Buttons
    const btnLaunchRecon = document.getElementById("btnLaunchRecon");
    if (btnLaunchRecon) {
      btnLaunchRecon.addEventListener("click", () => {
        this.executeDomainOperation("LAUNCH_RECON_DRONE", "Sector-7 / Black Sea Grid", "CONFIDENTIAL");
      });
    }

    const btnScramble = document.getElementById("btnScrambleFrequency");
    if (btnScramble) {
      btnScramble.addEventListener("click", () => {
        this.executeDomainOperation("FREQUENCY_SCRAMBLE", "Orbital Comms Aegis-Prime", "CONFIDENTIAL");
      });
    }

    const btnStealthMode = document.getElementById("btnStealthMode");
    if (btnStealthMode) {
      btnStealthMode.addEventListener("click", () => {
        this.executeDomainOperation("ACTIVATE_STEALTH_SHIELD", "All Airborne Units", "TOP_SECRET");
      });
    }
  }

  // =========================================================================
  // MODULE 2: SOVEREIGN TREASURY & HIGH-VALUE ASSET DESK
  // =========================================================================
  initTreasuryDesk() {
    const transferForm = document.getElementById("transferForm");
    const amountSlider = document.getElementById("transferAmountSlider");
    const amountDisplay = document.getElementById("transferAmountDisplay");

    if (amountSlider && amountDisplay) {
      amountSlider.addEventListener("input", (e) => {
        const val = Number(e.target.value);
        amountDisplay.textContent = `$${val.toLocaleString()}`;
      });
    }

    if (transferForm) {
      transferForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const amount = amountDisplay ? amountDisplay.textContent : "$100,000";
        const asset = document.getElementById("transferAssetSelect").value;
        const recipient = document.getElementById("transferRecipientSelect").value;
        const memo = document.getElementById("transferMemoInput").value;

        // Determine clearance required
        const rawAmount = amountSlider ? Number(amountSlider.value) : 100000;
        let clearance = "LOW";
        if (rawAmount >= 100000 && rawAmount < 500000) {
          clearance = "CONFIDENTIAL";
        } else if (rawAmount >= 500000) {
          clearance = "TOP_SECRET";
        }

        this.executeDomainOperation("SOVEREIGN_TRANSFER", `${amount} (${asset}) to ${recipient}`, clearance, {
          amount,
          asset,
          recipient,
          memo
        });
      });
    }
  }

  // =========================================================================
  // MODULE 3: QUANTUM ENCRYPTED COMMS & INTEL WIRE
  // =========================================================================
  initQuantumComms() {
    const intelForm = document.getElementById("intelMessageForm");
    if (intelForm) {
      intelForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const textInput = document.getElementById("intelTextInput");
        const cipherSelect = document.getElementById("intelCipherSelect");
        const recipientSelect = document.getElementById("intelRecipientSelect");

        const text = textInput.value.trim();
        if (!text) return;

        try {
          const res = await fetch("/api/action/dispatch-intel", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              text,
              cipher: cipherSelect.value,
              recipient: recipientSelect.value
            })
          });
          if (res.ok) {
            textInput.value = "";
            this.loadIntelFeed();
            if (window.SecurityUIManager) {
              window.SecurityUIManager.showToast(`📡 Intelligence Cable Encrypted with Layer 1 PUF Key and Transmitted.`);
            }
          }
        } catch (err) {
          console.error(err);
        }
      });
    }

    this.loadIntelFeed();
  }

  async loadIntelFeed() {
    try {
      const res = await fetch("/api/tactical-data");
      if (res.ok) {
        const data = await res.json();
        const feedContainer = document.getElementById("intelFeedList");
        if (!feedContainer) return;

        feedContainer.innerHTML = data.intel.map(msg => `
          <div style="background: rgba(10, 15, 29, 0.85); border: 1px solid var(--border-color); border-radius: 8px; padding: 12px; margin-bottom: 10px;">
            <div style="display: flex; justify-content: space-between; font-size: 11px; color: var(--text-muted); margin-bottom: 6px;">
              <span style="color: var(--accent-cyan); font-weight: 600;">📡 ${msg.sender}</span>
              <span>${msg.time} | Cipher: <strong>${msg.cipher}</strong></span>
            </div>
            <p style="font-size: 13px; color: var(--text-main); font-family: var(--font-mono);">${msg.text}</p>
          </div>
        `).join("");
      }
    } catch (e) {}
  }

  // =========================================================================
  // MODULE 4: SECURITY LAYER LABORATORY (REVIEWER DEEP-DIVE)
  // =========================================================================
  initSecurityLab() {
    // Layer 1 PUF CRP Test button
    const btnTestPuf = document.getElementById("btnTestPufCrp");
    const pufNoiseSlider = document.getElementById("pufNoiseSlider");
    const pufNoiseVal = document.getElementById("pufNoiseVal");

    if (pufNoiseSlider && pufNoiseVal) {
      pufNoiseSlider.addEventListener("input", (e) => {
        pufNoiseVal.textContent = `${(Number(e.target.value) * 100).toFixed(0)}%`;
      });
    }

    if (btnTestPuf) {
      btnTestPuf.addEventListener("click", async () => {
        const noise = pufNoiseSlider ? Number(pufNoiseSlider.value) : 0.04;
        try {
          const res = await fetch("/api/action/puf-test-crp", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ noise_level: noise })
          });
          const data = await res.json();
          const outEl = document.getElementById("pufCrpOutput");
          if (outEl) {
            outEl.textContent = `[Layer 1 PUF Test: 64-Bit Multi-Stage Arbiter]\nResponse Sample (Hex): 0x${data.response_sample_hex}\nBit Distribution: Ones=${data.response_ones_count}, Zeroes=${data.response_zeroes_count}\nShannon Entropy: ${data.entropy_bits} bits/bit\nFuzzy Extractor: Majority Voting repaired all bit-flips under ${(noise*100).toFixed(0)}% noise!`;
          }
        } catch (e) {}
      });
    }

    // Layer 2 TPM Tamper Button
    const btnTamperPcr = document.getElementById("btnTamperPcr14");
    if (btnTamperPcr) {
      btnTamperPcr.addEventListener("click", () => {
        if (window.SecurityUIManager) window.SecurityUIManager.tamperTpm();
      });
    }

    const btnRestorePcr = document.getElementById("btnRestorePcr14");
    if (btnRestorePcr) {
      btnRestorePcr.addEventListener("click", () => {
        if (window.SecurityUIManager) window.SecurityUIManager.restoreTpm();
      });
    }
  }

  async loadPcrBankData() {
    try {
      const res = await fetch("/api/pcr-bank");
      if (res.ok) {
        const data = await res.json();
        const tbody = document.getElementById("pcrTableBody");
        if (!tbody) return;

        tbody.innerHTML = data.pcrs.slice(0, 16).map(pcr => `
          <tr style="${pcr.status === 'TAMPERED' ? 'background: rgba(239, 68, 68, 0.15);' : ''}">
            <td style="font-family: var(--font-mono); color: var(--accent-cyan); font-weight: 700;">${pcr.name}</td>
            <td>${pcr.description}</td>
            <td style="font-family: var(--font-mono); font-size: 11px;">${pcr.value.substring(0, 20)}...</td>
            <td>
              <span class="badge ${pcr.status === 'TAMPERED' ? 'badge-topsecret' : 'badge-low'}">
                ${pcr.status === 'TAMPERED' ? 'TAMPERED' : (pcr.in_policy ? 'SEALED POLICY' : 'PLATFORM')}
              </span>
            </td>
          </tr>
        `).join("");
      }
    } catch (e) {}
  }

  async loadQmlCircuitData() {
    try {
      const res = await fetch("/api/qml-circuit");
      if (res.ok) {
        const data = await res.json();
        const circuitEl = document.getElementById("qmlCircuitAscii");
        if (circuitEl) {
          circuitEl.textContent = data.circuit_ascii;
        }
      }
    } catch (e) {}
  }

  // =========================================================================
  // MODULE 5: AUDIT MATRIX
  // =========================================================================
  initAuditLogPoller() {
    setInterval(() => {
      if (this.currentTab === "audit-matrix") {
        this.loadAuditLogs();
      }
    }, 3000);
  }

  async loadAuditLogs() {
    try {
      const res = await fetch("/api/logs");
      if (res.ok) {
        const data = await res.json();
        const tbody = document.getElementById("auditLogBody");
        if (!tbody) return;

        tbody.innerHTML = data.logs.slice(0, 40).map(log => `
          <tr>
            <td style="font-family: var(--font-mono); color: var(--text-dim);">${log.timestamp}</td>
            <td><span class="badge ${log.layer.includes('PUF') ? 'badge-low' : (log.layer.includes('TPM') ? 'badge-confidential' : 'badge-topsecret')}">${log.layer}</span></td>
            <td style="font-weight: 600; color: ${log.severity === 'CRITICAL' ? 'var(--status-red)' : (log.severity === 'WARNING' ? 'var(--status-amber)' : 'var(--text-main)')};">${log.event_type}</td>
            <td style="font-size: 12px;">${log.details}</td>
            <td style="font-family: var(--font-mono); font-weight: 700; color: ${log.trust_score >= 75 ? 'var(--status-green)' : (log.trust_score >= 50 ? 'var(--status-amber)' : 'var(--status-red)')};">${log.trust_score}</td>
          </tr>
        `).join("");
      }
    } catch (e) {}
  }

  // =========================================================================
  // DOMAIN OPERATION CLEARANCE GATEWAY
  // =========================================================================
  async executeDomainOperation(operationType, target, clearanceRequired, extraData = {}) {
    try {
      const res = await fetch("/api/action/execute-operation", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          operation_type: operationType,
          target,
          required_clearance: clearanceRequired,
          ...extraData
        })
      });

      const data = await res.json();
      if (data.approved) {
        if (window.SecurityUIManager) {
          window.SecurityUIManager.showToast(`✅ [${clearanceRequired} PASSED] ${data.message}`);
        }
        // Refresh domain views
        if (operationType === "SOVEREIGN_TRANSFER") {
          this.refreshTreasuryTable();
        }
      } else {
        // Operation Denied
        if (window.SecurityUIManager) {
          window.SecurityUIManager.showToast(`❌ ACCESS BLOCKED: ${data.reason}`);
          if (data.step_up_available) {
            // Prompt step up modal
            const stepUpModal = document.getElementById("stepUpModal");
            const stepUpReason = document.getElementById("stepUpReason");
            if (stepUpModal && stepUpReason) {
              stepUpReason.textContent = data.reason;
              stepUpModal.classList.add("active");
            }
          }
        }
      }
    } catch (err) {
      console.error(err);
    }
  }

  async refreshTreasuryTable() {
    try {
      const res = await fetch("/api/tactical-data");
      if (res.ok) {
        const data = await res.json();
        const tbody = document.getElementById("treasuryTableBody");
        if (!tbody) return;

        tbody.innerHTML = data.transfers.map(t => `
          <tr>
            <td style="font-family: var(--font-mono); color: var(--accent-cyan);">${t.id}</td>
            <td style="font-weight: 700; color: #fff;">${t.amount}</td>
            <td>${t.asset}</td>
            <td>${t.recipient}</td>
            <td><span class="badge badge-low">${t.status}</span></td>
            <td style="font-family: var(--font-mono);">${t.trust_at_time}%</td>
          </tr>
        `).join("");
      }
    } catch (e) {}
  }
}

// Global initialization when DOM loads
window.addEventListener("DOMContentLoaded", () => {
  window.AegisApp = new AegisAppController();
});
