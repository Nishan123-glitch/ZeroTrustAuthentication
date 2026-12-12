"""
Layer 2: TPM 2.0 Cryptographic Binding & Sealing Engine
Implements TPM2_Seal and TPM2_Unseal operations binding cryptographic assets
(such as the Layer 1 PUF Key) to hardware Platform Configuration Registers (PCRs).
"""

import os
import hashlib
from typing import Dict, Any, List, Tuple
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

class TPM_CryptoEngine:
    """
    Simulates the cryptographic subsystem of a TPM 2.0 chip.
    Provides Storage Root Key (SRK) protection and PCR Policy Sealing/Unsealing.
    """
    def __init__(self, srk_seed: bytes = None):
        # Master Storage Root Key (SRK) protected inside TPM silicon boundary
        self.srk = srk_seed if srk_seed is not None else os.urandom(32)

    def _derive_sealing_key(self, policy_digest: bytes) -> bytes:
        """
        Derives an AES-256 sealing key using HKDF-SHA256 bound to the TPM SRK
        and the specific PCR policy digest.
        SealingKey = HKDF(IKM=SRK, Salt=PolicyDigest, Info="TPM2_PCR_SEAL")
        """
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=policy_digest,
            info=b"TPM2_PCR_SEAL"
        )
        return hkdf.derive(self.srk)

    def seal(self, secret: bytes, policy_digest: bytes, pcr_selection: List[int]) -> Dict[str, Any]:
        """
        Seals a secret (e.g. Layer 1 PUF key) to the current PCR policy.
        Returns a sealed blob containing ciphertext, IV, tag, and policy metadata.
        """
        sealing_key = self._derive_sealing_key(policy_digest)
        aesgcm = AESGCM(sealing_key)
        iv = os.urandom(12)

        # Authenticated Associated Data (AAD) binds the PCR selection indices
        aad = b"PCR_INDICES:" + ",".join(map(str, sorted(pcr_selection))).encode('utf-8')
        ciphertext = aesgcm.encrypt(iv, secret, aad)

        return {
            "pcr_selection": sorted(pcr_selection),
            "policy_digest": policy_digest.hex(),
            "iv": iv.hex(),
            "aad": aad.hex(),
            "ciphertext": ciphertext.hex(),
            "sealed_secret_len": len(secret)
        }

    def unseal(self, sealed_blob: Dict[str, Any], current_policy_digest: bytes) -> Tuple[bool, bytes, str]:
        """
        Attempts to unseal a previously sealed secret using the current PCR policy digest.
        If the platform state has changed (tampering/compromise), decryption fails.
        """
        # Re-derive key using CURRENT platform policy digest
        derived_key = self._derive_sealing_key(current_policy_digest)
        aesgcm = AESGCM(derived_key)

        iv = bytes.fromhex(sealed_blob["iv"])
        ciphertext = bytes.fromhex(sealed_blob["ciphertext"])
        aad = bytes.fromhex(sealed_blob["aad"])

        try:
            plaintext = aesgcm.decrypt(iv, ciphertext, aad)
            return True, plaintext, "SUCCESS: PCR integrity validated. Secret unsealed."
        except Exception:
            return False, b"", "SECURITY_VIOLATION: PCR policy mismatch! Platform integrity compromised or modified."

if __name__ == "__main__":
    engine = TPM_CryptoEngine()
    fake_policy = hashlib.sha256(b"GOLDEN_PCR_STATE").digest()
    pcr_sel = [0, 1, 7, 14, 15]

    secret = b"LAYER1_PUF_SECRET_KEY_ABC12345678"
    blob = engine.seal(secret, fake_policy, pcr_sel)
    print("Sealed blob generated.")

    # Valid unseal
    ok, dec, msg = engine.unseal(blob, fake_policy)
    print("Valid unseal:", ok, msg, dec)

    # Tampered unseal
    tampered_policy = hashlib.sha256(b"TAMPERED_BOOTLOADER").digest()
    ok_bad, _, msg_bad = engine.unseal(blob, tampered_policy)
    print("Tampered unseal:", ok_bad, msg_bad)
