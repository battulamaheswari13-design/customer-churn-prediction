from flask import Blueprint, render_template, current_app, Response
from database.db import get_db
from utils.helpers import login_required
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
import joblib


reports = Blueprint("reports", __name__)


@reports.route("/reports")
@login_required
def index():
    db = get_db(current_app)
    rows = db.execute("SELECT * FROM customers").fetchall()
    history = db.execute("SELECT * FROM prediction_history ORDER BY id DESC LIMIT 100").fetchall()
    db.close()
    metrics = {}
    best_model = "Unavailable"
    try:
        artifact = joblib.load(current_app.config["MODEL_PATH"])
        metrics = artifact["metrics"]
        best_model = artifact["best_model"]
    except (FileNotFoundError, OSError):
        pass
    return render_template("reports.html", customers=rows, history=history,
                           metrics=metrics, best_model=best_model)


@reports.route("/reports/pdf")
@login_required
def pdf():
    db = get_db(current_app)
    rows = db.execute("SELECT * FROM customers").fetchall()
    db.close()
    output = io.BytesIO()
    pdf = canvas.Canvas(output, pagesize=letter)
    pdf.setTitle("Customer Churn Analysis Report")
    pdf.drawString(50, 750, "Customer Churn Analysis Report")
    y = 720
    for row in rows[:35]:
        pdf.drawString(50, y, f"{row['customer_id']} | {row['contract']} | Churn: {row['churn']}")
        y -= 18
        if y < 50:
            pdf.showPage()
            y = 750
    pdf.save()
    return Response(output.getvalue(), mimetype="application/pdf",
                    headers={"Content-Disposition": "attachment; filename=churn_report.pdf"})
