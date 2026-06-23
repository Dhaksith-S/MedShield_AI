import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ============================
# CONFIGURATION
# ============================

DAYS = 365
INTERVAL_MINUTES = 15

np.random.seed(42)

# Total records
records_per_day = int(24 * 60 / INTERVAL_MINUTES)
total_records = DAYS * records_per_day

# ============================
# GENERATE TIMESTAMPS
# ============================

start_date = datetime(2025, 1, 1)

timestamps = [
    start_date + timedelta(minutes=i * INTERVAL_MINUTES)
    for i in range(total_records)
]

# ============================
# EVENT DAYS
# ============================

exercise_days = np.random.choice(
    range(DAYS),
    size=80,
    replace=False
)

illness_days = np.random.choice(
    range(DAYS),
    size=15,
    replace=False
)

high_carb_days = np.random.choice(
    range(DAYS),
    size=40,
    replace=False
)

# ============================
# DATA STORAGE
# ============================

data = []

# ============================
# SIMULATION LOOP
# ============================

for ts in timestamps:

    day_number = (ts - start_date).days

    hour = ts.hour

    # ------------------------
    # BASE GLUCOSE
    # ------------------------

    glucose = np.random.normal(167, 25)

    # Dawn phenomenon
    if 5 <= hour <= 8:
        glucose += np.random.normal(20, 10)

    # Night reduction
    if 0 <= hour <= 4:
        glucose -= np.random.normal(15, 5)

    # ------------------------
    # MEAL EFFECTS
    # ------------------------

    dosage = 0.0
    carbs = 0

    # Breakfast
    if hour == 8:

        carbs = np.random.randint(30, 51)

        dosage = carbs / 10

        glucose += np.random.normal(50, 15)

    # Lunch
    elif hour == 13:

        carbs = np.random.randint(40, 61)

        dosage = carbs / 14

        glucose += np.random.normal(45, 15)

    # Dinner
    elif hour == 19:

        carbs = np.random.randint(50, 81)

        dosage = carbs / 16

        glucose += np.random.normal(55, 15)

    # ------------------------
    # HIGH CARB DAY
    # ------------------------

    if day_number in high_carb_days:

        if np.random.rand() < 0.15:

            glucose += np.random.normal(80, 20)

    # ------------------------
    # EXERCISE DAY
    # ------------------------

    if day_number in exercise_days:

        if 17 <= hour <= 19:

            glucose -= np.random.normal(35, 10)

    # ------------------------
    # ILLNESS DAY
    # ------------------------

    if day_number in illness_days:

        glucose += np.random.normal(50, 20)

        dosage *= 1.15

    # ------------------------
    # INSULIN CORRECTION
    # ------------------------

    correction = 0

    if glucose > 180:

        correction = np.random.uniform(0.5, 2.0)

    dosage += correction

    # ------------------------
    # BASAL INSULIN
    # ------------------------

    if 1 <= hour <= 7:
        basal_rate = 1.07

    elif 12 <= hour <= 13:
        basal_rate = 0.78

    elif 18 <= hour <= 19:
        basal_rate = 0.84

    else:
        basal_rate = 0.77

    # ------------------------
    # COMMAND FREQUENCY
    # ------------------------

    command_frequency = np.random.randint(4, 12)

    # More commands when glucose abnormal

    if glucose > 220:
        command_frequency += np.random.randint(2, 6)

    # ------------------------
    # SAFETY
    # ------------------------

    glucose = max(40, glucose)

    # ------------------------
    # STORE RECORD
    # ------------------------

    data.append([
        ts,
        round(glucose, 2),
        round(dosage, 2),
        round(basal_rate, 2),
        carbs,
        correction,
        command_frequency,
        hour
    ])

# ============================
# DATAFRAME
# ============================

df = pd.DataFrame(data, columns=[
    "timestamp",
    "glucose_level",
    "dosage",
    "basal_rate",
    "carbs",
    "correction_bolus",
    "command_frequency",
    "hour_of_day"
])

# ============================
# SAVE TO EXCEL
# ============================

output_file = "patient_behavior_history.xlsx"

df.to_excel(output_file, index=False)

print("\nDataset Generated Successfully")
print("Rows:", len(df))
print("File:", output_file)