import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response, current_app
from database.db import get_db
from utils.helpers import login_required
from utils.validators import REQUIRED_COLUMNS, validate_customer, normalize_customer


customers = Blueprint("customers", __name__)


@customers.route("/customers", methods=["GET", "POST"])
@login_required
def index():
    db = get_db(current_app)
    if request.method == "POST":
        data = request.form.to_dict()
        errors = validate_customer(data)
        if errors:
            for error in errors:
                flash(error, "danger")
        else:
            try:
                customer = normalize_customer(data)
                db.execute(
                    """INSERT INTO customers
                    (customer_id,gender,senior_citizen,partner,dependents,tenure,phone_service,
                    internet_service,online_security,tech_support,contract,payment_method,
                    monthly_charges,total_charges,churn)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    tuple(customer[column] for column in [
                        "customer_id", "gender", "senior_citizen", "partner", "dependents",
                        "tenure", "phone_service", "internet_service", "online_security",
                        "tech_support", "contract", "payment_method", "monthly_charges",
                        "total_charges", "churn",
                    ]),
                )
                db.commit()
                flash("Customer added successfully.", "success")
            except Exception as error:
                flash(f"Could not add customer: {error}", "danger")
    search = request.args.get("search", "").strip()
    query = "SELECT * FROM customers"
    params = []
    if search:
        query += " WHERE customer_id LIKE ? OR contract LIKE ? OR payment_method LIKE ?"
        params = [f"%{search}%"] * 3
    query += " ORDER BY id DESC LIMIT 500"
    rows = db.execute(query, params).fetchall()
    db.close()
    return render_template("customers.html", customers=rows, search=search)


@customers.route("/customers/upload", methods=["POST"])
@login_required
def upload():
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(".csv"):
        flash("Please upload a CSV file.", "danger")
        return redirect(url_for("customers.index"))
    try:
        stream = io.StringIO(file.stream.read().decode("utf-8-sig"))
        reader = csv.DictReader(stream)
        missing = set(REQUIRED_COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
        db = get_db(current_app)
        inserted = duplicates = invalid = 0
        for row in reader:
            errors = validate_customer(row)
            if errors:
                invalid += 1
                continue
            customer = normalize_customer(row)
            try:
                db.execute(
                    """INSERT INTO customers
                    (customer_id,gender,senior_citizen,partner,dependents,tenure,phone_service,
                    internet_service,online_security,tech_support,contract,payment_method,
                    monthly_charges,total_charges,churn)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    tuple(customer[column] for column in [
                        "customer_id", "gender", "senior_citizen", "partner", "dependents",
                        "tenure", "phone_service", "internet_service", "online_security",
                        "tech_support", "contract", "payment_method", "monthly_charges",
                        "total_charges", "churn",
                    ]),
                )
                inserted += 1
            except Exception:
                duplicates += 1
        db.commit()
        db.close()
        flash(f"Imported {inserted} rows; skipped {duplicates} duplicates and {invalid} invalid rows.", "info")
    except Exception as error:
        flash(f"CSV upload failed: {error}", "danger")
    return redirect(url_for("customers.index"))


@customers.route("/customers/<int:customer_id>/delete", methods=["POST"])
@login_required
def delete(customer_id):
    db = get_db(current_app)
    db.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    db.commit()
    db.close()
    flash("Customer deleted.", "success")
    return redirect(url_for("customers.index"))


@customers.route("/customers/<int:customer_id>/edit", methods=["POST"])
@login_required
def edit(customer_id):
    data = request.form.to_dict()
    errors = validate_customer(data)
    if errors:
        for error in errors:
            flash(error, "danger")
    else:
        customer = normalize_customer(data)
        db = get_db(current_app)
        db.execute(
            """UPDATE customers SET gender=?,senior_citizen=?,partner=?,dependents=?,tenure=?,
            phone_service=?,internet_service=?,online_security=?,tech_support=?,contract=?,
            payment_method=?,monthly_charges=?,total_charges=?,churn=? WHERE id=?""",
            (customer["gender"], customer["senior_citizen"], customer["partner"],
             customer["dependents"], customer["tenure"], customer["phone_service"],
             customer["internet_service"], customer["online_security"], customer["tech_support"],
             customer["contract"], customer["payment_method"], customer["monthly_charges"],
             customer["total_charges"], customer["churn"], customer_id),
        )
        db.commit()
        db.close()
        flash("Customer updated.", "success")
    return redirect(url_for("customers.index"))


@customers.route("/customers/export")
@login_required
def export():
    db = get_db(current_app)
    rows = db.execute("SELECT * FROM customers ORDER BY id").fetchall()
    db.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([column for column in rows[0].keys()] if rows else REQUIRED_COLUMNS)
    for row in rows:
        writer.writerow([row[column] for column in row.keys()])
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=customers.csv"})
