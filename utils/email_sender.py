import smtplib
from email.message import EmailMessage
import os

def send_email(receiver_email, pdf_path):
    sender_email = "rahuladak1709@gmail.com"
    sender_password = "vdzetdgjtvrqbfcs"
    msg = EmailMessage()
    msg["Subject"] = "Plant Disease Detection Report"
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.set_content(
        "Your plant disease detection report is attached.\n\nThank you for using AgriAI."
    )
    with open(pdf_path, "rb") as file:
        data = file.read()
    msg.add_attachment(
        data,
        maintype="application",
        subtype="pdf",
        filename=os.path.basename(pdf_path)
    )
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, sender_password)
        smtp.send_message(msg)