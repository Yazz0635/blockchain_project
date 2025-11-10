from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import joblib
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

# --- Robust Path Fix ---
script_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(script_dir, "realistic_fraud_model.pkl")

try:
    model = joblib.load(model_path)
    print(f"✅ Model loaded successfully from: {model_path}")
except FileNotFoundError:
    print(f"❌ Error: Model not found at path: {model_path}")
    model = None
except Exception as e:
    print(f"❌ An error occurred loading the model: {e}")
    model = None

# --- THIS IS THE NEW PART ---
# This tells Flask to send your 'index.html' file
# when someone visits the main homepage.
@app.route('/')
def home():
    return render_template('index.html')


# --- THIS IS YOUR EXISTING API ---
@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({"error": "Model is not loaded."}), 500

    data = request.get_json()
    
    if 'value_ether' not in data or 'fee_ether' not in data:
        return jsonify({"error": "Missing required features."}), 400

    try:
        features = pd.DataFrame([{
            'value_ether': data['value_ether'],
            'fee_ether': data['fee_ether']
        }])

        prediction = model.predict(features)[0]
        proba = model.predict_proba(features)[0]
        confidence = proba[int(prediction)]

        return jsonify({
            'prediction': int(prediction),
            'confidence': float(confidence)
        })
    except Exception as e:
        print(f"Error during prediction: {e}")
        return jsonify({"error": "Prediction failed."}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)