"""
Layer 1: PUF Authentication Service
Manages enrollment, challenge-response generation, noisy response evaluation,
fuzzy key extraction, and generation of Layer 1 Authentication Tokens.
"""

import hashlib
import hmac
import time
import numpy as np
from typing import Dict, Any, Tuple, Optional
from .arbiter_puf import ArbiterPUF
from .fuzzy_extractor import FuzzyExtractor

class PUFAuthenticationService:
    """
    End-to-end Layer 1 Authentication Service.
    Enrolls the physical software PUF, securely extracts a 256-bit cryptographic root key,
    and performs challenge-response mutual authentication.
    """
    def __init__(self, n_stages: int = 64, repetition_factor: int = 5, noise_std: float = 0.04):
        self.puf = ArbiterPUF(n_stages=n_stages, noise_std=noise_std)
        self.fuzzy_extractor = FuzzyExtractor(key_bytes=32, repetition_factor=repetition_factor)
        self.enrolled_challenges: Optional[np.ndarray] = None
        self.helper_data: Optional[np.ndarray] = None
        self.verification_tag: Optional[str] = None
        self.root_puf_key: Optional[bytes] = None
        self.is_enrolled: bool = False

    def enroll_device(self, num_challenges: int = None) -> Dict[str, Any]:
        """
        Enrolls the device by evaluating a set of reference challenges,
        generating the PUF root key K_PUF and public helper data W.
        """
        if num_challenges is None:
            num_challenges = self.fuzzy_extractor.codeword_length

        self.enrolled_challenges = self.puf.generate_random_challenges(num_challenges, seed=1337)
        golden_response = self.puf.evaluate_response_block(self.enrolled_challenges, with_noise=False)

        key, helper_data, tag = self.fuzzy_extractor.generate(golden_response)
        self.root_puf_key = key
        self.helper_data = helper_data
        self.verification_tag = tag
        self.is_enrolled = True

        return {
            "status": "ENROLLED",
            "device_seed": f"0x{self.puf.device_seed:016X}",
            "stages": self.puf.n_stages,
            "codeword_length": self.fuzzy_extractor.codeword_length,
            "helper_data_shape": list(self.helper_data.shape),
            "verification_tag": self.verification_tag,
            "key_fingerprint": hashlib.sha256(self.root_puf_key).hexdigest()[:16]
        }

    def authenticate_device(self) -> Tuple[bool, Dict[str, Any]]:
        """
        Simulates authenticating the device in a real environment.
        The PUF is queried again with thermal/temporal noise present.
        The fuzzy extractor attempts to reproduce the exact root key.
        """
        if not self.is_enrolled:
            raise RuntimeError("Device has not been enrolled yet. Call enroll_device() first.")

        # Query PUF under operational noise
        t0 = time.perf_counter()
        noisy_response = self.puf.evaluate_response_block(self.enrolled_challenges, with_noise=True)
        t_eval = (time.perf_counter() - t0) * 1000.0

        success, recovered_key = self.fuzzy_extractor.reproduce(
            noisy_response, self.helper_data, self.verification_tag
        )

        if not success:
            return False, {
                "authenticated": False,
                "error": "PUF key reproduction failed. Excessive noise or invalid hardware instance.",
                "latency_ms": t_eval
            }

        # Generate a timed Layer 1 session token
        session_nonce = str(time.time_ns()).encode('utf-8')
        session_token = hmac.new(recovered_key, b"L1_AUTH:" + session_nonce, hashlib.sha256).hexdigest()

        return True, {
            "authenticated": True,
            "layer": "LAYER_1_SOFTWARE_PUF",
            "session_token": session_token,
            "key_fingerprint": hashlib.sha256(recovered_key).hexdigest()[:16],
            "puf_latency_ms": round(t_eval, 3),
            "root_key": recovered_key
        }

if __name__ == "__main__":
    service = PUFAuthenticationService()
    enrollment = service.enroll_device()
    print("Enrollment info:", enrollment)
    auth_ok, auth_data = service.authenticate_device()
    print("Authentication result:", auth_ok, auth_data["session_token"])
