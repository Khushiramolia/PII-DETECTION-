import os
import json
import pandas as pd
from docx import Document
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas

# create test_files folder if it doesn't exist
os.makedirs("test_files", exist_ok=True)

# ------------------------
# TXT FILE
# ------------------------
with open("test_files/sample.txt", "w") as f:
    f.write("Name: John Doe\nEmail: john@email.com\nPhone: 9876543210")

# ------------------------
# CSV FILE
# ------------------------
data = {
    "Name": ["Alice Smith", "Bob Patel"],
    "Email": ["alice@email.com", "bob@email.com"],
    "Phone": ["9876543211", "9876543212"]
}

df = pd.DataFrame(data)
df.to_csv("test_files/sample.csv", index=False)

# ------------------------
# JSON FILE
# ------------------------
json_data = {
    "name": "Rahul Sharma",
    "email": "rahul@email.com",
    "phone": "9876543213"
}

with open("test_files/sample.json", "w") as f:
    json.dump(json_data, f, indent=4)

# ------------------------
# SQL FILE
# ------------------------
sql_content = """
CREATE TABLE users (
id INT,
name VARCHAR(100),
email VARCHAR(100)
);

INSERT INTO users VALUES (1,'Amit','amit@email.com');
INSERT INTO users VALUES (2,'Neha','neha@email.com');
"""

with open("test_files/sample.sql", "w") as f:
    f.write(sql_content)

# ------------------------
# DOCX FILE
# ------------------------
doc = Document()
doc.add_paragraph("Name: Priya Patel")
doc.add_paragraph("Email: priya@email.com")
doc.add_paragraph("Phone: 9876543214")

doc.save("test_files/sample.docx")

# ------------------------
# IMAGE FILE
# ------------------------
img = Image.new("RGB", (500, 200), color=(255, 255, 255))
draw = ImageDraw.Draw(img)

draw.text((10, 50), "Name: Sneha\nEmail: sneha@email.com\nPhone: 9876543216", fill=(0, 0, 0))

img.save("test_files/sample.png")

# ------------------------
# PDF FILE
# ------------------------
pdf_path = "test_files/sample.pdf"

c = canvas.Canvas(pdf_path)

c.drawString(100, 750, "Name: Raj Mehta")
c.drawString(100, 730, "Email: raj@email.com")
c.drawString(100, 710, "Phone: 9876543215")

c.save()

print("All sample test files generated successfully!")