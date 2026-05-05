from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import os

def create_sample_pdf():
    os.makedirs("data/docs", exist_ok=True)
    c = canvas.Canvas("data/docs/sample_inventory_policy.pdf", pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, "Retail Operations: Inventory & Restocking Policy")
    
    c.setFont("Helvetica", 12)
    text = [
        "1. Safety Stock Calculation:",
        "Safety stock for seasonal demand is calculated as: (Maximum Daily Usage x Maximum Lead Time)",
        "- (Average Daily Usage x Average Lead Time).",
        "",
        "2. Reorder Point Formula:",
        "The standard reorder point formula is: Lead Time Demand + Safety Stock.",
        "Always round up to the nearest whole unit.",
        "",
        "3. Out of Stock (OOS) Procedure:",
        "If a high-velocity item goes out of stock, immediately notify the Regional Supply Manager",
        "and initiate an expedited transfer from the nearest distribution center."
    ]
    
    y = 700
    for line in text:
        c.drawString(100, y, line)
        y -= 20
        
    c.save()

if __name__ == "__main__":
    create_sample_pdf()
    print("Sample PDF generated at data/docs/sample_inventory_policy.pdf")
