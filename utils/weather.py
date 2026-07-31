import requests
# ============================================
# OpenWeatherMap API Key
# ============================================
API_KEY = "b2eb624dd5ac5005219dfc582123a931"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
# ============================================
# Get Weather
# ============================================
def get_weather(city):
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }
    try:
        response = requests.get(BASE_URL, params=params)
        data = response.json()
        if response.status_code != 200:
            return {
                "temperature": "N/A",
                "humidity": "N/A",
                "rainfall": "N/A",
                "wind_speed": "N/A",
                "condition": "Unknown"
            }
        temperature = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        condition = data["weather"][0]["description"].title()
        rainfall = "0"
        if "rain" in data:
            rainfall = data["rain"].get("1h", 0)
        return {
            "temperature": f"{temperature} °C",
            "humidity": f"{humidity} %",
            "rainfall": f"{rainfall} mm",
            "wind_speed": f"{wind_speed} m/s",
            "condition": condition
        }
    except Exception:
        return {
            "temperature": "N/A",
            "humidity": "N/A",
            "rainfall": "N/A",
            "wind_speed": "N/A",
            "condition": "Unknown"
        }