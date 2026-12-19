AI-Based UPI Fraud Detection System

Project Overview

This project is an AI-based UPI Fraud Detection System developed using Python and Machine Learning. It analyzes UPI transaction data and identifies potentially fraudulent transactions.

The system uses Machine Learning algorithms to detect suspicious transaction patterns and provides a simple web interface using Flask.

Technologies Used

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn
- Flask
- SQLite
- HTML and CSS

Machine Learning Algorithms

- Logistic Regression
- Random Forest Classifier
- Isolation Forest

Dataset Description

The project uses a synthetic dataset containing 10,000 UPI transactions.

Features include:

- Transaction Amount
- Transaction Type
- Merchant Category
- Location
- Device Type
- UPI Channel
- Failed Attempts
- Transaction Time
- Fraud Label

Note: This is a synthetic dataset created for academic and demonstration purposes. It does not contain real banking transactions.

Model Performance

The Random Forest model achieved:

- Accuracy: 88.15%
- Precision: 55.35%
- Recall: 56.39%
- F1-Score: 55.87%

These results are based on the project's synthetic test dataset and do not represent real-world banking performance.

Project Features

- UPI transaction data analysis
- Fraud detection using Machine Learning
- Anomaly detection using Isolation Forest
- Risk analysis
- Flask-based web application
- SQLite database integration

Project Structure

The repository contains Python scripts for data generation, preprocessing, feature engineering, model training, evaluation, visualization and the Flask application.

How to Run the Project

1. Clone the repository:
   
   git clone https://github.com/dravesh0201/upi-fraud-detection.git

2. Open the project folder:
   
   cd upi-fraud-detection

3. Install dependencies:
   
   pip install pandas numpy matplotlib seaborn scikit-learn flask joblib

4. Run the Flask application:
   
   python app.py

Project Purpose

This project was developed as a final-year engineering academic project to understand how Machine Learning can help identify potentially fraudulent UPI transactions.

Author

Dravesh Paunikar

GitHub: https://github.com/dravesh0201

## Project Screenshots

### Login Page
![Login](screenshots/login.png)

### Admin Dashboard
![Dashboard](screenshots/dashboard.png)

### Fraud Detection Page
![Fraud Detection](screenshots/fraud_detection.png)

### Fraud Detection Result
![Fraud Result](screenshots/fraud_result.png)

### Transaction History
![Transaction History](screenshots/transaction_history.png)