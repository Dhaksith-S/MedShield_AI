import tkinter as tk
from tkinter import messagebox

def analyze():

    glucose = float(glucose_entry.get())
    dosage = float(dosage_entry.get())
    hour = int(hour_entry.get())
    freq = int(freq_entry.get())

    # SAMPLE LOGIC ONLY
    isolation_attack = (
        glucose > 250 or
        dosage > 20 or
        freq > 40
    )

    autoencoder_attack = (
        glucose > 280 or
        dosage > 25 or
        freq > 50
    )

    if isolation_attack:
        isolation_label.config(
            text="🚨 ATTACK",
            fg="red"
        )
    else:
        isolation_label.config(
            text="✅ NORMAL",
            fg="green"
        )

    if autoencoder_attack:
        autoencoder_label.config(
            text="🚨 ATTACK",
            fg="red"
        )
    else:
        autoencoder_label.config(
            text="✅ NORMAL",
            fg="green"
        )

    if isolation_attack or autoencoder_attack:
        final_label.config(
            text="🔴 SECURITY ALERT",
            fg="red"
        )
    else:
        final_label.config(
            text="🟢 SYSTEM SECURE",
            fg="green"
        )

root = tk.Tk()
root.title("MedShield AI Demo")
root.geometry("500x500")

title = tk.Label(
    root,
    text="MedShield AI",
    font=("Arial",20,"bold")
)
title.pack(pady=10)

tk.Label(root,text="Glucose Level").pack()
glucose_entry = tk.Entry(root)
glucose_entry.pack()

tk.Label(root,text="Dosage").pack()
dosage_entry = tk.Entry(root)
dosage_entry.pack()

tk.Label(root,text="Hour Of Day").pack()
hour_entry = tk.Entry(root)
hour_entry.pack()

tk.Label(root,text="Command Frequency").pack()
freq_entry = tk.Entry(root)
freq_entry.pack()

tk.Button(
    root,
    text="Analyze",
    command=analyze
).pack(pady=15)

tk.Label(
    root,
    text="Isolation Forest",
    font=("Arial",12,"bold")
).pack()

isolation_label = tk.Label(
    root,
    text="-",
    font=("Arial",14)
)
isolation_label.pack()

tk.Label(
    root,
    text="Autoencoder",
    font=("Arial",12,"bold")
).pack()

autoencoder_label = tk.Label(
    root,
    text="-",
    font=("Arial",14)
)
autoencoder_label.pack()

tk.Label(
    root,
    text="Final Decision",
    font=("Arial",12,"bold")
).pack()

final_label = tk.Label(
    root,
    text="-",
    font=("Arial",16,"bold")
)
final_label.pack(pady=10)

root.mainloop()