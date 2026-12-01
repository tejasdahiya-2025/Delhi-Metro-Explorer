import joblib
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

MODEL_PATH = "delhi_metro_crowd_model.pkl"
ART        = joblib.load(MODEL_PATH)
MODEL      = ART["model"]
ENCODERS   = ART["feature_encoders"]
TGT_ENC    = ART["target_encoder"]
FEATURES   = ART["features"]        # should be ["Station", "Line", "Day_Type", "Season", "Weather"]

print(f"[startup] FEATURES = {FEATURES}")
print(f"[startup] target classes = {TGT_ENC.classes_.tolist()}")

app = Flask(__name__, static_folder="frontend", static_url_path="")
CORS(app)

@app.route("/")
def index():
    return send_from_directory("frontend", "index.html")

@app.route("/options", methods=["GET"])
def options():
    return jsonify({
        "Station":     ENCODERS["Station"].classes_.tolist(),
        "Line":        ENCODERS["Line"].classes_.tolist(),
        "Day_Type":    ENCODERS["Day_Type"].classes_.tolist(),
        "Season":      ENCODERS["Season"].classes_.tolist(),
        "Weather":     ENCODERS["Weather"].classes_.tolist(),
        "ClassPriors": ART["class_priors"],
    })

@app.route("/predict", methods=["POST"])          # ← THIS is the 405 fix
def predict():
    payload = request.get_json(silent=True) or {}
    print(f"[predict] received keys = {list(payload.keys())}")

    missing = [f for f in FEATURES if f not in payload]
    if missing:
        return jsonify({
            "error":    f"Missing fields: {missing}",
            "expected": FEATURES,
            "received": list(payload.keys()),
        }), 400

    try:
        df = pd.DataFrame([{f: payload[f] for f in FEATURES}])
        for col, le in ENCODERS.items():
            df[col] = df[col].astype(str).map(
                lambda v: v if v in le.classes_ else le.classes_[0]
            )
            df[col] = le.transform(df[col])

        idx   = int(MODEL.predict(df)[0])
        proba = MODEL.predict_proba(df)[0].tolist()
        label = TGT_ENC.inverse_transform([idx])[0]

        return jsonify({
            "prediction":    label,
            "probabilities": dict(zip(TGT_ENC.classes_.tolist(), proba)),
        })
    except Exception as e:
        import traceback; traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)