import json
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(BASE_DIR, "disease_data.json")
with open(JSON_FILE, "r", encoding="utf-8") as file:
    recommendations = json.load(file)
def get_recommendation(disease):
    return recommendations.get(
        disease,
        {
            "fertilizer": "General NPK",
            "soil": "Loamy Soil",
            "cause": "Information not available.",
            "weather": "Suitable weather unknown.",
            "prevention": [
                "Monitor crop regularly.",
                "Maintain field hygiene."
            ],
            "treatment": "Consult an agricultural expert."
        }
    )