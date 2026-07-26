"""
MedShield AI -- Laptop 3 Defense Server

Intercepts pump commands sent to /dose, runs them through the 9-layer
detection pipeline (rules -> behaviour baseline -> ML models -> ESC
failsafe), then either forwards a safe command to Laptop 1's pump or
blocks it and notifies Laptop 1 via /medshield_block.

Run: python main.py
"""
import math
import sys
import threading
import time
from collections import defaultdict, deque
from datetime import datetime
from pathlib import Path

import requests
import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import PUMP_URL, MEDSHIELD_PORT, MEDSHIELD_DEVICE_ID
from pipeline import behaviour, esc, ml_models, rules, trust_xai

app = FastAPI(title="MedShield AI -- Laptop 3 Defense Server")
trust_engine = trust_xai.TrustEngine()


@app.exception_handler(RequestValidationError)
async def clean_validation_error(request: Request, exc: RequestValidationError):
    # Starlette's JSONResponse hardcodes allow_nan=False, so the *default*
    # validation-error handler crashes with an unhandled 500 while trying to
    # echo a rejected NaN/Infinity value back in the error detail -- the
    # exact input this handler exists to reject cleanly in the first place.
    # Report just the message and field location, never the raw input value.
    errors = [{"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": errors})

_command_log = deque(maxlen=50)
_freq_window = defaultdict(lambda: deque(maxlen=100))
_FREQ_WINDOW_SECONDS = 60

# FastAPI runs sync `def` routes in a thread pool, so concurrent /dose
# requests are genuinely concurrent -- this guards every mutation of the
# counters/log/frequency-window/trust-score below (mirrors app.py's own
# state_lock on Laptop 1).
_state_lock = threading.Lock()

blocked_count = 0
allowed_count = 0


class DoseCommand(BaseModel):
    units: float
    source: str = "UNKNOWN"
    auth_token: str = ""
    source_mac: str = "00:00:00:00:00:00"

    @field_validator("units")
    @classmethod
    def units_must_be_finite(cls, v: float) -> float:
        # Python's json parser lenient-accepts the non-standard NaN/Infinity
        # tokens, and NaN comparisons are always False -- so `units < 0` and
        # `units > DOSAGE_CAP_UNITS` both silently pass a NaN straight
        # through every rule check. It would only surface later as an
        # unhandled 500 when something finally tried to JSON-serialize it.
        # Reject it cleanly at the boundary instead.
        if not math.isfinite(v):
            raise ValueError("units must be a finite number")
        return v


def _track_frequency(source: str) -> int:
    """Commands received from this source in the last 60s (payload has no
    command_frequency field of its own, so MedShield tracks it itself)."""
    now = time.time()
    with _state_lock:
        window = _freq_window[source]
        window.append(now)
        while window and now - window[0] > _FREQ_WINDOW_SECONDS:
            window.popleft()
        return len(window)


def _fetch_live_glucose() -> float:
    try:
        r = requests.get(f"{PUMP_URL}/status", timeout=1.5)
        if r.ok:
            return float(r.json().get("glucose_level", 130.0))
    except requests.RequestException:
        pass
    return 130.0  # Laptop 1 unreachable -- fall back to a safe assumed reading


@app.get("/ping")
def ping():
    return {"status": "online", "device": MEDSHIELD_DEVICE_ID, "timestamp": datetime.now().isoformat()}


@app.get("/status")
def status():
    with _state_lock:
        return {
            "device": MEDSHIELD_DEVICE_ID,
            "trust_score": round(trust_engine.trust_score, 3),
            "blocked_count": blocked_count,
            "allowed_count": allowed_count,
        }


@app.get("/log")
def log():
    with _state_lock:
        return list(_command_log)


@app.get("/config")
def config():
    """Lets the dashboard (static JS, no access to config.py) discover where
    Laptop 1 lives without hardcoding it into the page."""
    return {"pump_url": PUMP_URL, "medshield_device": MEDSHIELD_DEVICE_ID}


