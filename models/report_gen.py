from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def generate_cam_pdf(data, filename="Credit_Memo.pdf"):
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, f"CREDIT APPRAISAL MEMO: {data['company']}")
    
    c.setFont("Helvetica", 12)
    c.drawString(100, 720, f"Final Credit Score: {data['score']}/100")
    c.drawString(100, 700, f"Recommendation: {data['recommendation']}")
    
    c.drawString(100, 670, "Risk Analysis:")
    c.drawString(120, 650, f"- Financial Risk: {data['fin_risk']}")
    c.drawString(120, 630, f"- Promoter Integrity: {data['promoter_risk']}")
    
    c.save()
    return filename