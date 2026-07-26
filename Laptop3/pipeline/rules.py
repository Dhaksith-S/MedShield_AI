"""
L1 Zero Trust Engine + L2 Rule Engine + L4 Device Fingerprint.
Fast, stateless checks on the raw command — no model inference, so these
run first and let obvious attacks get blocked without paying for ML.
"""
from typing import Optional, Tuple

DOSAGE_CAP_UNITS = 50.0
RATE_LIMIT_PER_MINUTE = 40

# Known-good devices for this demo network: MAC -> the source name allowed to claim it.
KNOWN_DEVICES = {
    "AA:BB:CC:DD:EE:02": "CGM_001",
    "AA:BB:CC:DD:EE:03": "DrApp_A",
    "AA:BB:CC:DD:EE:04": "PatientApp",
}

INVALID_TOKENS = {"", "fake", "spoof", "spoof_token", "stolen_jwt"}


def check_zero_trust(auth_token: str, source: str) -> Tuple[bool, Optional[str]]:
    """L1 — reject missing, empty, or known-bad tokens."""
    if not auth_token or auth_token in INVALID_TOKENS:
        return True, f"Invalid or missing auth token ('{auth_token or 'none'}') from {source}"
    return False, None


def check_rule_engine(units: float, frequency: int) -> Tuple[bool, Optional[str]]:
    """L2 — hard dosage cap and command-rate limit.

    Negative dosage is physically impossible (you can't inject a negative
    amount of insulin) and is rejected outright here rather than left to the
    ML layer downstream -- a crafted negative value that happens to look
    "normal" to the Autoencoder would otherwise slip through undetected.
    """
    if units < 0:
        return True, f"Negative dose ({units:.1f}U) is not physically valid"
    if units > DOSAGE_CAP_UNITS:
        return True, f"Dose {units:.0f}U exceeds safe limit ({DOSAGE_CAP_UNITS:.0f}U)"
    if frequency > RATE_LIMIT_PER_MINUTE:
        return True, f"Command frequency {frequency}/min exceeds rate limit ({RATE_LIMIT_PER_MINUTE}/min)"
    return False, None


def check_fingerprint(source_mac: str, source: str) -> Tuple[bool, Optional[str]]:
    """L4 — source MAC must be a known device, and must match the claimed source name."""
    known_source = KNOWN_DEVICES.get(source_mac)
    if known_source is None:
        return True, f"Unknown device MAC {source_mac}"
    if known_source != source:
        return True, f"Device identity mismatch: MAC {source_mac} belongs to {known_source}, claimed {source}"
    return False, None
