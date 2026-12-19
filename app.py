from flask import Flask, request, session, redirect, url_for
from werkzeug.security import check_password_hash
import sqlite3
import joblib
import json
import pandas as pd
import html
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(32)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
DATABASE = "upi_fraud.db"

# Load both saved models
isolation_model = joblib.load("upi_isolation_forest.pkl")
fraud_model = joblib.load("upi_fraud_classifier.pkl")


# Dropdown options
CATEGORIES = ["Shopping", "Food", "Travel", "Bills", "Personal"]
TRANSACTION_TYPES = ["P2P", "Merchant", "Bill Payment", "Recharge"]
LOCATIONS = ["Nagpur", "Pune", "Mumbai", "Nashik", "Delhi"]
DEVICES = ["Android", "iOS", "Web"]
CHANNELS = ["UPI App A", "UPI App B", "UPI App C"]


def init_db():
    with sqlite3.connect(DATABASE) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                failed_attempts INTEGER NOT NULL,
                hour INTEGER NOT NULL,
                anomaly_status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        # Add new columns without deleting old transaction history.
        existing_columns = {
            row[1] for row in conn.execute(
                "PRAGMA table_info(transactions)"
            ).fetchall()
        }

        new_columns = {
            "fraud_status": "TEXT",
            "fraud_probability": "REAL",
            "merchant_category": "TEXT",
            "transaction_type": "TEXT",
            "location": "TEXT",
            "device_type": "TEXT",
            "upi_channel": "TEXT",
            "day_of_week": "INTEGER"
        }

        for column, data_type in new_columns.items():
            if column not in existing_columns:
                conn.execute(
                    f"ALTER TABLE transactions ADD COLUMN {column} {data_type}"
                )

        conn.commit()


def save_transaction(data):
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            INSERT INTO transactions (
                amount, failed_attempts, hour,
                anomaly_status, created_at,
                fraud_status, fraud_probability,
                merchant_category, transaction_type,
                location, device_type, upi_channel, day_of_week
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["amount"],
            data["failed_attempts"],
            data["hour"],
            data["anomaly_status"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            data["fraud_status"],
            data["fraud_probability"],
            data["merchant_category"],
            data["transaction_type"],
            data["location"],
            data["device_type"],
            data["upi_channel"],
            data["day_of_week"]
        ))
        conn.commit()


