
import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"

model = joblib.load(MODEL_DIR / "random_forest_model.pkl")
config = joblib.load(MODEL_DIR / "model_config.pkl")

FEATURE_COLUMNS = config["feature_columns"]
THRESHOLD = config["threshold"]


def predict_intrusion(input_data):
    """
    Predict whether network traffic is BENIGN or ATTACK.
    input_data must contain all 78 model features.
    """

    traffic = pd.DataFrame(input_data)

    traffic = traffic[FEATURE_COLUMNS]

    probabilities = model.predict_proba(traffic)[:, 1]

    predictions = (probabilities >= THRESHOLD).astype(int)

    results = pd.DataFrame({
        "Attack_Probability": probabilities,
        "Prediction": [
            "ATTACK" if value == 1 else "BENIGN"
            for value in predictions
        ]
    })

    return results
