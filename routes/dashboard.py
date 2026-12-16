from flask import Blueprint, render_template
from database.db import get_db
from utils.helpers import login_required
from flask import current_app


dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/dashboard")
@login_required
def index():
    db = get_db(current_app)
    rows = db.execute("SELECT * FROM customers").fetchall()
    db.close()
    total = len(rows)
    churned = sum(row["churn"] == "Yes" for row in rows)
    active = total - churned
    churn_rate = round(churned / total * 100, 1) if total else 0
    high_risk = sum(row["contract"] == "Month-to-month" and row["tenure"] < 12 for row in rows)
    average_ltv = round(sum(row["total_charges"] for row in rows) / total, 2) if total else 0
    contract_counts = {}
    for row in rows:
        contract_counts.setdefault(row["contract"], {"total": 0, "churned": 0})
        contract_counts[row["contract"]]["total"] += 1
        contract_counts[row["contract"]]["churned"] += row["churn"] == "Yes"
    return render_template(
        "dashboard.html",
        metrics={"total": total, "active": active, "churned": churned,
                 "churn_rate": churn_rate, "high_risk": high_risk, "average_ltv": average_ltv},
        contract_counts=contract_counts,
        churn_distribution={"Yes": churned, "No": active},
    )


@dashboard.route("/analytics")
@login_required
def analytics():
    db = get_db(current_app)
    rows = db.execute("SELECT * FROM customers").fetchall()
    db.close()
    groups = {}
    for row in rows:
        key = row["contract"]
        groups.setdefault(key, {"total": 0, "churned": 0})
        groups[key]["total"] += 1
        groups[key]["churned"] += row["churn"] == "Yes"
    return render_template("analytics.html", customers=rows, groups=groups)