def get_history():
    with sqlite3.connect(DATABASE) as conn:
        return conn.execute("""
            SELECT id, amount, anomaly_status, fraud_status,
                   fraud_probability, created_at
            FROM transactions
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()


def get_dashboard_stats():
    with sqlite3.connect(DATABASE) as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM transactions"
        ).fetchone()[0]

        anomalies = conn.execute("""
            SELECT COUNT(*) FROM transactions
            WHERE anomaly_status = 'Potential Anomaly'
        """).fetchone()[0]

        frauds = conn.execute("""
            SELECT COUNT(*) FROM transactions
            WHERE fraud_status = 'Fraud'
        """).fetchone()[0]

    return total, anomalies, total - anomalies, frauds

def get_chart_data():

    with sqlite3.connect(DATABASE) as conn:

        fraud_data = conn.execute("""
            SELECT fraud_status, COUNT(*)
            FROM transactions
            WHERE fraud_status IN ('Fraud', 'Normal')
            GROUP BY fraud_status
        """).fetchall()

        anomaly_data = conn.execute("""
            SELECT anomaly_status, COUNT(*)
            FROM transactions
            GROUP BY anomaly_status
        """).fetchall()

        probability_data = conn.execute("""
            SELECT
                CASE
                    WHEN fraud_probability < 30 THEN 'Low'
                    WHEN fraud_probability < 70 THEN 'Medium'
                    ELSE 'High'
                END,
                COUNT(*)
            FROM transactions
            WHERE fraud_probability IS NOT NULL
            GROUP BY 1
        """).fetchall()

    return fraud_data, anomaly_data, probability_data


def make_options(options, selected):
    result = ""
    for option in options:
        safe_option = html.escape(option)
        is_selected = "selected" if option == selected else ""
        result += (
            f"<option value='{safe_option}' {is_selected}>"
            f"{safe_option}</option>"
        )
    return result

@app.route("/login", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with sqlite3.connect(DATABASE) as conn:
            admin = conn.execute("""
                SELECT username, password_hash
                FROM admins
                WHERE username = ?
            """, (username,)).fetchone()

        if admin and check_password_hash(admin[1], password):

            session["admin"] = admin[0]
            return redirect(url_for("home"))

        else:
            error = "Invalid username or password!"

    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Admin Login</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>
            body {
                font-family: Arial;
                background: #f3f6fb;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 90vh;
            }

            .login-box {
                background: white;
                padding: 30px;
                width: 320px;
                border-radius: 12px;
                box-shadow: 0 2px 15px #0002;
            }

            input {
                width: 100%;
                padding: 12px;
                margin: 10px 0;
                box-sizing: border-box;
                border: 1px solid #ccc;
                border-radius: 6px;
            }

            button {
                width: 100%;
                padding: 12px;
                background: #1d4ed8;
                color: white;
                border: none;
                border-radius: 6px;
                cursor: pointer;
            }

            .error {
                color: red;
            }
        </style>
    </head>

    <body>
        <div class="login-box">
            <h2>Admin Login</h2>

            <form method="POST">
                <input type="text" name="username"
                       placeholder="Username" required>

                <input type="password" name="password"
                       placeholder="Password" required>

                <button type="submit">Login</button>
            </form>

            <p class="error">""" + html.escape(error) + """</p>
        </div>
    </body>
    </html>
    """


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
@app.route("/upload", methods=["GET", "POST"])
def upload_csv():

    if "admin" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        uploaded_file = request.files.get("file")

        if not uploaded_file or uploaded_file.filename == "":
            return "Please select a CSV file."

        if not uploaded_file.filename.lower().endswith(".csv"):
            return "Only CSV files are allowed."

        try:
            df = pd.read_csv(uploaded_file)

            required_columns = [
                "Amount",
                "Merchant_Category",
                "Transaction_Type",
                "Location",
                "Device_Type",
                "UPI_Channel",
                "Hour",
                "Day_of_Week",
                "Historical_Avg_Amount",
                "Failed_Attempts"
            ]

            missing_columns = [
                col for col in required_columns
                if col not in df.columns
            ]

            if missing_columns:
                return "Missing columns: " + ", ".join(missing_columns)

            if len(df) == 0:
                return "CSV file is empty."

            if len(df) > 5000:
                return "Maximum 5000 transactions allowed per upload."

            df = df[required_columns].copy()

            numeric_columns = [
                "Amount",
                "Hour",
                "Day_of_Week",
                "Historical_Avg_Amount",
                "Failed_Attempts"
            ]

            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

            if df.isnull().any().any():
                return "CSV contains missing or invalid values."

            if not df["Amount"].map(
                lambda x: float(x) > 0 and abs(float(x)) != float("inf")
            ).all():
                return "Transaction amounts must be positive."

            if not (df["Historical_Avg_Amount"] > 0).all():
                return "Historical average must be greater than zero."

            if not df["Hour"].between(0, 23).all():
                return "Hour must be between 0 and 23."

            if not df["Day_of_Week"].between(0, 6).all():
                return "Day of week must be between 0 and 6."

            if not df["Failed_Attempts"].ge(0).all():
                return "Failed attempts cannot be negative."

            integer_columns = [
                "Hour", "Day_of_Week", "Failed_Attempts"
            ]

            for col in integer_columns:
                if not df[col].map(
                    lambda x: float(x).is_integer()
                ).all():
                    return f"{col} must contain whole numbers."

            category_columns = [
                "Merchant_Category",
                "Transaction_Type",
                "Location",
                "Device_Type",
                "UPI_Channel"
            ]

            for col in category_columns:
                df[col] = df[col].astype(str).str.strip()

                if (df[col] == "").any():
                    return f"{col} cannot contain empty values."

            processed = 0
            fraud_count = 0
            anomaly_count = 0

            for _, row in df.iterrows():

                amount = float(row["Amount"])
                failed_attempts = int(row["Failed_Attempts"])
                hour = int(row["Hour"])
                day = int(row["Day_of_Week"])
                historical_avg = float(row["Historical_Avg_Amount"])

                amount_ratio = amount / historical_avg
                is_night = 1 if (hour >= 22 or hour < 6) else 0
                high_failed = 1 if failed_attempts >= 3 else 0

                isolation_features = [[
                    amount,
                    amount_ratio,
                    failed_attempts,
                    hour,
                    is_night,
                    high_failed
                ]]

                anomaly_prediction = isolation_model.predict(
                    isolation_features
                )[0]

                anomaly_status = (
                    "Potential Anomaly"
                    if anomaly_prediction == -1
                    else "No Anomaly Detected"
                )

                model_input = pd.DataFrame([{
                    "Amount": amount,
                    "Merchant_Category": row["Merchant_Category"],
                    "Transaction_Type": row["Transaction_Type"],
                    "Location": row["Location"],
                    "Device_Type": row["Device_Type"],
                    "UPI_Channel": row["UPI_Channel"],
                    "Hour": hour,
                    "Day_of_Week": day,
                    "Historical_Avg_Amount": historical_avg,
                    "Failed_Attempts": failed_attempts
                }])

                prediction = fraud_model.predict(model_input)[0]

                probability = fraud_model.predict_proba(
                    model_input
                )[0][list(fraud_model.classes_).index(1)] * 100

                fraud_status = "Fraud" if prediction == 1 else "Normal"

                save_transaction({
                    "amount": amount,
                    "failed_attempts": failed_attempts,
                    "hour": hour,
                    "anomaly_status": anomaly_status,
                    "fraud_status": fraud_status,
                    "fraud_probability": probability,
                    "merchant_category": row["Merchant_Category"],
                    "transaction_type": row["Transaction_Type"],
                    "location": row["Location"],
                    "device_type": row["Device_Type"],
                    "upi_channel": row["UPI_Channel"],
                    "day_of_week": day
                })

                processed += 1

                if prediction == 1:
                    fraud_count += 1

                if anomaly_prediction == -1:
                    anomaly_count += 1

            return f"""
                <h2>CSV Analysis Completed!</h2>
                <p>Total transactions processed: {processed}</p>
                <p>Fraud predictions: {fraud_count}</p>
                <p>Potential anomalies: {anomaly_count}</p>
                <a href="/">Back to Dashboard</a>
            """

        except Exception as exc:
            return "CSV processing error: " + html.escape(str(exc))

    return """
        <h2>Upload Transaction CSV</h2>

        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="file"
                   accept=".csv" required>
            <button type="submit">Upload and Analyze</button>
        </form>

        <p>Maximum file size: 5 MB</p>
        <a href="/">Back to Dashboard</a>
    """

@app.route("/", methods=["GET", "POST"])
def home():

    if "admin" not in session:
        return redirect(url_for("login"))

    result_html = ""
    error_html = ""

    if request.method == "POST":
        try:
            amount = float(request.form["amount"])
            failed_attempts = int(request.form["failed_attempts"])
            hour = int(request.form["hour"])
            day_of_week = int(request.form["day_of_week"])

            category = request.form["merchant_category"]
            transaction_type = request.form["transaction_type"]
            location = request.form["location"]
            device = request.form["device_type"]
            channel = request.form["upi_channel"]

            # Validate input
            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")

            if failed_attempts < 0:
                raise ValueError("Failed attempts cannot be negative.")

            if not 0 <= hour <= 23:
                raise ValueError("Hour must be between 0 and 23.")

            if not 0 <= day_of_week <= 6:
                raise ValueError("Day of week must be between 0 and 6.")

            if category not in CATEGORIES:
                raise ValueError("Invalid merchant category.")

            if transaction_type not in TRANSACTION_TYPES:
                raise ValueError("Invalid transaction type.")

            if location not in LOCATIONS:
                raise ValueError("Invalid location.")

            if device not in DEVICES:
                raise ValueError("Invalid device type.")

            if channel not in CHANNELS:
                raise ValueError("Invalid UPI channel.")

            # Demo historical average
            historical_avg_amount = 300.0

            amount_ratio = amount / historical_avg_amount
            is_night = 1 if (hour >= 22 or hour < 6) else 0
            high_failed_attempts = 1 if failed_attempts >= 3 else 0

            # Isolation Forest prediction
            isolation_features = [[
                amount,
                amount_ratio,
                failed_attempts,
                hour,
                is_night,
                high_failed_attempts
            ]]

            anomaly_prediction = isolation_model.predict(
                isolation_features
            )[0]

            if anomaly_prediction == -1:
                anomaly_status = "Potential Anomaly"
            else:
                anomaly_status = "No Anomaly Detected"

            # Random Forest prediction
            new_transaction = pd.DataFrame([{
                "Amount": amount,
                "Merchant_Category": category,
                "Transaction_Type": transaction_type,
                "Location": location,
                "Device_Type": device,
                "UPI_Channel": channel,
                "Hour": hour,
                "Day_of_Week": day_of_week,
                "Historical_Avg_Amount": historical_avg_amount,
                "Failed_Attempts": failed_attempts
            }])

            fraud_prediction = fraud_model.predict(
                new_transaction
            )[0]

            fraud_probability = fraud_model.predict_proba(
                new_transaction
            )[0][list(fraud_model.classes_).index(1)] * 100

            if fraud_prediction == 1:
                fraud_status = "Fraud"
                fraud_color = "danger"
            else:
                fraud_status = "Normal"
                fraud_color = "success"

            # Save both model results
            save_transaction({
                "amount": amount,
                "failed_attempts": failed_attempts,
                "hour": hour,
                "anomaly_status": anomaly_status,
                "fraud_status": fraud_status,
                "fraud_probability": fraud_probability,
                "merchant_category": category,
                "transaction_type": transaction_type,
                "location": location,
                "device_type": device,
                "upi_channel": channel,
                "day_of_week": day_of_week
            })

            result_html = f"""
                <div class="result {fraud_color}">
                    <h3>Random Forest Prediction: {fraud_status}</h3>
                    <p>Fraud Probability: {fraud_probability:.2f}%</p>
                </div>

                <div class="result info">
                    <h3>Isolation Forest Prediction</h3>
                    <p>{anomaly_status}</p>
                </div>
            """

        except (ValueError, KeyError) as exc:
            error_html = (
                "<div class='error'>"
                + html.escape(str(exc))
                + "</div>"
            )

        except Exception as exc:
            error_html = (
                "<div class='error'>Prediction error: "
                + html.escape(str(exc))
                + "</div>"
            )

    total, anomalies, normal, frauds = get_dashboard_stats()
    history = get_history()
    fraud_chart_data, anomaly_chart_data, probability_chart_data = get_chart_data()
    fraud_json = json.dumps(fraud_chart_data)
    anomaly_json = json.dumps(anomaly_chart_data)
    probability_json = json.dumps(probability_chart_data)

    history_rows = ""

    for row in history:
        history_rows += f"""
            <tr>
                <td>{row[0]}</td>
                <td>₹{row[1]:,.2f}</td>
                <td>{html.escape(str(row[2]))}</td>
                <td>{html.escape(str(row[3] or "Old Record"))}</td>
                <td>
                    {f"{row[4]:.2f}%" if row[4] is not None else "N/A"}
                </td>
                <td>{html.escape(str(row[5]))}</td>
            </tr>
        """

    if not history_rows:
        history_rows = "<tr><td colspan='6'>No transactions yet.</td></tr>"

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <title>UPI Fraud Detection</title>

        <style>
            * {{
                box-sizing: border-box;
            }}

            body {{
                margin: 0;
                padding: 24px;
                font-family: Arial, sans-serif;
                background: #f3f6fb;
                color: #1f2937;
            }}

            .container {{
                max-width: 1100px;
                margin: auto;
            }}

            .header {{
                background: #1d4ed8;
                color: white;
                padding: 25px;
                border-radius: 14px;
                margin-bottom: 20px;
            }}

            .stats {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 15px;
                margin-bottom: 20px;
            }}

            .stat-card, .panel {{
                background: white;
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 2px 10px #0000000d;
            }}

            .stat-card h3 {{
                font-size: 14px;
                color: #4b5563;
            }}

            .stat-card p {{
                font-size: 27px;
                font-weight: bold;
                color: #1d4ed8;
            }}

            .panel {{
                margin-bottom: 20px;
            }}

            .form-grid {{
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 15px;
            }}

            label {{
                display: block;
                font-weight: bold;
                margin-bottom: 7px;
                font-size: 14px;
            }}

            input, select {{
                width: 100%;
                padding: 11px;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                font-size: 14px;
                background: white;
            }}

            button {{
                margin-top: 20px;
                padding: 13px 22px;
                background: #1d4ed8;
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-weight: bold;
            }}

            .result, .error {{
                padding: 15px;
                margin-top: 16px;
                border-radius: 8px;
            }}

            .success {{
                background: #dcfce7;
                color: #166534;
            }}

            .danger {{
                background: #fee2e2;
                color: #991b1b;
            }}

            .info {{
                background: #dbeafe;
                color: #1e40af;
            }}

            .error {{
                background: #fff7ed;
                color: #9a3412;
            }}

            .table-wrap {{
                overflow-x: auto;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                font-size: 13px;
            }}

            th, td {{
                padding: 12px;
                border-bottom: 1px solid #e5e7eb;
                text-align: left;
                white-space: nowrap;
            }}

            th {{
                background: #eff6ff;
            }}

            .note {{
                color: #6b7280;
                font-size: 13px;
                line-height: 1.5;
            }}

            @media(max-width: 750px) {{
                .stats {{
                    grid-template-columns: repeat(2, 1fr);
                }}

                .form-grid {{
                    grid-template-columns: 1fr;
                }}
            }}

            @media(max-width: 450px) {{
                .stats {{
                    grid-template-columns: 1fr;
                }}
            }}
        </style>
    </head>

    <body>
        <div class="container">

            <div class="header">
                <h1>AI-Based UPI Fraud Detection</h1>
                <p>Machine Learning Transaction Analysis Dashboard</p>
                <a href="/upload"
   style="display:inline-block;
   background:white;
   color:#1d4ed8;
   padding:12px 18px;
   border-radius:8px;
   text-decoration:none;
   font-weight:bold;
   margin-top:12px;">
   Upload CSV Transactions