@app.post("/dose")
def receive_dose(cmd: DoseCommand):
    global blocked_count, allowed_count

    frequency = _track_frequency(cmd.source)
    hour = datetime.now().hour
    glucose = _fetch_live_glucose()

    findings = []

    for layer, check in [
        ("L1 Zero Trust Engine", lambda: rules.check_zero_trust(cmd.auth_token, cmd.source)),
        ("L2 Rule Engine", lambda: rules.check_rule_engine(cmd.units, frequency)),
        ("L4 Device Fingerprint", lambda: rules.check_fingerprint(cmd.source_mac, cmd.source)),
        ("L5 Behaviour Baseline", lambda: behaviour.check_behaviour(cmd.source, cmd.units)),
    ]:
        hit, reason = check()
        if hit:
            findings.append((layer, reason))

    # Only pay for the ML models when the fast rule checks didn't already
    # decide it -- keeps the "obviously an attack" path near-instant.
    if not findings:
        anomaly_hit, anomaly_reason, _meta = ml_models.check_anomaly(glucose, cmd.units, hour, frequency)
        if anomaly_hit:
            findings.append(("L3 AI Anomaly Detection", anomaly_reason))

        twin_hit, twin_reason = ml_models.check_digital_twin(glucose, cmd.units, frequency, hour)
        if twin_hit:
            findings.append(("L6 Digital Twin Validator", twin_reason))

    esc_hit, esc_reason = esc.check_esc(cmd.units)
    if esc_hit:
        findings.append(("ESC Emergency Safety Ctrl", esc_reason))

    is_attack = bool(findings)
    layer_trigger, shap_reason = trust_xai.build_reason(findings)
    ts = datetime.now().strftime("%H:%M:%S")

    if is_attack:
        risk_score = 0.99 if "ESC" in layer_trigger else 0.97
        payload = {
            "attack_type": layer_trigger,
            "source": cmd.source,
            "units": cmd.units,
            "risk_score": risk_score,
            "layer_trigger": layer_trigger,
            "shap_reason": shap_reason,
            "trust_decay": 0.10,
        }
        with _state_lock:
            blocked_count += 1
            trust_engine.on_block()
            _command_log.appendleft({"time": ts, "decision": "BLOCKED", "findings": findings, **payload})
        try:
            requests.post(f"{PUMP_URL}/medshield_block", json=payload, timeout=2)
        except requests.RequestException:
            pass
        return {"decision": "BLOCKED", **payload}

    behaviour.record_behaviour(cmd.source, cmd.units)
    with _state_lock:
        allowed_count += 1
        trust_engine.on_allow()
        _command_log.appendleft({
            "time": ts, "decision": "ALLOWED", "source": cmd.source, "units": cmd.units, "findings": [],
        })
    try:
        requests.post(f"{PUMP_URL}/dose", json=cmd.model_dump(), timeout=2)
    except requests.RequestException:
        pass
    return {"decision": "ALLOWED", "source": cmd.source, "units": cmd.units}


# Registered last so it never shadows the API routes above -- Starlette
# matches routes in registration order, and a mount only catches what no
# earlier route claimed.
app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent / "dashboard", html=True), name="dashboard")


if __name__ == "__main__":
    print(f"""
================================================================
  MedShield AI -- Laptop 3 (Defense Server)
  Device    : {MEDSHIELD_DEVICE_ID}
  Running   : http://0.0.0.0:{MEDSHIELD_PORT}
  Pipeline  : L1 ZeroTrust / L2 Rules / L3 Anomaly / L4 Fingerprint /
              L5 Behaviour / L6 DigitalTwin / L7 XAI / L8 Trust / ESC
  Forwards allowed commands, blocks attacks to: {PUMP_URL}
================================================================
""")
    uvicorn.run(app, host="0.0.0.0", port=MEDSHIELD_PORT)
