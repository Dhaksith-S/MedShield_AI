"""
L5 Behaviour Baseline — lightweight per-device z-score check.
Distinct from L6's LSTM digital twin: this is a cheap running mean/3-sigma
per source device, independent of the trained models.
"""
import statistics
from collections import defaultdict
from typing import Optional, Tuple

_WINDOW = 20
_history: dict = defaultdict(list)


def check_behaviour(source: str, units: float) -> Tuple[bool, Optional[str]]:
    """Read-only: compares against the existing baseline, does not mutate it.
    record_behaviour() is what updates the baseline, and main.py only calls
    that for commands the full pipeline ultimately allowed -- otherwise a
    string of blocked-anyway large-dose attempts could poison a source's
    baseline upward before a real attack, defeating the whole check.
    """
    hist = _history[source]
    if len(hist) < 5:
        return False, None

    mean = statistics.mean(hist)
    stdev = statistics.pstdev(hist) or 1.0
    z = abs(units - mean) / stdev
    if z > 3:
        return True, f"Dose {units:.1f}U is {z:.1f}sigma from {source}'s baseline (avg {mean:.1f}U)"
    return False, None


def record_behaviour(source: str, units: float) -> None:
    """Only call this for commands that were ultimately allowed."""
    hist = _history[source]
    hist.append(units)
    if len(hist) > _WINDOW:
        hist.pop(0)
