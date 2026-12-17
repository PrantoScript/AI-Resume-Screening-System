"""Creates sample/sample_resume.pdf so you can demo the app without your own resume.
Run:  pip install reportlab   then   python sample/make_sample_pdf.py
(The PDF is already included - you only need this script if you want to regenerate it.)"""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os

lines = [
 ("Rahim Ahmed", 18), ("Python Developer | Dhaka, Bangladesh", 11), ("", 8),
 ("SUMMARY", 12),
 ("Final year undergraduate with hands-on experience building web applications and REST API services", 10),
 ("using Python, Django and Flask. Comfortable with SQL databases, Git and Linux. Good communication skills.", 10), ("", 8),
 ("SKILLS", 12),
 ("Python, Django, Flask, SQL, MySQL, PostgreSQL, HTML, CSS, JavaScript, Bootstrap, Git, GitHub, Linux,", 10),
 ("Pandas, NumPy, Scikit-learn, Machine Learning, Data Structures, Algorithms, OOP, Agile, Problem Solving", 10), ("", 8),
 ("PROJECTS", 12),
 ("Online Bookstore - Django web application with PostgreSQL database, user cart and REST API.", 10),
 ("Student Result System - Flask application with MySQL and Bootstrap dashboard.", 10),
 ("House Price Prediction - regression model built with Pandas and Scikit-learn.", 10), ("", 8),
 ("EXPERIENCE", 12),
 ("Intern, Software Developer - developed backend features, wrote unit tests, used Git for version control", 10),
 ("and worked in an Agile team. Fixed bugs and improved database queries.", 10), ("", 8),
 ("EDUCATION", 12),
 ("B.Sc. in Computer Science and Engineering, 2022 - 2026", 10),
]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_resume.pdf")
c = canvas.Canvas(out, pagesize=A4); y = 800
for text, size in lines:
    c.setFont("Helvetica-Bold" if size >= 12 else "Helvetica", size); c.drawString(50, y, text); y -= size + 8
c.save(); print("created", out)
