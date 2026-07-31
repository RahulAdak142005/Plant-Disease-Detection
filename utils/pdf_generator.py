from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph
import os
def generate_pdf(data, filename):
    os.makedirs("reports", exist_ok=True)
    pdf_path = os.path.join("reports", filename)
    doc = SimpleDocTemplate(pdf_path)
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph("<b>Plant Disease Detection Report</b>", styles["Title"]))
    story.append(Paragraph(f"<b>Crop :</b> {data['crop']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Disease :</b> {data['disease']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Confidence :</b> {data['confidence']}%", styles["Normal"]))
    story.append(Paragraph(f"<b>Soil :</b> {data['soil']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Fertilizer :</b> {data['fertilizer']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Temperature :</b> {data['temperature']}°C", styles["Normal"]))
    story.append(Paragraph(f"<b>Humidity :</b> {data['humidity']}%", styles["Normal"]))
    story.append(Paragraph(f"<b>Rainfall :</b> {data['rainfall']} mm", styles["Normal"]))
    story.append(Paragraph("<br/><b>Treatment</b>", styles["Heading2"]))
    story.append(Paragraph(data["treatment"], styles["Normal"]))
    story.append(Paragraph("<br/><b>Prevention</b>", styles["Heading2"]))
    for item in data["prevention"]:
        story.append(Paragraph("• " + item, styles["Normal"]))
    doc.build(story)
    return pdf_path