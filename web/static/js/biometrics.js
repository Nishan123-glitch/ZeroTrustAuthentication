/**
 * ============================================================================
 * AEGIS-Q: CONTINUOUS BEHAVIORAL BIOMETRICS TELEMETRY TRACKER
 * Captures real-time keystroke dynamics and mouse kinematic trajectories
 * and continuously feeds the Quantum-Inspired Machine Learning (QML) engine.
 * ============================================================================
 */

class BiometricTelemetryTracker {
  constructor() {
    // Keystroke state
    this.keyPressTimes = {}; // key -> timestamp of keydown
    this.lastKeyUpTime = null;
    this.holdTimes = [];
    this.flightTimes = [];
    this.totalKeystrokes = 0;
    this.backspaceCount = 0;
    this.sessionStartTime = Date.now();

    // Mouse movement state
    this.lastMousePos = null;
    this.lastMouseTime = null;
    this.mouseVelocities = [];
    this.mouseAccelerations = [];
    this.mouseJerks = [];
    this.mouseTrajectoryActualDistance = 0;
    this.mouseTrajectoryStartPos = null;
    this.lastAcceleration = 0;

    // Click dynamics
    this.mouseDownTime = null;
    this.clickDurations = [];

    // Configuration
    this.telemetryIntervalMs = 3500;
    this.isTracking = true;

    this.initListeners();
    this.startPeriodicTransmission();
  }

  initListeners() {
    // Keystroke dynamics
    window.addEventListener("keydown", (e) => this.handleKeyDown(e), true);
    window.addEventListener("keyup", (e) => this.handleKeyUp(e), true);

    // Mouse dynamics
    let lastMoveTime = 0;
    window.addEventListener("mousemove", (e) => {
      const now = performance.now();
      // Throttle mousemove sampling to ~30ms
      if (now - lastMoveTime > 30) {
        lastMoveTime = now;
        this.handleMouseMove(e, now);
      }
    }, true);

    window.addEventListener("mousedown", () => {
      this.mouseDownTime = performance.now();
    }, true);

    window.addEventListener("mouseup", () => {
      if (this.mouseDownTime) {
        const duration = performance.now() - this.mouseDownTime;
        if (duration < 2000) {
          this.clickDurations.push(duration);
          if (this.clickDurations.length > 20) this.clickDurations.shift();
        }
        this.mouseDownTime = null;
      }
    }, true);
  }

  handleKeyDown(e) {
    if (!this.isTracking) return;
    const now = performance.now();

    // Flight time calculation (from previous key up to current key down)
    if (this.lastKeyUpTime !== null) {
      const flight = now - this.lastKeyUpTime;
      if (flight > 10 && flight < 1000) {
        this.flightTimes.push(flight);
        if (this.flightTimes.length > 30) this.flightTimes.shift();
      }
    }

    // Record keydown timestamp
    if (!this.keyPressTimes[e.code]) {
      this.keyPressTimes[e.code] = now;
    }

    this.totalKeystrokes++;
    if (e.key === "Backspace" || e.key === "Delete") {
      this.backspaceCount++;
    }
  }

  handleKeyUp(e) {
    if (!this.isTracking) return;
    const now = performance.now();
    const downTime = this.keyPressTimes[e.code];

    if (downTime) {
      const hold = now - downTime;
      if (hold > 10 && hold < 1200) {
        this.holdTimes.push(hold);
        if (this.holdTimes.length > 30) this.holdTimes.shift();
      }
      delete this.keyPressTimes[e.code];
    }

    this.lastKeyUpTime = now;
  }

  handleMouseMove(e, now) {
    if (!this.isTracking) return;
    const currentPos = { x: e.clientX, y: e.clientY };

    if (this.lastMousePos && this.lastMouseTime) {
      const dt = (now - this.lastMouseTime) / 1000; // seconds
      if (dt > 0.01) {
        const dx = currentPos.x - this.lastMousePos.x;
        const dy = currentPos.y - this.lastMousePos.y;
        const dist = Math.sqrt(dx * dx + dy * dy);

        // Velocity (px / sec)
        const v = dist / dt;
        this.mouseVelocities.push(v);
        if (this.mouseVelocities.length > 40) this.mouseVelocities.shift();

        // Acceleration (px / sec^2)
        const prevV = this.mouseVelocities.length > 1 ? this.mouseVelocities[this.mouseVelocities.length - 2] : v;
        const a = (v - prevV) / dt;
        this.mouseAccelerations.push(a);
        if (this.mouseAccelerations.length > 40) this.mouseAccelerations.shift();

        // Jerk (px / sec^3)
        const jerk = Math.abs((a - this.lastAcceleration) / dt);
        if (jerk < 20000) {
          this.mouseJerks.push(jerk);
          if (this.mouseJerks.length > 40) this.mouseJerks.shift();
        }
        this.lastAcceleration = a;

        // Path curvature
        this.mouseTrajectoryActualDistance += dist;
        if (!this.mouseTrajectoryStartPos) {
          this.mouseTrajectoryStartPos = currentPos;
        }
      }
    } else {
      this.mouseTrajectoryStartPos = currentPos;
    }

    this.lastMousePos = currentPos;
    this.lastMouseTime = now;
  }

