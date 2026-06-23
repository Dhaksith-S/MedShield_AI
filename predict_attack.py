import pandas as pd
import joblib

print("Loading trained model...")

# Load model and scaler
model = joblib.load("models/isolation_forest.pkl")
scaler = joblib.load("models/scaler.pkl")

print("MedShield AI Ready")

while True:
    print("\n----- Enter Pump Data -----")

    glucose_level = float(input("Glucose Level: "))
    dosage = float(input("Dosage: "))
    hour_of_day = int(input("Hour of Day (0-23): "))
    command_frequency = int(input("Command Frequency: "))

    sample = pd.DataFrame(
        [[glucose_level, dosage, hour_of_day, command_frequency]],
        columns=[
            "glucose_level",
            "dosage",
            "hour_of_day",
            "command_frequency"
        ]
    )      

    sample_scaled = scaler.transform(sample)

    prediction = model.predict(sample_scaled)

    if prediction[0] == 1:
        print("\n✅ NORMAL TRAFFIC")
    else:
        print("\n🚨 ATTACK DETECTED")

    again = input("\nTest another sample? (y/n): ")

    if again.lower() != "y":
        break

print("\nMedShield AI Stopped")