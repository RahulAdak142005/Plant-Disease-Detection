def get_severity(confidence):
    """
    Determine disease severity from prediction confidence.
    """
    if confidence >= 90:
        return {
            "level": "High",
            "color": "red",
            "message": "Disease is highly likely. Immediate treatment is recommended."
        }
    elif confidence >= 75:
        return {
            "level": "Medium",
            "color": "orange",
            "message": "Disease is likely. Monitor the plant and start treatment."
        }
    else:
        return {
            "level": "Low",
            "color": "green",
            "message": "Prediction confidence is low. Verify with another image."
        }