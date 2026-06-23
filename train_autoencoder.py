import pandas as pd
import numpy as np
import joblib

from sklearn.preprocessing import StandardScaler

from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense
from tensorflow.keras.callbacks import EarlyStopping

print("Loading dataset...")

# Load data
df = pd.read_excel("data/combined_dataset.xlsx")

# Features
features = [
    "glucose_level",
    "dosage",
    "hour_of_day",
    "command_frequency"
]

# Train ONLY on normal traffic
normal_data = df[df["label"] == 0]

X_train = normal_data[features]

print("Normal Samples:", len(X_train))

# Scale data
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_train)

# Save scaler
joblib.dump(
    scaler,
    "models/autoencoder_scaler.pkl"
)

# --------------------------
# Autoencoder Architecture
# --------------------------

input_dim = X_scaled.shape[1]

input_layer = Input(shape=(input_dim,))

# Encoder
encoded = Dense(
    16,
    activation="relu"
)(input_layer)

encoded = Dense(
    8,
    activation="relu"
)(encoded)

encoded = Dense(
    4,
    activation="relu"
)(encoded)

# Decoder
decoded = Dense(
    8,
    activation="relu"
)(encoded)

decoded = Dense(
    16,
    activation="relu"
)(decoded)

output_layer = Dense(
    input_dim,
    activation="linear"
)(decoded)

autoencoder = Model(
    inputs=input_layer,
    outputs=output_layer
)

autoencoder.compile(
    optimizer="adam",
    loss="mse"
)

autoencoder.summary()

early_stop = EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
)

history = autoencoder.fit(
    X_scaled,
    X_scaled,
    epochs=50,
    batch_size=32,
    validation_split=0.2,
    callbacks=[early_stop],
    verbose=1
)

# Save model
autoencoder.save(
    "models/autoencoder_model.keras"
)

# --------------------------
# Calculate threshold
# --------------------------

reconstructed = autoencoder.predict(
    X_scaled
)

mse = np.mean(
    np.square(X_scaled - reconstructed),
    axis=1
)

threshold = np.percentile(
    mse,
    99.5
)

joblib.dump(
    threshold,
    "models/autoencoder_threshold.pkl"
)

print("\nTraining Complete")
print("Threshold:", threshold)