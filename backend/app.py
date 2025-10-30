# backend/app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import os
from dotenv import load_dotenv
import traceback
import logging
import pandas as pd

load_dotenv()
LLM_KEY = os.getenv("LLM_KEY")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("vitalguard-backend")

# Model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
PIPE_PATH = os.path.join(MODEL_DIR, "vitalguard_pipeline.joblib")
CLASSIFIER_PATH = os.path.join(MODEL_DIR, "classifier.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
# optional separated artifacts (kept if present)
CLASSIFIER_ONLY_PATH = os.path.join(MODEL_DIR, "classifier_only.pkl")
PREPROCESSOR_ONLY_PATH = os.path.join(MODEL_DIR, "preprocessor_only.pkl")

# Feature contract - must match training names (case sensitive)
FEATURE_ORDER = ['voltage','current','temperature','vibration','uptime_hours','error_count_last_24h']

# runtime state
model = None
scaler = None
preprocessor = None
model_type = None
model_path_loaded = None

def try_load_pipeline():
    global model, preprocessor, model_type, model_path_loaded
    if os.path.exists(PIPE_PATH):
        try:
            logger.info(f"Loading pipeline from {PIPE_PATH}")
            model = joblib.load(PIPE_PATH)
            model_type = "pipeline"
            model_path_loaded = PIPE_PATH
            # pipeline contains preprocessor internally (named_steps['pre']) optionally
            return True
        except Exception as e:
            logger.warning(f"Failed to load pipeline at {PIPE_PATH}: {e}")
            traceback.print_exc()
    return False

def try_load_old_pair():
    global model, scaler, model_type, model_path_loaded
    if os.path.exists(CLASSIFIER_PATH) and os.path.exists(SCALER_PATH):
        try:
            logger.info(f"Loading classifier from {CLASSIFIER_PATH} and scaler from {SCALER_PATH}")
            scaler = joblib.load(SCALER_PATH)
            model = joblib.load(CLASSIFIER_PATH)
            model_type = "old_pair"
            model_path_loaded = CLASSIFIER_PATH
            return True
        except Exception as e:
            logger.warning(f"Failed to load old pair: {e}")
            traceback.print_exc()
    return False

def try_load_separated():
    """
    If present, load preprocessor_only + classifier_only as an alternative option.
    """
    global model, preprocessor, model_type, model_path_loaded
    if os.path.exists(PREPROCESSOR_ONLY_PATH) and os.path.exists(CLASSIFIER_ONLY_PATH):
        try:
            logger.info(f"Loading preprocessor from {PREPROCESSOR_ONLY_PATH} and classifier from {CLASSIFIER_ONLY_PATH}")
            preprocessor = joblib.load(PREPROCESSOR_ONLY_PATH)
            model = joblib.load(CLASSIFIER_ONLY_PATH)
            model_type = "separated"
            model_path_loaded = CLASSIFIER_ONLY_PATH
            return True
        except Exception as e:
            logger.warning(f"Failed to load separated artifacts: {e}")
            traceback.print_exc()
    return False

# Attempt loads in order of preference
loaded = try_load_pipeline() or try_load_separated() or try_load_old_pair()
if not loaded:
    logger.warning("No valid model artifact loaded. The backend will run in mock mode.")
else:
    logger.info(f"Model loaded. Type={model_type}, path={model_path_loaded}")

def validate_features(payload):
    """Return list of missing feature keys from payload."""
    missing = [f for f in FEATURE_ORDER if f not in payload]
    return missing

def predict_from_payload(payload):
    """
    Build feature vector in fixed order, apply scaling/preprocessing depending on model type,
    and compute probability. Falls back to a safe mock scoring if no model is loaded.
    """
    try:
        # Ensure order & numeric conversion
        features = [float(payload.get(k, 0.0)) for k in FEATURE_ORDER]
    except Exception as e:
        logger.warning(f"Invalid feature in payload: {e}")
        features = [0.0] * len(FEATURE_ORDER)

    prob = 0.0

    if model is not None:
        try:
            if model_type == "pipeline":
                # pipeline expects a DataFrame with the same column names
                X = pd.DataFrame([dict(zip(FEATURE_ORDER, features))])
                prob = float(model.predict_proba(X)[0][1])
            elif model_type == "separated":
                # preprocessor + classifier
                X = pd.DataFrame([dict(zip(FEATURE_ORDER, features))])
                X_pre = preprocessor.transform(X)
                if hasattr(model, "predict_proba"):
                    prob = float(model.predict_proba(X_pre)[0][1])
                else:
                    prob = float(model.predict(X_pre)[0])
            else:
                # old_pair: assumes scaler expects numeric array in FEATURE_ORDER order
                X_num = np.array([features])
                try:
                    X_scaled = scaler.transform(X_num)
                except Exception as e:
                    logger.warning(f"Scaler transform failed: {e}; using raw features")
                    X_scaled = X_num
                if hasattr(model, "predict_proba"):
                    prob = float(model.predict_proba(X_scaled)[0][1])
                else:
                    prob = float(model.predict(X_scaled)[0])
        except Exception as e:
            logger.warning(f"Model prediction failed: {e}")
            traceback.print_exc()
            # fallback mock scoring
            prob = min(1.0, max(0.0, (features[2] / 100.0 + features[3] / 10.0) / 2.0))
    else:
        # mock scoring when no model loaded
        prob = min(1.0, max(0.0, (features[2] / 100.0 + features[3] / 10.0) / 2.0))

    risk = "High" if prob > 0.70 else ("Medium" if prob > 0.40 else "Low")
    return {"prob": round(prob, 4), "risk": risk, "features": dict(zip(FEATURE_ORDER, features))}

@app.route("/", methods=["GET"])
def root():
    return jsonify({"message": "VitalGuard backend is running. Use /predict or /health endpoints."}), 200

@app.route("/health", methods=["GET"])
def health():
    """Health endpoint for quick checks and monitoring."""
    return jsonify({
        "status": "ok" if model is not None else "no_model",
        "model_loaded": bool(model),
        "model_type": model_type,
        "model_path": model_path_loaded,
        "scaler_loaded": bool(scaler),
        "preprocessor_loaded": bool(preprocessor)
    }), 200

@app.route("/predict", methods=["POST"])
def predict():
    payload = request.json or {}
    # Validate payload features early to give a helpful error
    missing = validate_features(payload)
    if missing:
        return jsonify({"error": "Missing features", "missing": missing}), 400
    result = predict_from_payload(payload)
    return jsonify(result), 200

@app.route("/explain", methods=["POST"])
def explain():
    body = request.json or {}
    telemetry = body.get("telemetry", {})
    prediction = body.get("prediction", {})
    # Build safe prompt for LLM
    prompt = (f"You are a biomedical equipment maintenance assistant. Prioritize patient safety. "
              f"Telemetry: {telemetry}. Prediction: {prediction}. Provide: 1) one-sentence summary, "
              "2) safe next steps (non-invasive first), 3) technician checks, 4) logs to collect.")
    # TODO: call LLM provider (OpenAI / Gemini) here using LLM_KEY
    llm_text = ("[LLM MOCK] Device shows elevated temperature and vibration. Suggest inspect motor assembly, "
                "check cooling vents, record runtime logs, and escalate to human technician if critical.")
    return jsonify({"explanation": llm_text, "prompt_used": prompt}), 200

@app.route("/simulate_fix", methods=["POST"])
def simulate_fix():
    body = request.json or {}
    # Return safe simulation of commands (do not execute anything)
    simulated = {
        "simulated_fix": "Check cooling fan, clean vents, schedule technician check; DO NOT power off critical devices via API.",
        "note": "Simulation only — no action executed."
    }
    return jsonify(simulated), 200

if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    logger.info(f"Starting VitalGuard backend on port {port} (debug mode). Model type={model_type}, model_path={model_path_loaded}")
    app.run(host="0.0.0.0", port=port, debug=True)
