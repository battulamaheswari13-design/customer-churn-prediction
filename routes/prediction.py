from flask import Blueprint, render_template, request, Response, current_app, flash, session
from database.db import get_db
from utils.helpers import login_required
from utils.validators import validate_customer, normalize_customer, REQUIRED_COLUMNS
from ml.predict import predict_customer
import csv, io


prediction = Blueprint("prediction", __name__)


@prediction.route("/prediction", methods=["GET", "POST"])
@login_required
def individual():
    result = None
    if request.method == "POST":
        data = request.form.to_dict()
        errors = validate_customer(data)
        if errors:
            for error in errors:
                flash(error, "danger")
        else:
            data = normalize_customer(data)
            result = predict_customer(data, current_app.config["MODEL_PATH"])
            db = get_db(current_app)
            db.execute(
                "INSERT INTO prediction_history (user_id,customer_id,prediction,probability,risk_category,factors) VALUES (?,?,?,?,?,?)",
                (session["user_id"], data["customer_id"], result["prediction"],
                 result["probability"], result["risk_category"], "|".join(result["factors"])),
            )
            db.commit()
            db.close()
    return render_template("prediction.html", result=result)


@prediction.route("/bulk-prediction", methods=["GET", "POST"])
@login_required
def bulk():
    results = []
    if request.method == "POST":
        file = request.files.get("file")
        if not file:
            flash("Please select a CSV file.", "danger")
        else:
            try:
                reader = csv.DictReader(io.StringIO(file.stream.read().decode("utf-8-sig")))
                missing = set(REQUIRED_COLUMNS) - set(reader.fieldnames or [])
                if missing:
                    raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
                for row in reader:
                    if validate_customer(row):
                        continue
                    customer = normalize_customer(row)
                    output = predict_customer(customer, current_app.config["MODEL_PATH"])
                    results.append({**customer, **output, "probability": round(output["probability"] * 100, 2)})
                session["bulk_predictions"] = [
                    {
                        "customer_id": row["customer_id"],
                        "prediction": row["prediction"],
                        "probability_percent": row["probability"],
                        "risk_category": row["risk_category"],
                    }
                    for row in results
                ]
            except Exception as error:
                flash(f"Bulk prediction failed: {error}", "danger")
    return render_template("bulk_prediction.html", results=results)


@prediction.route("/bulk-prediction/export")
@login_required
def bulk_export():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["customer_id", "prediction", "probability_percent", "risk_category"])
    for row in session.get("bulk_predictions", []):
        writer.writerow([
            row["customer_id"], row["prediction"], row["probability_percent"], row["risk_category"]
        ])
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=predictions.csv"})
