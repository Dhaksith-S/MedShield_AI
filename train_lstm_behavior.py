import pandas as pd
import numpy as np
import joblib

from sklearn.preprocessing import MinMaxScaler

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.callbacks import EarlyStopping

print("Loading patient behavior dataset...")

# ====================================================
# LOAD DATASET
# ====================================================

df = pd.read_excel("patient_behavior_history.xlsx")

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

# ====================================================
# NORMALIZE
# ====================================================

scaler = MinMaxScaler()

scaled_data = scaler.fit_transform(data)

joblib.dump(
    scaler,
    "models/lstm_scaler.pkl"
)

print("Scaler saved.")

# ====================================================
# CREATE SEQUENCES
# ====================================================

sequence_length = 20

X = []
y = []

for i in range(len(scaled_data) - sequence_length):

    X.append(
        scaled_data[i:i + sequence_length]
    )

    y.append(
        scaled_data[i + sequence_length]
    )

X = np.array(X)
y = np.array(y)

print("X Shape:", X.shape)
print("y Shape:", y.shape)

# ====================================================
# BUILD LSTM
# ====================================================

model = Sequential()

model.add(
    LSTM(
        64,
        input_shape=(sequence_length, X.shape[2]),
        return_sequences=False
    )
)

model.add(Dense(32, activation="relu"))

model.add(Dense(X.shape[2]))

model.compile(
    optimizer="adam",
    loss="mse"
)

print(model.summary())

# ====================================================
# TRAIN
# ====================================================

early_stop = EarlyStopping(
    monitor="loss",
    patience=5,
    restore_best_weights=True
)

history = model.fit(
    X,
    y,
    epochs=30,
    batch_size=64,
    callbacks=[early_stop],
    verbose=1
)

# ====================================================
# SAVE MODEL
# ====================================================

model.save(
    "models/patient_behavior_lstm.keras"
)

print("\nLSTM MODEL SAVED")
print("models/patient_behavior_lstm.keras")