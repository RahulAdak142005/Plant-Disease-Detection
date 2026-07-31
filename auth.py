import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
DATABASE = "disease.db"
def register_user(username, email, password):
    hashed_password = generate_password_hash(password)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users(name, email, password)
        VALUES (?, ?, ?)
    """, (username, email, hashed_password))
    conn.commit()
    conn.close()

def login_user(email, password):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM users
        WHERE email=?
    """, (email,))
    user = cursor.fetchone()
    conn.close()
    if user and check_password_hash(user[3], password):
        return user
    return None

def update_password(email, password):
    hashed_password = generate_password_hash(password)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users
        SET password=?
        WHERE email=?
    """, (hashed_password, email))
    conn.commit()
    conn.close()