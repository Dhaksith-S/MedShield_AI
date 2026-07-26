"""
L7 Explainable AI — turns whichever layers fired into a human-readable
reason. L8 Adaptive Trust Engine — decays/recovers a running trust score
for the pump connection, matching the trust_decay field Laptop 1's
/medshield_block endpoint expects.
"""
from typing import List, Optional, Tuple


class TrustEngine:
    def __init__(self, start: float = 0.92):
        self.trust_score = start

    def on_block(self, decay: float = 0.10) -> float:
        self.trust_score = max(0.0, self.trust_score - decay)
        return self.trust_score

    def on_allow(self, recover: float = 0.01) -> float:
        self.trust_score = min(1.0, self.trust_score + recover)
        return self.trust_score


def build_reason(findings: List[Tuple[str, str]]) -> Tuple[Optional[str], str]:
    """
    findings: (layer_name, reason) pairs from whichever layers fired, in the
    order they ran. layer_trigger is the first (highest-priority) one — the
    dashboard highlights that single layer; shap_reason lists all of them.
    """
    if not findings:
        return None, "All systems normal. No threats detected."
    layer_trigger = findings[0][0]
    shap_reason = "; ".join(f"{layer}: {reason}" for layer, reason in findings)
    return layer_trigger, shap_reason
