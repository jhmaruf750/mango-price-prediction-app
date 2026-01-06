from flask import Flask, render_template, request, jsonify
import joblib
import numpy as np
from datetime import datetime

app = Flask(__name__)

# Load the model and scaler at startup
try:
    model = joblib.load('xgb_model.pkl')
    scaler = joblib.load('scaler.pkl')
    print("Model and scaler loaded successfully.")
except FileNotFoundError as e:
    print(f"Error loading model or scaler: {e}")
    model = None
    scaler = None

# Mappings for categorical variables
mango_variety_mapping = {'Himsagor': 0, 'Langra': 1, 'Fazli': 2}
supply_level_mapping = {'Low': 0, 'Medium': 1, 'High': 2}
rainfall_mapping = {'Low': 0, 'Medium': 1, 'High': 2, 'Very High': 3}
month_mapping = {i: i-1 for i in range(1, 13)}  # 1->0, 2->1, ..., 12->11

def preprocess_input(input_data):
    """
    Preprocess the input data to match the training data format.
    Automatically uses current month (no user input needed).

    input_data: dict with keys: 'mango_variety', 'quantity_sold', 'supply_level', 'temperature', 'rainfall'
    """
    # Encode categorical variables
    mango_variety = mango_variety_mapping.get(input_data['mango_variety'], 0)
    month = datetime.now().month - 1  # Convert to 0-based index (0-11)
    quantity_sold = float(input_data['quantity_sold'])
    supply_level = supply_level_mapping.get(input_data['supply_level'], 0)
    temperature = float(input_data['temperature'])
    rainfall = rainfall_mapping.get(input_data['rainfall'], 0)

    # Create feature array (6 features: mango_variety, month, quantity_sold, supply_level, temperature, rainfall)
    features = np.array([[mango_variety, month, quantity_sold, supply_level, temperature, rainfall]])

    # Scale the features
    scaled_features = scaler.transform(features)

    return scaled_features

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if model is None or scaler is None:
        return jsonify({'error': 'Model or scaler not loaded'}), 500

    try:
        # Get form data
        data = {
            'mango_variety': request.form['mango_variety'],
            'quantity_sold': request.form['quantity_sold'],
            'supply_level': request.form['supply_level'],
            'temperature': request.form['temperature'],
            'rainfall': request.form['rainfall']
        }

        # Validate inputs
        if not all(data.values()):
            return jsonify({'error': 'All fields are required'}), 400

        # Validate numeric inputs
        try:
            float(data['quantity_sold'])
            float(data['temperature'])
        except ValueError:
            return jsonify({'error': 'Quantity Sold and Temperature must be numeric'}), 400

        # Preprocess
        scaled_features = preprocess_input(data)

        # Predict
        prediction = model.predict(scaled_features)[0]

        # Round to 2 decimal places
        predicted_price = round(prediction, 2)

        # Return result
        return render_template('index.html', predicted_price=predicted_price, input_data=data, show_result=True)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)