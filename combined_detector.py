import numpy as np
import pandas as pd
import joblib

from tensorflow.keras.models import load_model

# ==========================================
# IMPORT L5 BEHAVIOR DETECTOR
# ==========================================

from behavior_detector import detect_behavior


# ==========================================
# LOAD L3 MODELS
# ==========================================

if_model = joblib.load(
    "models/isolation_forest.pkl"
)

if_scaler = joblib.load(
    "models/scaler.pkl"
)

# ==========================================
# LOAD L4 MODELS
# ==========================================

ae_model = load_model(
    "models/autoencoder_model.keras"
)

ae_scaler = joblib.load(
    "models/autoencoder_scaler.pkl"
)

ae_threshold = joblib.load(
    "models/autoencoder_threshold.pkl"
)


# ==========================================
# MAIN DETECTOR
# ==========================================

def detect_attack(
    glucose,
    dosage,
    hour,
    frequency,
    basal=1,
    carbs=10,
    correction=1
):

    sample = pd.DataFrame(
        [[
            glucose,
            dosage,
            hour,
            frequency
        ]],
        columns=[
            "glucose_level",
            "dosage",
            "hour_of_day",
            "command_frequency"
        ]
    )

    # ======================================
    # L3 - ISOLATION FOREST
    # ======================================

    scaled_if = if_scaler.transform(sample)

    if_pred = if_model.predict(
        scaled_if
    )[0]

    isolation_attack = (
        if_pred == -1
    )

    # ======================================
    # L4 - AUTOENCODER
    # ======================================

    scaled_ae = ae_scaler.transform(sample)

    reconstructed = ae_model.predict(
        scaled_ae,
        verbose=0
    )

    error = np.mean(
        np.square(
            scaled_ae - reconstructed
        )
    )

    autoencoder_attack = (
        error > ae_threshold
    )

    # ======================================
    # L5 - LSTM BEHAVIOR ENGINE
    # ======================================

    behavior_result = detect_behavior(
        glucose,
        dosage,
        basal,
        carbs,
        correction,
        frequency,
        hour
    )

    behavior_attack = (
        behavior_result["attack"]
    )

    # ======================================
    # FINAL DECISION
    # ======================================

    attack = (
        isolation_attack
        or
        autoencoder_attack
        or
        behavior_attack
    )

    # ======================================
    # RETURN
    # ======================================

    return {

        "attack": attack,

        "if_result": int(if_pred),

        "ae_error": float(error),

        "behavior_attack":
            behavior_attack,

        "glucose_error":
            float(
                behavior_result["glucose_error"]
            ),

        "dosage_error":
            float(
                behavior_result["dosage_error"]
            ),

        "freq_error":
            float(
                behavior_result["freq_error"]
            )
    }