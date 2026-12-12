"""
Layer 1: Fuzzy Extractor for PUF Key Generation and Mutual Authentication
Implements a Secure Sketch and Fuzzy Extractor (Gen, Rep) using an error-correcting
block code (repetition / majority-vote code) with SHA-256 / HMAC verification.
"""

import os
import hashlib
import hmac
import numpy as np
from typing import Tuple, Optional

class FuzzyExtractor:
    """
    Fuzzy Extractor that extracts a clean, stable 256-bit cryptographic key from
    a noisy PUF response vector and later reproduces the exact key using public helper data.
    """
    def __init__(self, key_bytes: int = 32, repetition_factor: int = 5):
        """
        :param key_bytes: Desired cryptographic key size (e.g. 32 bytes = 256 bits).
        :param repetition_factor: Repetition code block size for error correction.
                                  Can correct up to (repetition_factor - 1) // 2 errors per bit.
        """
        self.key_bytes = key_bytes
        self.repetition_factor = repetition_factor
        self.key_bits = key_bytes * 8
        self.codeword_length = self.key_bits * self.repetition_factor

    def _encode_key(self, key_bits: np.ndarray) -> np.ndarray:
        """Encodes key bits by repeating each bit `repetition_factor` times."""
        return np.repeat(key_bits, self.repetition_factor)

    def _decode_codeword(self, noisy_codeword: np.ndarray) -> np.ndarray:
        """Decodes codeword using majority voting on each repeated block."""
        blocks = noisy_codeword.reshape(-1, self.repetition_factor)
        # Sum across rows; if sum > repetition_factor / 2, bit is 1 else 0
        decoded = (np.sum(blocks, axis=1) > (self.repetition_factor / 2)).astype(np.int8)
        return decoded

    @staticmethod
    def _bytes_to_bits(b: bytes) -> np.ndarray:
        """Converts bytes to binary numpy array of {0, 1}."""
        return np.unpackbits(np.frombuffer(b, dtype=np.uint8)).astype(np.int8)

    @staticmethod
    def _bits_to_bytes(bits: np.ndarray) -> bytes:
        """Converts binary numpy array of {0, 1} to bytes."""
        return np.packbits(bits).tobytes()

    def generate(self, puf_response: np.ndarray) -> Tuple[bytes, np.ndarray, str]:
        """
        Gen(R) -> (Key, HelperData, VerificationTag)
        Enrolls a clean PUF response.
        """
        if len(puf_response) < self.codeword_length:
            raise ValueError(
                f"PUF response length ({len(puf_response)}) is too short for codeword length ({self.codeword_length})."
            )

        # Slice response to required codeword length
        r = puf_response[:self.codeword_length].astype(np.int8)

        # Generate a uniform random 256-bit key
        secret_key_bytes = os.urandom(self.key_bytes)
        key_bits = self._bytes_to_bits(secret_key_bytes)

        # Encode key into error-correcting codeword C
        codeword = self._encode_key(key_bits)

        # Helper Data W = R XOR C
        helper_data = r ^ codeword

        # Generate verification tag: Tag = HMAC-SHA256(Key, "PUF_VERIFY_TAG")
        tag = hmac.new(secret_key_bytes, b"PUF_VERIFY_TAG", hashlib.sha256).hexdigest()

        return secret_key_bytes, helper_data, tag

    def reproduce(self, noisy_puf_response: np.ndarray, helper_data: np.ndarray, tag: str) -> Tuple[bool, Optional[bytes]]:
        """
        Rep(R', W, Tag) -> (Success, Key')
        Reproduces the exact key from noisy response R' and public helper data W.
        """
        if len(noisy_puf_response) < self.codeword_length:
            return False, None

        r_prime = noisy_puf_response[:self.codeword_length].astype(np.int8)

        # Reconstructed noisy codeword C' = R' XOR W
        noisy_codeword = r_prime ^ helper_data

        # Decode using majority voting
        recovered_key_bits = self._decode_codeword(noisy_codeword)
        recovered_key_bytes = self._bits_to_bytes(recovered_key_bits)

        # Verify tag
        computed_tag = hmac.new(recovered_key_bytes, b"PUF_VERIFY_TAG", hashlib.sha256).hexdigest()

        if hmac.compare_digest(computed_tag, tag):
            return True, recovered_key_bytes
        else:
            return False, None

if __name__ == "__main__":
    fe = FuzzyExtractor(key_bytes=32, repetition_factor=5)
    clean_puf = np.random.randint(0, 2, size=fe.codeword_length, dtype=np.int8)

    key, helper_data, tag = fe.generate(clean_puf)
    print(f"Original Key (hex): {key.hex()[:32]}...")

    # Introduce 5% random bit flips to simulate physical noise
    noisy_puf = clean_puf.copy()
    error_indices = np.random.choice(len(clean_puf), size=int(0.05 * len(clean_puf)), replace=False)
    noisy_puf[error_indices] ^= 1

    success, reproduced_key = fe.reproduce(noisy_puf, helper_data, tag)
    print(f"Reproduced successfully? {success}")
    if success:
        print(f"Reproduced Key:     {reproduced_key.hex()[:32]}...")
        assert key == reproduced_key
