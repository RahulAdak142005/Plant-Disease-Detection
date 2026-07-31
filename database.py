import sqlite3
import sqlite3
import os
DATABASE = "disease.db"
print("DATABASE PATH:", os.path.abspath(DATABASE))
def create_database():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            crop TEXT,
            disease TEXT,
            confidence REAL,
            soil TEXT,
            fertilizer TEXT,
            temperature TEXT,
            humidity TEXT,
            rainfall TEXT,
            treatment TEXT
        )
    """)
    conn.commit()
    conn.close()
def create_user_table():
    import sqlite3
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            profile_image TEXT DEFAULT 'default.png',
            is_admin INTEGER DEFAULT 0
        )
    """)
    from werkzeug.security import generate_password_hash
    cursor.execute(
        "SELECT * FROM users WHERE email=?",
        ("admin@gmail.com",)
    )
    admin = cursor.fetchone()
    if admin is None:
        cursor.execute("""
        INSERT INTO users (name, email, password, is_admin)
        VALUES (?, ?, ?, ?)
        """, (
            "Admin",
            "admin@gmail.com",
            generate_password_hash("admin123"),
            1
        ))
    conn.commit()
    conn.close()
def save_prediction(
    user_id,
    crop,
    disease,
    confidence,
    soil,
    fertilizer,
    temperature,
    humidity,
    rainfall,
    treatment
):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO predictions
    (user_id,crop,disease,confidence,soil,fertilizer,temperature,humidity,rainfall,treatment)
    VALUES(?,?,?,?,?,?,?,?,?,?)
    """,
    (
    user_id,
    crop,
    disease,
    confidence,
    soil,
    fertilizer,
    temperature,
    humidity,
    rainfall,
    treatment
    ))
    conn.commit()
    conn.close()

def get_predictions(user_id):
    conn=sqlite3.connect(DATABASE)
    cursor=conn.cursor()
    cursor.execute("""
        SELECT *
        FROM predictions
        WHERE user_id=?
        ORDER BY id DESC
        """,(user_id,)
    )
    rows=cursor.fetchall()
    conn.close()
    return rows

def get_all_users():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

def get_all_predictions():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM predictions ORDER BY id DESC")
    predictions = cursor.fetchall()
    conn.close()
    return predictions

def delete_prediction(prediction_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM predictions WHERE id=?",
        (prediction_id,)
    )
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM predictions WHERE user_id=?",
        (user_id,)
    )
    cursor.execute(
        "DELETE FROM users WHERE id=?",
        (user_id,)
    )
    conn.commit()
    conn.close()

def search_users(keyword):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT *
        FROM users
        WHERE name LIKE ?
        OR email LIKE ?
    """,
    (
        "%" + keyword + "%",
        "%" + keyword + "%"
    ))
    users = cursor.fetchall()
    conn.close()
    return users

def search_predictions(keyword):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT *
        FROM predictions
        WHERE crop LIKE ?
        OR disease LIKE ?
    """,
    (
        "%" + keyword + "%",
        "%" + keyword + "%"
    ))
    predictions = cursor.fetchall()
    conn.close()
    return predictions

def get_user_predictions(user_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT *
        FROM predictions
        WHERE user_id=?
        ORDER BY id DESC
    """,(user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_user(user_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE id=?",
        (user_id,)
    )
    user = cursor.fetchone()
    conn.close()
    return user

def update_user(user_id, name):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE users
        SET name=?
        WHERE id=?
        """,
        (name, user_id)
    )
    conn.commit()
    conn.close()