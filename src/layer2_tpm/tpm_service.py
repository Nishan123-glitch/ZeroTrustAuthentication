"""
Layer 2: TPM Binding Service
Orchestrates platform PCR integrity checks, golden state policy sealing,
and cryptographic binding of Layer 1 PUF credentials to the host platform.
"""

import time
import hashlib
from typing import Dict, Any, List, Tuple, Optional
from .tpm_pcr import TPM_PCR_Bank
from .tpm_crypto import TPM_CryptoEngine

class TPMBindingService:
    """
    Manages Layer 2 TPM security.
    Locks (seals) the Layer 1 PUF root key to specific hardware platform configuration registers (PCRs).
    Any hardware tampering, unauthorized OS modification, or debugger injection breaks unsealing.
    """
    DEFAULT_PCR_POLICY = [0, 1, 4, 7, 14, 15]

    def __init__(self, pcr_bank: Optional[TPM_PCR_Bank] = None):
        self.pcr_bank = pcr_bank if pcr_bank is not None else TPM_PCR_Bank()
        self.crypto_engine = TPM_CryptoEngine()
        self.sealed_vault: Optional[Dict[str, Any]] = None
        self.golden_policy_digest: Optional[bytes] = None

    def seal_puf_key(self, puf_root_key: bytes, pcr_indices: List[int] = None) -> Dict[str, Any]:
        """
        Seals the Layer 1 PUF key to the platform configuration registers.
        """
        if pcr_indices is None:
            pcr_indices = self.DEFAULT_PCR_POLICY

        policy_digest = self.pcr_bank.compute_policy_digest(pcr_indices)
        self.golden_policy_digest = policy_digest

        t0 = time.perf_counter()
        self.sealed_vault = self.crypto_engine.seal(puf_root_key, policy_digest, pcr_indices)
        seal_time_ms = (time.perf_counter() - t0) * 1000.0

        return {
            "status": "SEALED",
            "layer": "LAYER_2_TPM_BINDING",
            "pcr_policy": pcr_indices,
            "policy_digest": policy_digest.hex()[:32] + "...",
            "vault_ciphertext_sample": self.sealed_vault["ciphertext"][:32] + "...",
            "seal_latency_ms": round(seal_time_ms, 3)
        }

    def verify_and_unseal(self) -> Tuple[bool, Optional[bytes], Dict[str, Any]]:
        """
        Queries current PCR states and attempts to unseal the protected PUF root key.
        """
        if self.sealed_vault is None:
            raise RuntimeError("No sealed vault found. Call seal_puf_key() first.")

        pcr_indices = self.sealed_vault["pcr_selection"]
        current_policy_digest = self.pcr_bank.compute_policy_digest(pcr_indices)

        t0 = time.perf_counter()
        success, key, msg = self.crypto_engine.unseal(self.sealed_vault, current_policy_digest)
        unseal_time_ms = (time.perf_counter() - t0) * 1000.0

        report = {
            "verified": success,
            "layer": "LAYER_2_TPM_BINDING",
            "message": msg,
            "latency_ms": round(unseal_time_ms, 3),
            "current_policy_digest": current_policy_digest.hex()[:32] + "..."
        }

        if success:
            report["key_fingerprint"] = hashlib.sha256(key).hexdigest()[:16]
            return True, key, report
        else:
            return False, None, report

    def simulate_platform_tamper(self, pcr_index: int = 14, malicious_event: str = "KERNEL_INJECTION_ROOTKIT_DETECTED") -> Dict[str, Any]:
        """
        Simulates an attacker tampering with the OS / boot sequence (e.g. malicious driver loaded into kernel).
        This updates the PCR register, corrupting the policy digest.
        """
        old_val = self.pcr_bank.read_pcr(pcr_index)
        new_val = self.pcr_bank.extend(pcr_index, malicious_event.encode('utf-8'))
        return {
            "event": "PLATFORM_TAMPER_SIMULATED",
            "pcr_altered": pcr_index,
            "description": malicious_event,
            "old_pcr": old_val[:16] + "...",
            "new_pcr": new_val[:16] + "..."
        }

if __name__ == "__main__":
    tpm = TPMBindingService()
    puf_key = b"PUF_KEY_32BYTES_SECURE_AUTH_0123"
    seal_res = tpm.seal_puf_key(puf_key)
    print("Seal Result:", seal_res)

    ok, key, report = tpm.verify_and_unseal()
    print("Unseal Result (Healthy Platform):", ok, report["message"])

    # Simulate attack
    tpm.simulate_platform_tamper(14, "MALICIOUS_ROOTKIT_PATCH")
    ok_tamper, _, report_tamper = tpm.verify_and_unseal()
    print("Unseal Result (After Tampering):", ok_tamper, report_tamper["message"])
