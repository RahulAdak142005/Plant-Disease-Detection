import os
import random
import sqlite3
import numpy as np
import tensorflow as tf
from PIL import Image
from flask import Flask, render_template, request, redirect, send_file, session, send_from_directory
from werkzeug.utils import secure_filename
from utils.weather import get_weather
from utils.soil_predict import predict_fertilizer
from recommendation.recommendation_engine import get_recommendation
from database import create_database, get_user_predictions
from database import save_prediction
from database import get_predictions
from collections import Counter
from database import create_user_table
from recommendation.recommendation_engine import get_recommendation
from utils.severity import get_severity
from utils.pdf_generator import generate_pdf
from utils.email_sender import send_email
from auth import register_user,login_user,update_password
from email_utils import send_otp
from database import get_all_users
from database import get_all_predictions
from database import delete_prediction
from database import delete_user
from database import search_users
from database import search_predictions
from database import get_user
from database import update_user
from werkzeug.utils import secure_filename
from database import get_user_predictions
from openpyxl import Workbook

# ===============================
# Flask Configuration
# ===============================
app = Flask(__name__)
app.config["PROFILE_FOLDER"] = "static/profile"
app.secret_key = "plant_ai_secret_key"
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

create_database()
create_user_table()

# ===============================
# Load CNN Model
# ===============================
MODEL_PATH = "trained_model.h5"
model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

# ===============================
# Disease Classes
# ===============================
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

# ===============================
# Image Preprocessing
# ===============================
IMG_SIZE = 128
def preprocess_image(image_path):
    image = Image.open(image_path)
    image = image.convert("RGB")
    image = image.resize((IMG_SIZE, IMG_SIZE))
    image = np.array(image)
    image = image.astype(np.float32)
    image = image / 255.0
    image = np.expand_dims(image, axis=0)
    return image

# ===============================
# Predict Disease
# ===============================
def predict_disease(image_path):
    image = preprocess_image(image_path)
    prediction = model.predict(image)
    class_index = np.argmax(prediction)
    confidence = float(np.max(prediction)) * 100
    disease = CLASS_NAMES[class_index]
    crop = disease.split("___")[0]
    disease_name = disease.split("___")[1]
    return crop, disease_name, confidence

# ===============================
# Home Page
# ===============================
@app.route("/")
def home():
    return render_template("index.html")

# ==========================================
# Predict Route
# ==========================================
@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return "No Image Uploaded"
    image = request.files["image"]
    if image.filename == "":
        return "No Image Selected"
    filename = secure_filename(image.filename)
    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )
    image.save(filepath)
    soil_type = request.form.get("soil")
    # -------------------------
    # CNN Prediction
    # -------------------------
    crop, disease, confidence = predict_disease(filepath)

    # -------------------------
    # Weather Information
    # (Temporary Values)
    # -------------------------
    city = request.form.get("city")
    email = request.form.get("email")
    weather = get_weather(city)

    # -------------------------
    # Soil Recommendation
    # -------------------------
    full_disease = crop + "___" + disease
    recommendation = get_recommendation(full_disease)
    fertilizer = recommendation["fertilizer"]
    severity = get_severity(str(confidence))
    # Check if user is logged in
    if "user_id" not in session:
        return redirect("/login")
    save_prediction(
        session["user_id"],
        crop,
        disease,
        confidence,
        soil_type,
        recommendation["fertilizer"],
        weather["temperature"],
        weather["humidity"],
        weather["rainfall"],
        recommendation["treatment"]
    )
    report_data = {
        "crop": crop,
        "disease": disease,
        "confidence": round(confidence, 2),
        "soil": soil_type,
        "fertilizer": fertilizer,
        "temperature": weather["temperature"],
        "humidity": weather["humidity"],
        "rainfall": weather["rainfall"],
        "treatment": recommendation["treatment"],
        "prevention": recommendation["prevention"]
    }
    pdf_file = generate_pdf(
        report_data,
        filename.replace(".", "_") + ".pdf"
    )
    send_email(email, pdf_file)
    # -------------------------
    # Disease Recommendation
    # -------------------------
    return render_template(
        "result.html",
        image=filename,
        crop=crop,
        disease=disease,
        confidence=round(confidence, 2),
        soil=soil_type,
        fertilizer=fertilizer,
        weather=weather,
        recommendation=recommendation,
        severity=severity,
        pdf_file=pdf_file
    )