</a>
                <a href="/logout"
   style="color:white; background:#dc2626;
   padding:10px 16px; border-radius:6px;
   text-decoration:none; display:inline-block;
   margin-top:12px;">
   Logout
</a>
            </div>

            <div class="stats">
                <div class="stat-card">
                    <h3>Total Transactions</h3>
                    <p>{total}</p>
                </div>

                <div class="stat-card">
                    <h3>Potential Anomalies</h3>
                    <p>{anomalies}</p>
                </div>

                <div class="stat-card">
                    <h3>No Anomaly Detected</h3>
                    <p>{normal}</p>
                </div>

                <div class="stat-card">
                    <h3>Fraud Predictions</h3>
                    <p>{frauds}</p>
                </div>
            </div>

            <div class="panel">
                <h2>Check a Transaction</h2>

                <form method="POST">

                    <div class="form-grid">

                        <div>
                            <label>Transaction Amount (₹)</label>
                            <input type="number" name="amount"
                                min="0.01" step="0.01"
                                placeholder="Example: 1500" required>
                        </div>

                        <div>
                            <label>Failed Attempts</label>
                            <input type="number" name="failed_attempts"
                                min="0" step="1"
                                placeholder="Example: 3" required>
                        </div>

                        <div>
                            <label>Transaction Hour (0–23)</label>
                            <input type="number" name="hour"
                                min="0" max="23"
                                placeholder="Example: 23" required>
                        </div>

                        <div>
                            <label>Merchant Category</label>
                            <select name="merchant_category" required>
                                {make_options(CATEGORIES, "Shopping")}
                            </select>
                        </div>

                        <div>
                            <label>Transaction Type</label>
                            <select name="transaction_type" required>
                                {make_options(TRANSACTION_TYPES, "Merchant")}
                            </select>
                        </div>

                        <div>
                            <label>Location</label>
                            <select name="location" required>
                                {make_options(LOCATIONS, "Nagpur")}
                            </select>
                        </div>

                        <div>
                            <label>Device Type</label>
                            <select name="device_type" required>
                                {make_options(DEVICES, "Android")}
                            </select>
                        </div>

                        <div>
                            <label>UPI Channel</label>
                            <select name="upi_channel" required>
                                {make_options(CHANNELS, "UPI App A")}
                            </select>
                        </div>

                        <div>
                            <label>Day of Week (0=Monday, 6=Sunday)</label>
                            <input type="number" name="day_of_week"
                                min="0" max="6" value="0" required>
                        </div>

                    </div>

                    <button type="submit">Analyze Transaction</button>
                </form>

                {result_html}
                {error_html}

                <p class="note">
                    Demo assumption: Historical average transaction amount
                    is ₹300. This prototype predicts from entered details;
                    it does not process or block actual UPI payments.
                    Predictions are not proof of fraud.
                </p>
            </div>

            <div class="panel">
    <h2>Transaction Analytics</h2>

    <div style="display:grid;
                grid-template-columns:repeat(auto-fit,minmax(280px,1fr));
                gap:20px;">

        <div>
            <h3>Fraud vs Normal</h3>
            <canvas id="fraudChart"></canvas>
        </div>

        <div>
            <h3>Anomaly Detection</h3>
            <canvas id="anomalyChart"></canvas>
        </div>

        <div>
            <h3>Fraud Probability</h3>
            <canvas id="probabilityChart"></canvas>
        </div>

    </div>
