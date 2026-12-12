"""
Layer 1: Hardware Entropy Harvester for Software PUF
Extracts high-resolution CPU timing jitter and micro-architectural variance
to seed the intrinsic physical variation weights of the software PUF.
"""

import time
import math
import hashlib
import platform
import os
from typing import Tuple, Dict, Any

class HardwareEntropyHarvester:
    """
    Harvests sub-microsecond timing jitter from CPU instruction cache & memory bus
    combined with host platform attributes to form a device-intrinsic entropy seed.
    """
    def __init__(self, sample_rounds: int = 128):
        self.sample_rounds = sample_rounds

    def sample_timing_jitter(self) -> bytes:
        """
        Samples CPU performance counter jitter across repeated memory/ALU loops.
        Even identical code exhibits micro-variations due to cache misses, thread scheduling,
        and clock frequency scaling (thermal throttle jitter).
        """
        jitter_bits = []
        state = 0x5A5A5A5A

        for i in range(self.sample_rounds):
            t1 = time.perf_counter_ns()
            # Perform a burst of memory and arithmetic ops
            for j in range(256):
                state = (state * 1664525 + 1013904223) & 0xFFFFFFFF
                state ^= (state >> 13)
            t2 = time.perf_counter_ns()
            delta = t2 - t1
            # Extract least significant bit of delta
            jitter_bits.append(str(delta & 1))

        jitter_stream = "".join(jitter_bits).encode('utf-8')
        return hashlib.sha256(jitter_stream).digest()

    def get_device_fingerprint(self) -> Dict[str, Any]:
        """
        Collects platform hardware markers (OS, CPU count, node, processor).
        """
        return {
            "node": platform.node(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count() or 4,
            "system": platform.system()
        }

    def generate_intrinsic_seed(self) -> int:
        """
        Produces a 64-bit integer seed bound to both the hardware host identity
        and measured micro-architectural timing jitter.
        """
        fp = self.get_device_fingerprint()
        fp_str = f"{fp['node']}:{fp['machine']}:{fp['processor']}:{fp['cpu_count']}"
        fp_hash = hashlib.sha256(fp_str.encode('utf-8')).digest()
        jitter_hash = self.sample_timing_jitter()

        combined = bytes(a ^ b for a, b in zip(fp_hash, jitter_hash))
        seed_int = int.from_bytes(combined[:8], byteorder='big')
        return seed_int

    @staticmethod
    def shannon_entropy(data: bytes) -> float:
        """Calculates Shannon entropy in bits per byte (max 8.0)."""
        if not data:
            return 0.0
        frequencies = {}
        for b in data:
            frequencies[b] = frequencies.get(b, 0) + 1
        n = len(data)
        entropy = 0.0
        for count in frequencies.values():
            p = count / n
            entropy -= p * math.log2(p)
        return entropy

if __name__ == "__main__":
    harvester = HardwareEntropyHarvester()
    seed = harvester.generate_intrinsic_seed()
    jitter = harvester.sample_timing_jitter()
    print(f"Device Intrinsic Seed: 0x{seed:016X}")
    print(f"Entropy: {harvester.shannon_entropy(jitter):.4f} bits/byte")