@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect("/login")
    predictions = get_user_predictions(session["user_id"])
    return render_template(
        "history.html",
        predictions=predictions
    )

@app.route("/search-predictions")
def search_predictions_route():
    if "user_id" not in session:
        return redirect("/login")
    keyword = request.args.get("keyword", "")
    predictions = get_user_predictions(session["user_id"])
    if keyword != "":
        predictions = [
            row for row in predictions
            if keyword.lower() in row[3].lower()
            or keyword.lower() in row[4].lower()
        ]
    return render_template(
        "dashboard.html",
        predictions=predictions,
        total_predictions=len(predictions),
        healthy=sum(
            1 for row in predictions
            if "healthy" in row[4].lower()
        ),
        diseased=sum(
            1 for row in predictions
            if "healthy" not in row[4].lower()
        ),
        labels=[],
        values=[]
    )

@app.route("/filter-date")
def filter_date():
    selected_date = request.args.get("date")
    conn = sqlite3.connect("disease.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT *
        FROM predictions
        WHERE DATE(date) = DATE(?)
        ORDER BY id DESC
    """, (selected_date,))
    predictions = cursor.fetchall()
    # Other dashboard values
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = cursor.fetchone()[0]
    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
        WHERE LOWER(disease) LIKE '%healthy%'
    """)
    healthy_count = cursor.fetchone()[0]
    diseased_count = total_predictions - healthy_count
    cursor.execute("""
        SELECT disease, COUNT(*)
        FROM predictions
        GROUP BY disease
        ORDER BY COUNT(*) DESC
    """)
    disease_stats = cursor.fetchall()
    conn.close()
    return render_template(
        "dashboard.html",
        total_users=total_users,
        total_predictions=total_predictions,
        healthy_count=healthy_count,
        diseased_count=diseased_count,
        disease_stats=disease_stats,
        predictions=predictions,
        selected_date=selected_date
    )

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")
    user_id = session.get("user_id")
    predictions = get_user_predictions(user_id)
    total_predictions = len(predictions)
    healthy = 0
    diseased = 0
    disease_list = []
    for row in predictions:
        disease = row[4]
        disease_list.append(disease)
        if "healthy" in disease.lower():
            healthy += 1
        else:
            diseased += 1
    counter = Counter(disease_list)
    labels = list(counter.keys())
    values = list(counter.values())
    return render_template(
        "dashboard.html",
        total_predictions=total_predictions,
        healthy=healthy,
        diseased=diseased,
        predictions=predictions[:5],
        labels=labels,
        values=values
    )

# ==========================================
# About Page
# ==========================================
@app.route("/about")
def about():
    return render_template("about.html")

# ==========================================
# Contact
# ==========================================
@app.route("/contact")
def contact():
    return render_template("contact.html")

# ==========================================
# Error Pages
# ==========================================
@app.errorhandler(404)
def not_found(error):
    return "<h2>404 - Page Not Found</h2>",404

@app.errorhandler(500)
def server_error(error):
    return "<h2>500 - Internal Server Error</h2>",500

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        register_user(
            request.form["username"],
            request.form["email"],
            request.form["password"]
        )
        return redirect("/login")
    return render_template("register.html")

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        user=login_user(
            request.form["email"],
            request.form["password"]
        )
        if user:
            session["user"]=user[1]
            session["user_id"] = user[0]
            session["is_admin"] = user[5]
            return redirect("/")
    return render_template("login.html")

