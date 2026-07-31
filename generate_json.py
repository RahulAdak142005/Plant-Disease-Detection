import json
CLASS_NAMES = [
    'Apple___Apple_scab',
    'Apple___Black_rot',
    'Apple___Cedar_apple_rust',
    'Apple___healthy',
    'Blueberry___healthy',
    'Cherry_(including_sour)___Powdery_mildew',
    'Cherry_(including_sour)___healthy',
    'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
    'Corn_(maize)___Common_rust_',
    'Corn_(maize)___Northern_Leaf_Blight',
    'Corn_(maize)___healthy',
    'Grape___Black_rot',
    'Grape___Esca_(Black_Measles)',
    'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
    'Grape___healthy',
    'Orange___Haunglongbing_(Citrus_greening)',
    'Peach___Bacterial_spot',
    'Peach___healthy',
    'Pepper,_bell___Bacterial_spot',
    'Pepper,_bell___healthy',
    'Potato___Early_blight',
    'Potato___Late_blight',
    'Potato___healthy',
    'Raspberry___healthy',
    'Soybean___healthy',
    'Squash___Powdery_mildew',
    'Strawberry___Leaf_scorch',
    'Strawberry___healthy',
    'Tomato___Bacterial_spot',
    'Tomato___Early_blight',
    'Tomato___Late_blight',
    'Tomato___Leaf_Mold',
    'Tomato___Septoria_leaf_spot',
    'Tomato___Spider_mites Two-spotted_spider_mite',
    'Tomato___Target_Spot',
    'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
    'Tomato___Tomato_mosaic_virus',
    'Tomato___healthy'
]
recommendations = {}
for disease in CLASS_NAMES:
    crop = disease.split("___")[0]
    if "healthy" in disease.lower():
        recommendations[disease] = {
            "fertilizer": "Balanced NPK",
            "soil": "Loamy Soil",
            "cause": "Healthy plant. No disease detected.",
            "weather": "Suitable growing conditions.",
            "prevention": [
                "Water regularly",
                "Maintain field hygiene",
                "Apply balanced fertilizer",
                "Monitor the crop regularly"
            ],
            "treatment": "No treatment required."
        }
    else:
        recommendations[disease] = {
            "fertilizer": "Recommended fertilizer for " + crop,
            "soil": "Loamy Soil",
            "cause": "Disease detected on the crop.",
            "weather": "High humidity and unsuitable weather may favor disease development.",
            "prevention": [
                "Remove infected leaves.",
                "Improve air circulation.",
                "Avoid overwatering.",
                "Use certified seeds.",
                "Monitor plants regularly."
            ],
            "treatment": "Apply the recommended fungicide or pesticide according to agricultural guidelines."
        }
with open(
    "recommendation/disease_data.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        recommendations,
        file,
        indent=4,
        ensure_ascii=False
    )
print("disease_data.json created successfully.")