</div>

            <div class="panel">
                <h2>Recent Transaction History</h2>

                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Amount</th>
                                <th>Anomaly Result</th>
                                <th>Fraud Result</th>
                                <th>Fraud Probability</th>
                                <th>Date</th>
                            </tr>
                        </thead>

                        <tbody>
                            {history_rows}
                        </tbody>
                    </table>
                </div>
            </div>

        </div>
      <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<script>
const fraudData = {fraud_json};
const anomalyData = {anomaly_json};
const probabilityData = {probability_json};

function createChart(id, data, title) {{
    const canvas = document.getElementById(id);

    if (!canvas || data.length === 0) return;

    new Chart(canvas, {{
        type: "doughnut",
        data: {{
            labels: data.map(item => item[0]),
            datasets: [{{
                label: title,
                data: data.map(item => item[1])
            }}]
        }},
        options: {{
            responsive: true,
            plugins: {{
                legend: {{ position: "bottom" }}
            }}
        }}
    }});
}}

    createChart("fraudChart", fraudData, "Fraud vs Normal");
    createChart("anomalyChart", anomalyData, "Anomaly Detection");
    createChart("probabilityChart", probabilityData, "Fraud Probability");
    </script>
    </body>
    </html>
    """


init_db()

if __name__ == "__main__":
    app.run(debug=True)