@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(
        "reports",
        filename,
        as_attachment=True
    )

@app.route("/forgot-password",methods=["GET","POST"])
def forgot_password():
    if request.method=="POST":
        email=request.form["email"]
        otp=random.randint(100000,999999)
        session["otp"]=otp
        session["reset_email"]=email
        send_otp(email,otp)
        return redirect("/reset-password")
    return render_template("forgot_password.html")

@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        entered_otp = request.form["otp"]
        new_password = request.form["password"]
        if int(entered_otp) == session.get("otp"):
            update_password(
                session.get("reset_email"),
                new_password
            )
            session.pop("otp", None)
            session.pop("reset_email", None)
            return redirect("/login")
        return "Invalid OTP"
    return render_template("reset_password.html")

@app.route("/admin")
def admin():
    if "user_id" not in session:
        return redirect("/login")
    user = get_user(session["user_id"])
    if user is None or user[5] != 1:
        return "Access Denied"
    users = get_all_users()
    predictions = get_all_predictions()
    return render_template(
        "admin.html",
        users=users,
        predictions=predictions,
        total_users=len(users),
        total_predictions=len(predictions)
    )

@app.route("/delete_prediction/<int:id>")
def remove_prediction(id):
    delete_prediction(id)
    return redirect("/admin")

@app.route("/delete_user/<int:id>")
def remove_user(id):
    delete_user(id)
    return redirect("/admin")

@app.route("/prediction-search")
def prediction_search():
    keyword = request.args.get("keyword")
    predictions = search_predictions(keyword)
    users = get_all_users()
    return render_template(
        "admin.html",
        users=users,
        predictions=predictions,
        total_users=len(users),
        total_predictions=len(predictions)
    )

@app.route("/export-excel")
def export_excel():
    if "user_id" not in session:
        return redirect("/login")
    predictions = get_user_predictions(session["user_id"])
    wb = Workbook()
    ws = wb.active
    ws.title = "Predictions"
    ws.append([
        "Date",
        "Crop",
        "Disease",
        "Confidence",
        "Soil",
        "Fertilizer",
        "Temperature",
        "Humidity",
        "Rainfall",
        "Treatment"
    ])
    for row in predictions:
        ws.append([
            row[2],
            row[3],
            row[4],
            row[5],
            row[6],
            row[7],
            row[8],
            row[9],
            row[10],
            row[11]
        ])
    filename = "prediction_history.xlsx"
    wb.save(filename)
    return send_file(
        filename,
        as_attachment=True
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect("/login")
    user = get_user(session["user_id"])
    return render_template(
        "profile.html",
        user=user
    )

@app.route("/update-profile", methods=["POST"])
def update_profile():
    if "user_id" not in session:
        return redirect("/login")
    user_id = session["user_id"]
    image = request.files.get("profile_image")
    if image and image.filename != "":
        filename = secure_filename(image.filename)
        image.save(
            os.path.join(
                app.config["PROFILE_FOLDER"],
                filename
            )
        )
        conn = sqlite3.connect("disease.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE users
            SET profile_image=?
            WHERE id=?
            """,
            (filename, user_id)
        )
        conn.commit()
        conn.close()
    return redirect("/profile")

@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():
    answer = ""
    if request.method == "POST":
        question = request.form["question"].lower()
        if "blight" in question:
            answer = "Use Mancozeb or Copper Oxychloride. Avoid overhead irrigation."
        elif "powdery" in question:
            answer = "Apply Sulfur fungicide and improve air circulation."
        elif "fertilizer" in question:
            answer = "Use NPK fertilizer according to your crop requirements."
        elif "rice" in question:
            answer = "Rice grows well in clay or loamy soil with adequate irrigation."
        else:
            answer = "Sorry, I don't have information about that yet."
    return render_template(
        "chatbot.html",
        answer=answer
    )

# ==========================================
# Run Flask
# ==========================================
if __name__ == "__main__":
    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )
