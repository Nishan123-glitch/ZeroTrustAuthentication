"""
Layer 3: Continuous Trust Score Engine
Maintains a dynamic sliding-window Trust Score [0 to 100] based on continuous behavioral telemetry.
Transitions between TRUSTED, WARNING, and REVOKED states and triggers step-up authentication.
"""

import time
from typing import Dict, Any, List, Optional
from enum import Enum

class SecurityState(str, Enum):
    TRUSTED = "TRUSTED"                    # Trust Score >= 75: Normal Valid User
    ELEVATED_RISK = "ELEVATED_RISK"        # 50 <= Trust Score < 75: Anomaly warning, re-challenge
    IMPOSTOR_LOCKED = "IMPOSTOR_LOCKED"    # Trust Score < 50: Session quarantined / locked

class ContinuousTrustEngine:
    """
    Sliding-window trust score accumulator with temporal decay,
    exponential moving average smoothing, and automated security escalation.
    """
    def __init__(
        self,
        initial_score: float = 90.0,
        momentum: float = 0.85,
        trusted_threshold: float = 75.0,
        quarantine_threshold: float = 50.0,
        idle_decay_rate: float = 1.5
    ):
        self.trust_score = initial_score
        self.momentum = momentum
        self.trusted_threshold = trusted_threshold
        self.quarantine_threshold = quarantine_threshold
        self.idle_decay_rate = idle_decay_rate
        self.last_update_time = time.time()
        self.history: List[Dict[str, Any]] = []
        self._record_history(event="INITIAL_SEEDED", model_prob=initial_score / 100.0)

    @property
    def current_state(self) -> SecurityState:
        if self.trust_score >= self.trusted_threshold:
            return SecurityState.TRUSTED
        elif self.trust_score >= self.quarantine_threshold:
            return SecurityState.ELEVATED_RISK
        else:
            return SecurityState.IMPOSTOR_LOCKED

    def update(self, validity_probability: float, event_source: str = "ML_INFERENCE") -> Dict[str, Any]:
        """
        Updates the Trust Score using the ML / QML validity probability [0.0, 1.0].
        Computes dynamic score:
        S_new = lambda * S_old + (1 - lambda) * (validity_probability * 100) - decay
        """
        now = time.time()
        elapsed_sec = max(0.0, now - self.last_update_time)
        self.last_update_time = now

        # Compute instant sample score [0, 100]
        sample_score = validity_probability * 100.0

        # Apply idle decay if gap between user activities is unusually long
        decay = min(15.0, (elapsed_sec / 30.0) * self.idle_decay_rate) if elapsed_sec > 10.0 else 0.0

        # Exponential moving average update
        updated_score = (self.momentum * self.trust_score) + ((1.0 - self.momentum) * sample_score) - decay
        self.trust_score = float(max(0.0, min(100.0, updated_score)))

        record = self._record_history(event=event_source, model_prob=validity_probability)
        return record

    def boost_trust(self, boost_amount: float = 20.0, reason: str = "PUF_STEP_UP_VERIFIED"):
        """Boosts score after successful out-of-band PUF/TPM step-up challenge."""
        self.trust_score = float(min(100.0, self.trust_score + boost_amount))
        return self._record_history(event=reason, model_prob=1.0)

    def _record_history(self, event: str, model_prob: float) -> Dict[str, Any]:
        state = self.current_state
        entry = {
            "timestamp": time.time(),
            "trust_score": round(self.trust_score, 2),
            "validity_prob": round(model_prob, 4),
            "state": state.value,
            "event": event,
            "action_required": self._determine_action(state)
        }
        self.history.append(entry)
        return entry

    @staticmethod
    def _determine_action(state: SecurityState) -> str:
        if state == SecurityState.TRUSTED:
            return "ALLOW_ACCESS"
        elif state == SecurityState.ELEVATED_RISK:
            return "TRIGGER_LAYER1_PUF_REAUTHENTICATION"
        else:
            return "LOCK_SESSION_QUARANTINE_DEVICE"

if __name__ == "__main__":
    engine = ContinuousTrustEngine(initial_score=90.0)
    print("Initial:", engine.trust_score, engine.current_state)

    # Valid user bursts
    for _ in range(5):
        engine.update(0.92, "Legitimate_Typing")
    print("After valid typing:", engine.trust_score, engine.current_state)

    # Impostor bursts
    for _ in range(8):
        rec = engine.update(0.15, "Impostor_Detected")
        print(f"Trust: {rec['trust_score']:.1f} | State: {rec['state']} | Action: {rec['action_required']}")
