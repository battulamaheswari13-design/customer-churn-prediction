# Customer Churn Prediction and Analysis System

A complete Flask and machine learning SaaS application for predicting customer churn, managing customer records, analyzing retention patterns, and exporting reports.

## Features

- Secure registration, login, session management, and password hashing
- SQLite customer, user, and prediction-history storage
- Customer CRUD, CSV import, validation, deduplication, search, and export
- Four-model ML comparison: Logistic Regression, Decision Tree, Random Forest, and Gradient Boosting
- Individual and bulk churn prediction with probability, risk category, factors, and retention actions
- Interactive dashboard and churn analytics powered by Chart.js
- PDF report and CSV prediction export
- Responsive Bootstrap 5 SaaS interface

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Train the model (this generates a clearly labeled synthetic development dataset if the Telco CSV is absent):

```powershell
python -m ml.train_model
```

4. Run the application:

```powershell
python app.py
```

Open `http://127.0.0.1:5000`.

## Dataset

The application expects `data/customer_churn.csv` with the following columns:

`customer_id, gender, senior_citizen, partner, dependents, tenure, phone_service, internet_service, online_security, tech_support, contract, payment_method, monthly_charges, total_charges, churn`

The training command generates `data/customer_churn.csv` when absent. The generated records are synthetic and intended for development and demonstration. For production, replace it with a realistic Telco Customer Churn dataset and retrain.

## Model workflow

The training pipeline uses preprocessing (numeric scaling and categorical one-hot encoding), stratified train-test splitting, and compares four classifiers. It selects the model with the highest ROC-AUC and saves the complete pipeline plus metrics to `models/churn_model.pkl`. Prediction loads that exact pipeline, so preprocessing remains consistent.

## Project structure

- `app.py` - Flask application factory and entry point
- `config.py` - configuration
- `database/db.py` - SQLite schema and connection
- `routes/` - authentication, dashboard, customer, prediction, and report routes
- `ml/` - preprocessing, training, evaluation, and inference
- `templates/` - server-rendered Bootstrap UI
- `static/` - CSS and Chart.js logic
- `utils/` - validation and helpers

## Security notes

For production, set a strong `SECRET_KEY` environment variable, enable HTTPS, and deploy behind a production WSGI server. The application uses parameterized SQLite queries and Werkzeug password hashing.
