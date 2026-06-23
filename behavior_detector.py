import pandas as pd
import numpy as np
import joblib

from tensorflow.keras.models import load_model


model = load_model(
    "models/patient_behavior_lstm.keras"
)

scaler = joblib.load(
    "models/lstm_scaler.pkl"
)


def detect_behavior(
    glucose,
    dosage,
    basal,
    carbs,
    correction,
    freq,
    hour
):

    df = pd.read_excel(
        "patient_behavior_history.xlsx"
    )

    features = [
        "glucose_level",
        "dosage",
        "basal_rate",
        "carbs",
        "correction_bolus",
        "command_frequency",
        "hour_of_day"
    ]

    data = df[features].values

    scaled_data = scaler.transform(data)

    sequence = scaled_data[-20:]
    sequence = np.expand_dims(
        sequence,
        axis=0
    )

    predicted = model.predict(
        sequence,
        verbose=0
    )

    predicted = scaler.inverse_transform(
        predicted
    )

    predicted = predicted[0]

    glucose_error = abs(
        predicted[0] - glucose
    )

    dosage_error = abs(
        predicted[1] - dosage
    )

    freq_error = abs(
        predicted[5] - freq
    )

    behavior_attack = False

    if glucose_error > 80:
        behavior_attack = True

    if dosage_error > 5:
        behavior_attack = True

    if freq_error > 10:
        behavior_attack = True

    return {
        "attack": behavior_attack,
        "glucose_error": glucose_error,
        "dosage_error": dosage_error,
        "freq_error": freq_error
    }