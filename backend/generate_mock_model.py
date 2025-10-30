# generate_mock_model.py
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "model")
os.makedirs(OUT_DIR, exist_ok=True)

# synthetic dataset
n = 5000
rng = np.random.RandomState(42)
data = pd.DataFrame({
    "voltage": rng.normal(230, 5, n),
    "current": rng.normal(2, 0.8, n),
    "temperature": rng.normal(40, 8, n),
    "vibration": np.abs(rng.normal(0.5, 0.4, n)),
    "uptime_hours": rng.exponential(100, n),
    "error_count_last_24h": rng.poisson(0.5, n),
})
score = (data["temperature"]/100.0) + (data["vibration"]/2.0) + (data["error_count_last_24h"]/3.0)
prob = 1 / (1 + np.exp(-5*(score - 0.6)))
data["failure_within_24h"] = (rng.rand(n) < prob).astype(int)

features = ["voltage","current","temperature","vibration","uptime_hours","error_count_last_24h"]
X = data[features]
y = data["failure_within_24h"]

scaler = StandardScaler().fit(X)
Xs = scaler.transform(X)

X_train, X_test, y_train, y_test = train_test_split(Xs, y, test_size=0.2, shuffle=False, random_state=42)

clf = RandomForestClassifier(n_estimators=200, random_state=42)
clf.fit(X_train, y_train)

joblib.dump(clf, os.path.join(OUT_DIR, "classifier.pkl"))
joblib.dump(scaler, os.path.join(OUT_DIR, "scaler.pkl"))

print("Saved classifier.pkl and scaler.pkl to", OUT_DIR)
