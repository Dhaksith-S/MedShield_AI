import tkinter as tk
from datetime import datetime
from combined_detector import detect_attack

import numpy as np
import joblib

from tensorflow.keras.models import load_model

# =====================================================
# LOAD ML MODELS
# =====================================================

if_model = joblib.load("models/isolation_forest.pkl")
if_scaler = joblib.load("models/scaler.pkl")

ae_model = load_model("models/autoencoder_model.keras")
ae_scaler = joblib.load("models/autoencoder_scaler.pkl")
ae_threshold = joblib.load("models/autoencoder_threshold.pkl")


# =====================================================
# CLOCK
# =====================================================

def update_time():
    current_time = datetime.now().strftime("%H:%M:%S")
    time_label.config(text=current_time)
    root.after(1000, update_time)


# =====================================================
# ANALYZE
# =====================================================

def analyze():

    try:

        glucose = float(glucose_entry.get())
        dosage = float(dosage_entry.get())
        hour = int(hour_entry.get())
        freq = int(freq_entry.get())

        result = detect_attack(
            glucose=glucose,
            dosage=dosage,
            hour=hour,
            frequency=freq,
            basal=1,
            carbs=10,
            correction=1
        )

        isolation_attack = (
            result["if_result"] == -1
        )

        autoencoder_attack = (
            result["ae_error"] > ae_threshold
        )

        behavior_attack = (
            result["behavior_attack"]
        )

        error_label.config(
            text=f"AE Error: {result['ae_error']:.6f}"
        )

        if isolation_attack:

            isolation_result.config(
                text="🚨 ATTACK",
                bg="#ff4d4d"
            )

        else:

            isolation_result.config(
                text="✅ NORMAL",
                bg="#4CAF50"
            )

        if autoencoder_attack:

            autoencoder_result.config(
                text="🚨 ATTACK",
                bg="#ff4d4d"
            )

        else:

            autoencoder_result.config(
                text="✅ NORMAL",
                bg="#4CAF50"
            )

        if behavior_attack:

            behavior_result.config(
                text="🚨 ATTACK",
                bg="#ff4d4d"
            )

        else:

            behavior_result.config(
                text="✅ NORMAL",
                bg="#4CAF50"
            )

        if result["attack"]:

            final_status.config(
                text="🔴 COMMAND BLOCKED",
                bg="#b30000"
            )

            connection_label.config(
                text="Connection: Protected",
                fg="red"
            )

        else:

            final_status.config(
                text="🟢 COMMAND ALLOWED",
                bg="#006400"
            )

            connection_label.config(
                text="Connection: Secure",
                fg="green"
            )

    except ValueError:

        print("Invalid input values")

    except Exception as e:

        print("Error:", e)




# =====================================================
# MAIN WINDOW
# =====================================================

root = tk.Tk()
root.title("MedShield AI")
root.geometry("950x700")
root.configure(bg="#101820")

# =====================================================
# HEADER
# =====================================================

title = tk.Label(
    root,
    text="🛡️ MedShield AI",
    font=("Arial", 24, "bold"),
    fg="cyan",
    bg="#101820"
)
title.pack(pady=5)

subtitle = tk.Label(
    root,
    text="Medical Device Security Monitor",
    font=("Arial", 12),
    fg="white",
    bg="#101820"
)
subtitle.pack()

time_label = tk.Label(
    root,
    font=("Arial", 14, "bold"),
    fg="yellow",
    bg="#101820"
)
time_label.pack(pady=5)

# =====================================================
# INPUT FRAME
# =====================================================

input_frame = tk.LabelFrame(
    root,
    text="Pump Data",
    fg="white",
    bg="#101820",
    font=("Arial", 12, "bold")
)

input_frame.pack(
    pady=10,
    padx=10,
    fill="x"
)

# Glucose

tk.Label(
    input_frame,
    text="Glucose Level",
    fg="white",
    bg="#101820"
).grid(row=0, column=0, padx=10, pady=5)

glucose_entry = tk.Entry(input_frame)
glucose_entry.grid(row=0, column=1)

# Dosage

tk.Label(
    input_frame,
    text="Dosage",
    fg="white",
    bg="#101820"
).grid(row=1, column=0, padx=10, pady=5)

dosage_entry = tk.Entry(input_frame)
dosage_entry.grid(row=1, column=1)

# Hour

tk.Label(
    input_frame,
    text="Hour Of Day",
    fg="white",
    bg="#101820"
).grid(row=2, column=0, padx=10, pady=5)

hour_entry = tk.Entry(input_frame)
hour_entry.grid(row=2, column=1)

# Frequency

tk.Label(
    input_frame,
    text="Command Frequency",
    fg="white",
    bg="#101820"
).grid(row=3, column=0, padx=10, pady=5)

freq_entry = tk.Entry(input_frame)
freq_entry.grid(row=3, column=1)

# Button

analyze_btn = tk.Button(
    input_frame,
    text="ANALYZE",
    command=analyze,
    bg="cyan",
    font=("Arial", 12, "bold")
)

analyze_btn.grid(
    row=4,
    column=0,
    columnspan=2,
    pady=10
)

# =====================================================
# AI RESULTS
# =====================================================

result_frame = tk.Frame(
    root,
    bg="#101820"
)

result_frame.pack(pady=15)

isolation_result = tk.Label(
    result_frame,
    text="Isolation Forest",
    width=25,
    height=3,
    bg="gray",
    fg="white",
    font=("Arial", 12, "bold")
)

isolation_result.grid(
    row=0,
    column=0,
    padx=20
)

autoencoder_result = tk.Label(
    result_frame,
    text="Autoencoder",
    width=25,
    height=3,
    bg="gray",
    fg="white",
    font=("Arial", 12, "bold")
)

autoencoder_result.grid(
    row=0,
    column=1,
    padx=20
)
behavior_result = tk.Label(
result_frame,
text="Behavior Engine",
width=25,
height=3,
bg="gray",
fg="white",
font=("Arial", 12, "bold")
)

behavior_result.grid(
row=0,
column=2,
padx=20
)


# =====================================================
# ERROR DISPLAY
# =====================================================

error_label = tk.Label(
    root,
    text="Reconstruction Error: --",
    fg="cyan",
    bg="#101820",
    font=("Arial", 11, "bold")
)

error_label.pack(pady=10)

# =====================================================
# FINAL STATUS
# =====================================================

final_status = tk.Label(
    root,
    text="Awaiting Analysis",
    width=40,
    height=4,
    bg="gray",
    fg="white",
    font=("Arial", 14, "bold")
)

final_status.pack(pady=20)

# =====================================================
# PUMP STATUS
# =====================================================

pump_frame = tk.LabelFrame(
    root,
    text="Pump Status",
    fg="white",
    bg="#101820",
    font=("Arial", 12, "bold")
)

pump_frame.pack(
    fill="x",
    padx=10
)

tk.Label(
    pump_frame,
    text="Reservoir : 180 Units",
    fg="white",
    bg="#101820"
).pack(anchor="w")

tk.Label(
    pump_frame,
    text="Battery : 92%",
    fg="white",
    bg="#101820"
).pack(anchor="w")

connection_label = tk.Label(
    pump_frame,
    text="Connection: Secure",
    fg="green",
    bg="#101820"
)

connection_label.pack(anchor="w")

# =====================================================
# START
# =====================================================

update_time()

root.mainloop()