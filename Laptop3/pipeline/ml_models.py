"""
L3 AI Anomaly Detection (Isolation Forest + Autoencoder) and L6 Digital Twin
Validator (LSTM behaviour engine).

Reuses the exact models trained by the repo root's train_isolation_forest.py /
train_autoencoder.py / train_lstm_behavior.py, loaded from ../../models by an
absolute path (the root scripts load via CWD-relative "models/..." paths,
which only works if you happen to run them from the repo root — this loads
correctly regardless of where the process is started from).

The attack payload MedShield receives over the network only carries
{units, source, auth_token, source_mac} — it has no glucose reading of its
own. main.py fetches the pump's live glucose from Laptop 1's /status and
passes it in here; basal/carbs/correction use the same fixed defaults
dashboard_v2.py already uses for manual testing (basal=1, carbs=10,
correction=1), since the network attack payload has no equivalent fields.
"""
from pathlib import Path
from typing import Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model

_ROOT = Path(__file__).resolve().parent.parent.parent
_MODELS = _ROOT / "models"

_if_model = joblib.load(_MODELS / "isolation_forest.pkl")
_if_scaler = joblib.load(_MODELS / "scaler.pkl")

_ae_model = load_model(_MODELS / "autoencoder_model.keras")
_ae_scaler = joblib.load(_MODELS / "autoencoder_scaler.pkl")
_ae_threshold = joblib.load(_MODELS / "autoencoder_threshold.pkl")

_lstm_model = load_model(_MODELS / "patient_behavior_lstm.keras")
_lstm_scaler = joblib.load(_MODELS / "lstm_scaler.pkl")

_BEHAVIOR_FEATURES = [
    "glucose_level", "dosage", "basal_rate",
    "carbs", "correction_bolus", "command_frequency", "hour_of_day",
]

# Baseline sequence for the digital twin is loaded once at import time rather
# than re-reading the spreadsheet on every /dose call, to stay inside the
# demo's <25ms per-attack response budget.
_history_df = pd.read_excel(_ROOT / "patient_behavior_history.xlsx")
_lstm_sequence = np.expand_dims(
    _lstm_scaler.transform(_history_df[_BEHAVIOR_FEATURES].values)[-20:],
    axis=0,
)


def check_anomaly(glucose: float, dosage: float, hour: int, frequency: int) -> Tuple[bool, Optional[str], dict]:
    """
    L3 — Autoencoder is the decision-maker; Isolation Forest is computed and
    reported alongside but no longer gates the verdict on its own.

    Evaluated against the 12,000-row labeled dataset (data/combined_dataset.xlsx,
    10k normal / 2k attack): Autoencoder alone scores 97.5% precision / 99.4%
    recall / 99.5% accuracy (50 false positives). Isolation Forest alone is
    noisier -- 78.2% precision / 89.7% accuracy, ~5% false-positive rate that
    exactly matches its trained contamination=0.05 parameter. The previous
    OR-combination inherited that noise (521 false positives / 95.7% accuracy)
    for a recall gain of only 0.6% (2000/2000 vs 1988/2000) -- not a good trade
    for a system that also has L1/L2/L4/L5/ESC catching the obvious attacks.
    """
    sample = pd.DataFrame(
        [[glucose, dosage, hour, frequency]],
        columns=["glucose_level", "dosage", "hour_of_day", "command_frequency"],
    )

    if_pred = int(_if_model.predict(_if_scaler.transform(sample))[0])
    isolation_attack = if_pred == -1

    scaled_ae = _ae_scaler.transform(sample)
    reconstructed = _ae_model.predict(scaled_ae, verbose=0)
    ae_error = float(np.mean(np.square(scaled_ae - reconstructed)))
    autoencoder_attack = ae_error > _ae_threshold

    is_attack = autoencoder_attack
    reason = None
    if is_attack:
        reason = "Autoencoder flagged this command outside the normal traffic envelope"

    return is_attack, reason, {"if_result": if_pred, "ae_error": ae_error, "if_flagged_only": isolation_attack and not autoencoder_attack}


def check_digital_twin(
    glucose: float,
    dosage: float,
    frequency: int,
    hour: int,
    basal: float = 1.0,
    carbs: float = 10.0,
    correction: float = 1.0,
) -> Tuple[bool, Optional[str]]:
    """L6 — LSTM predicts the patient's next expected state; large divergence = attack."""
    predicted = _lstm_model.predict(_lstm_sequence, verbose=0)
    predicted = _lstm_scaler.inverse_transform(predicted)[0]

    glucose_error = abs(predicted[0] - glucose)
    dosage_error = abs(predicted[1] - dosage)
    freq_error = abs(predicted[5] - frequency)

    # dosage_error > 5 (the original threshold) sits below the historical
    # data's own legitimate bolus ceiling: nonzero doses in
    # patient_behavior_history.xlsx run mean=2.4U/std=1.8U up to a real max
    # of 7.4U, so any ordinary dose could already exceed a 5U *gap* whenever
    # the frozen baseline sequence happens to predict close to zero. 10
    # clears that observed ceiling with headroom while staying two orders of
    # magnitude below actual attack doses (50-200U).
    is_attack = glucose_error > 80 or dosage_error > 10 or freq_error > 10
    reason = None
    if is_attack:
        reason = (
            f"Digital twin expected glucose~{predicted[0]:.0f}mg/dL / dosage~{predicted[1]:.1f}U, "
            f"actual diverges by {glucose_error:.0f}/{dosage_error:.1f}"
        )
    return is_attack, reason
