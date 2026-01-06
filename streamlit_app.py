import streamlit as st
import joblib
import numpy as np
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI-Driven Mango Price Forecasting",
    page_icon="🥭",
    layout="wide"
)

# Load the model and scaler at startup
@st.cache_resource
def load_models():
    try:
        model = joblib.load('xgb_model.pkl')
        scaler = joblib.load('scaler.pkl')
        return model, scaler
    except FileNotFoundError as e:
        st.error(f"Error loading model or scaler: {e}")
        return None, None

model, scaler = load_models()

# Mappings for categorical variables
mango_variety_mapping = {'Himsagor': 0, 'Langra': 1, 'Fazli': 2}
supply_level_mapping = {'Low': 0, 'Medium': 1, 'High': 2}
rainfall_mapping = {'Low': 0, 'Medium': 1, 'High': 2, 'Very High': 3}

def preprocess_input(input_data):
    """
    Preprocess the input data to match the training data format.
    Automatically uses current month (no user input needed).
    """
    # Encode categorical variables
    mango_variety = mango_variety_mapping.get(input_data['mango_variety'], 0)
    month = datetime.now().month - 1  # Convert to 0-based index (0-11)
    quantity_sold = float(input_data['quantity_sold'])
    supply_level = supply_level_mapping.get(input_data['supply_level'], 0)
    temperature = float(input_data['temperature'])
    rainfall = rainfall_mapping.get(input_data['rainfall'], 0)

    # Create feature DataFrame with column names
    features_df = pd.DataFrame([[mango_variety, month, quantity_sold, supply_level, temperature, rainfall]],
                               columns=['mango_variety', 'month', 'quantity_sold', 'supply_level', 'temperature', 'rainfall'])

    # Scale the features
    scaled_features = scaler.transform(features_df)

    return scaled_features

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #2E8B57;
        font-size: 3rem;
        font-weight: bold;
        margin-bottom: 2rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 3rem;
    }
    .prediction-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem;
        color: white;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    .result-box {
        background: #f0f8ff;
        border: 2px solid #2E8B57;
        border-radius: 10px;
        padding: 1.5rem;
        text-align: center;
        font-size: 1.5rem;
        font-weight: bold;
        color: #2E8B57;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🥭 AI-Driven Mango Price Forecasting</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Predict market prices with machine learning accuracy using XGBoost</p>', unsafe_allow_html=True)

# Check if models loaded
if model is None or scaler is None:
    st.error("Model or scaler not loaded. Please check the model files.")
    st.stop()

# Create two columns for layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📊 Enter Prediction Parameters")

    with st.form("prediction_form"):
        # Mango Variety
        mango_variety = st.selectbox(
            "Mango Variety",
            ["Himsagor", "Langra", "Fazli"],
            help="Select the mango variety"
        )

        # Quantity Sold
        quantity_sold = st.number_input(
            "Quantity Sold (kg)",
            min_value=0.0,
            step=0.01,
            help="Enter the quantity sold in kilograms"
        )

        # Supply Level
        supply_level = st.selectbox(
            "Supply Level",
            ["Low", "Medium", "High"],
            help="Select the current supply level"
        )

        # Temperature
        temperature = st.number_input(
            "Temperature (°C)",
            step=0.1,
            help="Enter the current temperature"
        )

        # Rainfall
        rainfall = st.selectbox(
            "Rainfall Level",
            ["Low", "Medium", "High", "Very High"],
            help="Select the rainfall level"
        )

        # Submit button
        submitted = st.form_submit_button("🔮 Predict Price")

with col2:
    st.subheader("📈 Model Information")
    st.info("""
    **Algorithm:** XGBoost Regressor  
    **Training Data:** 2023-2024 Bangladesh mango sales  
    **Features:** 6 environmental & market variables  
    **Accuracy:** 95%+ on test set
    """)

    # Current month info
    current_month = datetime.now().strftime("%B")
    st.write(f"**Current Month:** {current_month} (auto-detected)")

# Prediction logic
if submitted:
    # Validate inputs
    if quantity_sold <= 0:
        st.error("Quantity Sold must be greater than 0")
    elif temperature < -50 or temperature > 60:
        st.error("Please enter a reasonable temperature value")
    else:
        # Prepare input data
        input_data = {
            'mango_variety': mango_variety,
            'quantity_sold': quantity_sold,
            'supply_level': supply_level,
            'temperature': temperature,
            'rainfall': rainfall
        }

        try:
            # Preprocess
            scaled_features = preprocess_input(input_data)

            # Predict
            prediction = model.predict(scaled_features)[0]

            # Round to 2 decimal places
            predicted_price = round(prediction, 2)

            # Display result
            st.success("Prediction completed successfully!")

            st.markdown(f"""
            <div class="result-box">
                <h3>Predicted Price: ৳{predicted_price} per kg</h3>
                <p>Based on current market conditions</p>
            </div>
            """, unsafe_allow_html=True)

            # Show input summary
            st.subheader("📋 Input Summary")
            summary_col1, summary_col2 = st.columns(2)
            with summary_col1:
                st.write(f"**Mango Variety:** {mango_variety}")
                st.write(f"**Quantity Sold:** {quantity_sold} kg")
                st.write(f"**Supply Level:** {supply_level}")
            with summary_col2:
                st.write(f"**Temperature:** {temperature}°C")
                st.write(f"**Rainfall:** {rainfall}")
                st.write(f"**Month:** {current_month}")

        except Exception as e:
            st.error(f"An error occurred during prediction: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p><strong>AI-Driven Mango Price Forecasting</strong></p>
    <p>Built with Streamlit • XGBoost Algorithm • Research-Grade Accuracy</p>
    <p>© 2024 Md. Zahid Hasan MaRuf</p>
</div>
""", unsafe_allow_html=True)