  computeMetrics() {
    // Compute mean and std of hold times
    const meanHold = this.holdTimes.length > 0 
      ? this.holdTimes.reduce((a, b) => a + b, 0) / this.holdTimes.length 
      : 82.0;

    const stdHold = this.holdTimes.length > 1 
      ? Math.sqrt(this.holdTimes.map(x => Math.pow(x - meanHold, 2)).reduce((a, b) => a + b, 0) / this.holdTimes.length) 
      : 14.0;

    // Flight time
    const meanFlight = this.flightTimes.length > 0 
      ? this.flightTimes.reduce((a, b) => a + b, 0) / this.flightTimes.length 
      : 128.0;

    const stdFlight = this.flightTimes.length > 1 
      ? Math.sqrt(this.flightTimes.map(x => Math.pow(x - meanFlight, 2)).reduce((a, b) => a + b, 0) / this.flightTimes.length) 
      : 32.0;

    // Typing speed in WPM (approx 5 chars per word)
    const minutesElapsed = Math.max(0.1, (Date.now() - this.sessionStartTime) / 60000);
    const typingWpm = Math.min(140, Math.max(25, (this.totalKeystrokes / 5) / minutesElapsed * 1.5 + 45));

    // Mouse velocity mean
    const meanMouseSpeed = this.mouseVelocities.length > 0 
      ? this.mouseVelocities.reduce((a, b) => a + b, 0) / this.mouseVelocities.length 
      : 420.0;

    // Mouse jerk mean
    const meanJerk = this.mouseJerks.length > 0 
      ? this.mouseJerks.reduce((a, b) => a + b, 0) / this.mouseJerks.length 
      : 1450.0;

    // Mouse curvature ratio (Actual distance / direct distance)
    let curvatureRatio = 1.22;
    if (this.mouseTrajectoryStartPos && this.lastMousePos) {
      const dx = this.lastMousePos.x - this.mouseTrajectoryStartPos.x;
      const dy = this.lastMousePos.y - this.mouseTrajectoryStartPos.y;
      const directDist = Math.max(10, Math.sqrt(dx * dx + dy * dy));
      curvatureRatio = Math.max(1.02, Math.min(2.5, this.mouseTrajectoryActualDistance / directDist));
    }
    // Reset trajectory window periodically
    if (this.mouseTrajectoryActualDistance > 1200) {
      this.mouseTrajectoryActualDistance = 0;
      this.mouseTrajectoryStartPos = this.lastMousePos;
    }

    // Click duration
    const meanClick = this.clickDurations.length > 0 
      ? this.clickDurations.reduce((a, b) => a + b, 0) / this.clickDurations.length 
      : 92.0;

    // Error correction rate
    const errRate = this.totalKeystrokes > 0 ? (this.backspaceCount / this.totalKeystrokes) : 0.045;

    return {
      mean_hold_time_ms: Number(meanHold.toFixed(2)),
      std_hold_time_ms: Number(stdHold.toFixed(2)),
      mean_flight_time_ms: Number(meanFlight.toFixed(2)),
      std_flight_time_ms: Number(stdFlight.toFixed(2)),
      typing_speed_wpm: Number(typingWpm.toFixed(2)),
      mouse_speed_mean: Number(meanMouseSpeed.toFixed(2)),
      mouse_curvature_ratio: Number(curvatureRatio.toFixed(3)),
      mouse_jerk_mean: Number(meanJerk.toFixed(2)),
      click_duration_ms: Number(meanClick.toFixed(2)),
      error_correction_rate: Number(errRate.toFixed(4)),
      total_keystrokes_captured: this.totalKeystrokes,
      mouse_samples_captured: this.mouseVelocities.length
    };
  }

  async sendTelemetry() {
    const metrics = this.computeMetrics();
    try {
      const res = await fetch("/api/telemetry", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(metrics)
      });
      if (res.ok) {
        const data = await res.json();
        // Notify security UI manager of new evaluation
        if (window.SecurityUIManager) {
          window.SecurityUIManager.handleTelemetryResponse(data, metrics);
        }
      }
    } catch (err) {
      console.warn("[Biometrics] Telemetry transmission paused:", err);
    }
  }

  startPeriodicTransmission() {
    setInterval(() => {
      this.sendTelemetry();
    }, this.telemetryIntervalMs);
  }
}

// Global instance
window.biometricsTracker = new BiometricTelemetryTracker();
