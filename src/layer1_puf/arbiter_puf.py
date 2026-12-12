"""
Layer 1: Arbiter PUF (Physically Unclonable Function) Simulation Model
Implements a mathematical multi-stage delay Arbiter PUF with realistic
manufacturing variations, thermal noise, and evaluation metrics.
"""

import numpy as np
from typing import List, Union, Tuple
from .hardware_entropy import HardwareEntropyHarvester

class ArbiterPUF:
    """
    Simulates a multi-stage Arbiter Delay PUF.
    Each device has a unique set of delay weights w representing silicon manufacturing
    imperfections. The delay difference Delta is: Delta(C) = w^T * Phi(C)
    where Phi(C) is the cumulative parity vector of the challenge C.
    """
    def __init__(self, n_stages: int = 64, device_seed: int = None, noise_std: float = 0.05):
        self.n_stages = n_stages
        self.noise_std = noise_std

        if device_seed is None:
            harvester = HardwareEntropyHarvester()
            device_seed = harvester.generate_intrinsic_seed()
        self.device_seed = device_seed

        # Generate unique intrinsic delay weights for this PUF instance
        # Delay stages have base nominal delay ~1.0 with Gaussian variation ~0.1
        rng = np.random.default_rng(device_seed)
        self.weights = rng.normal(loc=0.0, scale=1.0, size=n_stages + 1)

    @staticmethod
    def challenge_to_parity(challenge: np.ndarray) -> np.ndarray:
        """
        Transforms an N-bit challenge C in {0, 1}^N into the parity feature vector Phi in {-1, 1}^(N+1).
        Phi_i = product_{j=i}^{N-1} (1 - 2*c_j) for i = 0..N-1, and Phi_N = 1 (bias).
        """
        c_transformed = 1.0 - 2.0 * challenge.astype(np.float64)
        # Suffix cumulative product
        phi = np.empty(len(challenge) + 1, dtype=np.float64)
        phi[-1] = 1.0
        acc = 1.0
        for i in range(len(challenge) - 1, -1, -1):
            acc *= c_transformed[i]
            phi[i] = acc
        return phi

    def evaluate_bit(self, challenge: Union[List[int], np.ndarray], with_noise: bool = True) -> int:
        """
        Evaluates a single N-bit challenge and returns a 1-bit response (0 or 1).
        """
        challenge = np.asarray(challenge, dtype=np.int8)
        if len(challenge) != self.n_stages:
            raise ValueError(f"Challenge length {len(challenge)} does not match {self.n_stages} stages.")

        phi = self.challenge_to_parity(challenge)
        delta = float(np.dot(self.weights, phi))

        if with_noise and self.noise_std > 0:
            noise = np.random.normal(0.0, self.noise_std)
            delta += noise

        return 1 if delta >= 0 else 0

    def evaluate_response_block(self, challenges: np.ndarray, with_noise: bool = True) -> np.ndarray:
        """
        Evaluates an array of challenges of shape (K, n_stages) and returns a binary array of shape (K,).
        """
        responses = np.zeros(len(challenges), dtype=np.int8)
        for idx, ch in enumerate(challenges):
            responses[idx] = self.evaluate_bit(ch, with_noise=with_noise)
        return responses

    def generate_random_challenges(self, count: int, seed: int = None) -> np.ndarray:
        """Generates random N-bit challenges."""
        rng = np.random.default_rng(seed)
        return rng.integers(0, 2, size=(count, self.n_stages), dtype=np.int8)

    def evaluate_reliability(self, test_challenges: np.ndarray, num_trials: int = 50) -> float:
        """
        Computes intra-device reliability under noise:
        Reliability = 100% - (Intra-Hamming Distance / K) * 100%
        Nominal target: 95% - 99%.
        """
        golden = self.evaluate_response_block(test_challenges, with_noise=False)
        total_errors = 0
        total_bits = len(test_challenges) * num_trials

        for _ in range(num_trials):
            noisy = self.evaluate_response_block(test_challenges, with_noise=True)
            total_errors += int(np.sum(golden != noisy))

        bit_error_rate = total_errors / total_bits
        reliability = (1.0 - bit_error_rate) * 100.0
        return reliability

    @staticmethod
    def evaluate_uniqueness(puf_a: "ArbiterPUF", puf_b: "ArbiterPUF", test_challenges: np.ndarray) -> float:
        """
        Computes inter-device uniqueness across two different PUF instances:
        Uniqueness = (Inter-Hamming Distance / K) * 100%
        Nominal target: ~50% (ideal random divergence between different devices).
        """
        resp_a = puf_a.evaluate_response_block(test_challenges, with_noise=False)
        resp_b = puf_b.evaluate_response_block(test_challenges, with_noise=False)
        diff = np.sum(resp_a != resp_b)
        uniqueness = (diff / len(test_challenges)) * 100.0
        return uniqueness

if __name__ == "__main__":
    puf1 = ArbiterPUF(n_stages=64)
    puf2 = ArbiterPUF(n_stages=64)
    challenges = puf1.generate_random_challenges(128, seed=42)

    reliability = puf1.evaluate_reliability(challenges)
    uniqueness = ArbiterPUF.evaluate_uniqueness(puf1, puf2, challenges)

    print(f"PUF 1 Seed: 0x{puf1.device_seed:016X}")
    print(f"PUF 2 Seed: 0x{puf2.device_seed:016X}")
    print(f"Reliability (Intra-device): {reliability:.2f}%")
    print(f"Uniqueness (Inter-device):  {uniqueness:.2f}%")
