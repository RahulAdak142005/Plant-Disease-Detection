import joblib
import numpy as np

# Load Model
soil_model = joblib.load("static/models/soil_model.pkl")
soil_encoder = joblib.load("static/models/soil_encoder.pkl")
crop_encoder = joblib.load("static/models/crop_encoder.pkl")
fertilizer_encoder = joblib.load(
    "static/models/fertilizer_encoder.pkl"
)

# Predict Fertilizer
def predict_fertilizer(
    temperature,
    humidity,
    soil_type,
    crop_type
):
    try:
        soil = soil_encoder.transform([soil_type])[0]
        crop = crop_encoder.transform([crop_type])[0]
    except Exception:
        return "Unknown"
    features = np.array([[
            temperature,
            humidity,
            soil,
            crop
    ]])
    prediction = soil_model.predict(features)
    fertilizer = fertilizer_encoder.inverse_transform(prediction)
    return fertilizer[0]