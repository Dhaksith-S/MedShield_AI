"""
Emergency Safety Control — final hard failsafe that overrides every other
layer. Mirrors IEC 62443 / FDA failsafe intent: no model or rule verdict can
let a dose past the absolute physiological ceiling through.
"""
from typing import Optional, Tuple

ABSOLUTE_MAX_UNITS = 100.0


def check_esc(units: float) -> Tuple[bool, Optional[str]]:
    if units >= ABSOLUTE_MAX_UNITS:
        return True, f"ESC hard failsafe: {units:.0f}U exceeds absolute ceiling ({ABSOLUTE_MAX_UNITS:.0f}U)"
    return False, None
