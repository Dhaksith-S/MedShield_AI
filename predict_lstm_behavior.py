import pandas as pd
import numpy as np
import joblib

from tensorflow.keras.models import load_model

print("\n===== MedShield AI L5 =====")
print("Loading Behavior Engine...\n")

# =====================================================
# LOAD MODEL
# =====================================================

model = load_model(
    "models/patient_behavior_lstm.keras"
)

scaler = joblib.load(
    "models/lstm_scaler.pkl"
)

# =====================================================
# LOAD PATIENT HISTORY
# =====================================================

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

# =====================================================
# LAST 20 RECORDS
# =====================================================

sequence = scaled_data[-20:]
sequence = np.expand_dims(sequence, axis=0)

# =====================================================
# PREDICT NEXT BEHAVIOR
# =====================================================

predicted = model.predict(sequence, verbose=0)

predicted = scaler.inverse_transform(predicted)
predicted = predicted[0]

print("Expected Patient Behavior")
print("-----------------------------------")
print(f"Glucose Level      : {predicted[0]:.2f}")
print(f"Dosage             : {predicted[1]:.2f}")
print(f"Basal Rate         : {predicted[2]:.2f}")
print(f"Carbs              : {predicted[3]:.2f}")
print(f"Correction Bolus   : {predicted[4]:.2f}")
print(f"Command Frequency  : {predicted[5]:.2f}")
print(f"Hour Of Day        : {predicted[6]:.2f}")

# =====================================================
# USER INPUT
# =====================================================

print("\nEnter Current Patient Values")

glucose = float(input("Glucose Level: "))
dosage = float(input("Dosage: "))
basal = float(input("Basal Rate: "))
carbs = float(input("Carbs: "))
correction = float(input("Correction Bolus: "))
freq = float(input("Command Frequency: "))
hour = float(input("Hour Of Day: "))

# =====================================================
# FEATURE ERRORS
# =====================================================

glucose_error = abs(predicted[0] - glucose)
dosage_error = abs(predicted[1] - dosage)
freq_error = abs(predicted[5] - freq)

print("\n===== ERROR ANALYSIS =====")
print(f"Glucose Error   : {glucose_error:.2f}")
print(f"Dosage Error    : {dosage_error:.2f}")
print(f"Frequency Error : {freq_error:.2f}")

# =====================================================
# L5 DECISION LOGIC
# =====================================================

behavior_attack = False

if glucose_error > 80:
    behavior_attack = True

if dosage_error > 5:
    behavior_attack = True

if freq_error > 10:
    behavior_attack = True

# =====================================================
# RESULT
# =====================================================

print("\n===== L5 RESULT =====")

if behavior_attack:

    print("🚨 PATIENT BEHAVIOR ANOMALY DETECTED")

else:

    print("✅ NORMAL PATIENT BEHAVIOR")

print("\n===== END =====")