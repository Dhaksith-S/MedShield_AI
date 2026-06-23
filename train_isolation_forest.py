import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import os

print("Loading dataset...")

# Load dataset
df = pd.read_excel("data/combined_dataset.xlsx")

print("Dataset shape:", df.shape)

# Features used by the model
features = [
    "glucose_level",
    "dosage",
    "hour_of_day",
    "command_frequency"
]

# Train ONLY on normal traffic
normal_data = df[df["label"] == 0]

X_train = normal_data[features]

print("Normal samples:", len(X_train))

# Scale data
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_train)

# Train Isolation Forest
model = IsolationForest(
    contamination=0.05,
    random_state=42
)

model.fit(X_scaled)

# Save model
os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/isolation_forest.pkl")
joblib.dump(scaler, "models/scaler.pkl")

print("\nModel saved successfully!")
print("models/isolation_forest.pkl")
print("models/scaler.pkl")