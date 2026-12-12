"""
Layer 2: TPM 2.0 Platform Configuration Registers (PCR) Engine
Implements the 24 SHA-256 PCR registers adhering to TCG TPM 2.0 specifications
with measurement extension and platform policy digest computation.
"""

import hashlib
from typing import Dict, List, Union

class TPM_PCR_Bank:
    """
    Simulates the SHA-256 PCR bank of a TPM 2.0 cryptoprocessor (PCR 0 to PCR 23).
    PCRs represent the cumulative, immutable hash chain of platform state measurements.
    """
    NUM_PCRS = 24
    RESET_VALUE = bytes(32)  # All zeros for SHA-256

    # Standard TCG PCR assignments
    PCR_MAPPING = {
        0: "SRTM, BIOS, CRTM & Firmware Execution",
        1: "Platform Motherboard Configuration",
        2: "UEFI Option ROMs",
        3: "UEFI Device Configurations",
        4: "Boot Manager & OS Loader Code",
        7: "Secure Boot State & Certificates",
        10: "IMA (Integrity Measurement Architecture)",
        14: "OS Kernel & Hypervisor State",
        15: "Application Binary & PUF Security Configuration"
    }

    def __init__(self):
        self.registers: Dict[int, bytes] = {i: self.RESET_VALUE for i in range(self.NUM_PCRS)}
        self._initialize_baseline_platform()

    def _initialize_baseline_platform(self):
        """Measures standard baseline golden platform components."""
        self.extend(0, b"BIOS_FIRMWARE_REV_2.4.1_SECURE_BUILD")
        self.extend(1, b"MOTHERBOARD_OEM_PLATFORM_CONFIG_X64")
        self.extend(4, b"WINDOWS_BOOT_LOADER_WINLOAD_EFI_SIGNED")
        self.extend(7, b"SECUREBOOT_ENABLED_PK_KEK_DB_TRUSTED")
        self.extend(14, b"NTOSKRNL_EXE_INTEGRITY_MEASURED")
        self.extend(15, b"QUANTUM_CYBER_PUF_CORE_AGENT_V1.0")

    def read_pcr(self, pcr_index: int) -> str:
        """Returns hex string of the specified PCR register."""
        if not (0 <= pcr_index < self.NUM_PCRS):
            raise ValueError(f"Invalid PCR index {pcr_index}. Must be 0..23.")
        return self.registers[pcr_index].hex()

    def extend(self, pcr_index: int, measurement: Union[bytes, str]) -> str:
        """
        Executes TPM2_PCR_Extend:
        PCR[i]_new = SHA256(PCR[i]_old || Measurement_SHA256)
        """
        if not (0 <= pcr_index < self.NUM_PCRS):
            raise ValueError(f"Invalid PCR index {pcr_index}. Must be 0..23.")

        if isinstance(measurement, str):
            meas_bytes = hashlib.sha256(measurement.encode('utf-8')).digest()
        else:
            meas_bytes = hashlib.sha256(measurement).digest()

        current_val = self.registers[pcr_index]
        new_val = hashlib.sha256(current_val + meas_bytes).digest()
        self.registers[pcr_index] = new_val
        return new_val.hex()

    def compute_policy_digest(self, pcr_indices: List[int]) -> bytes:
        """
        Computes the composite policy digest for a given set of PCR indices:
        PolicyDigest = SHA256(PCR[i_0] || PCR[i_1] || ... || PCR[i_k])
        """
        concatenated = b""
        for idx in sorted(pcr_indices):
            if not (0 <= idx < self.NUM_PCRS):
                raise ValueError(f"Invalid PCR index {idx}.")
            concatenated += self.registers[idx]
        return hashlib.sha256(concatenated).digest()

    def get_summary(self) -> Dict[str, str]:
        """Returns readable summary of key security PCRs."""
        return {
            f"PCR_{i:02d} ({self.PCR_MAPPING.get(i, 'Platform Ext')})": self.read_pcr(i)[:16] + "..."
            for i in [0, 1, 4, 7, 14, 15]
        }

if __name__ == "__main__":
    bank = TPM_PCR_Bank()
    print("Baseline PCR summary:")
    for k, v in bank.get_summary().items():
        print(f"  {k}: {v}")
