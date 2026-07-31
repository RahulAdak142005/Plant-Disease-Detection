import smtplib
from email.mime.text import MIMEText
# Your Gmail address
EMAIL = "rahuladak1709@gmail.com"
# Your Gmail App Password
APP_PASSWORD = "vdzetdgjtvrqbfcs"
def send_otp(receiver_email, otp):
    subject = "Plant AI - Password Reset OTP"
    body = f"""
Hello,
Your OTP for resetting your password is:
{otp}
This OTP is valid for only one password reset request.
Do not share this OTP with anyone.
Regards,
Plant Disease Detection AI
"""
    message = MIMEText(body)
    message["Subject"] = subject
    message["From"] = EMAIL
    message["To"] = receiver_email
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(EMAIL, APP_PASSWORD)
        server.send_message(message)
    print("OTP sent successfully!")