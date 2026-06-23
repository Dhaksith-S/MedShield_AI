import numpy as np
import pandas as pd
import joblib

from tensorflow.keras.models import load_model

# Load saved model and files
model = load_model("models/autoencoder_model.keras")
scaler = joblib.load("models/autoencoder_scaler.pkl")
threshold = joblib.load("models/autoencoder_threshold.pkl")
print("Threshold:", threshold)

print("\n===== Autoencoder Detector =====")

while True:

    try:
        # User Input
        glucose = float(input("Glucose Level: "))
        dosage = float(input("Dosage: "))
        hour = int(input("Hour Of Day (0-23): "))
        command = int(input("Command Frequency: "))

        # Validation
        if not (0 <= hour <= 23):
            print("❌ Hour must be between 0 and 23")
            continue

        if glucose < 0 or dosage < 0 or command < 0:
            print("❌ Values cannot be negative")
            continue

        # Create DataFrame with feature names
        sample = pd.DataFrame(
            [[glucose, dosage, hour, command]],
            columns=[
                "glucose_level",
                "dosage",
                "hour_of_day",
                "command_frequency"
            ]
        )

        # Scale input
        sample_scaled = scaler.transform(sample)

        # Autoencoder reconstruction
        reconstructed = model.predict(sample_scaled, verbose=0)

        # Reconstruction error
        error = np.mean(
            np.square(sample_scaled - reconstructed)
        )

        print(f"\nReconstruction Error: {error:.10f}")

        # Decision
        if error > threshold:
            print("🚨 ATTACK DETECTED")
        else:
            print("✅ NORMAL TRAFFIC")

        # Continue?
        choice = input("\nTest another sample? (y/n): ").lower()

        if choice != "y":
            break

    except ValueError:
        print("❌ Please enter valid numeric values.")

print("\nMedShield Autoencoder Stopped")