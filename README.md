# Telcom-Churn-Prediction

Telecom Customer Churn Prediction

A machine learning web app that estimates how likely a telecom customer is to leave, and shows why.

Live demo: add your Render link here

Problem

Keeping a customer is usually cheaper than finding a new one. This project flags customers at high risk of leaving, so a retention team can contact them in time.

Features
Churn probability for a single customer
High or low risk decision using a tuned threshold (0.35)
Top 5 reasons behind each prediction (SHAP values)
REST API with interactive docs at /docs
Responsive HTML, CSS and JavaScript frontend
Dataset

IBM Telco Customer Churn: 7,043 customers, with about 26.5% churn in the test set. It covers customer details, subscribed services, contract and billing.

Approach
Explored the data with charts.
Dropped customerID and TotalCharges, then encoded the categorical columns.
Split the data 80/20, keeping the churn ratio the same in both parts.
Compared Logistic Regression, Random Forest and XGBoost.
Tuned Random Forest and XGBoost with grid search.
Chose the decision threshold using cross-validation on the training data.
Explained predictions with SHAP.
Results

Test set of 1,409 customers, threshold 0.5. Recall and F1 are for the churn class.

Model	Accuracy	ROC-AUC	Recall	F1
Logistic Regression	0.797	0.839	0.55	0.59
Random Forest	0.784	0.814	0.48	0.54
Random Forest (tuned)	0.796	0.838	0.51	0.57
XGBoost	0.791	0.821	0.54	0.58
XGBoost (tuned)	0.806	0.848	0.52	0.59
Deployed model

The app uses the tuned XGBoost settings inside a scikit-learn pipeline, with a threshold of 0.35.

Accuracy	ROC-AUC	Precision	Recall	F1
0.79	0.848	0.58	0.73	0.64

Lowering the threshold catches many more churners, at the cost of more false alarms. This is useful when losing a customer costs more than making an extra retention offer.

Tech stack

Python, pandas, scikit-learn, XGBoost, FastAPI, HTML, CSS, JavaScript

Project structure
├── notebooks/          # exploration and model comparison
├── static/             # index.html, style.css, script.js
├── main.py             # FastAPI app
├── train.py            # trains and saves the model
├── churn_model.joblib  # trained model
└── requirements.txt
Run locally
bash
git clone https://github.com/Vishu18-xyz/Telcom-Churn-Prediction.git
cd Telcom-Churn-Prediction
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python train.py
uvicorn main:app --reload

Open http://127.0.0.1:8000

API
Method	Route	Purpose
GET	/options	Allowed values for the dropdowns
POST	/predict	Probability, risk decision and top reasons
Limitations and next steps
Models were compared on the test set, so the reported scores may be slightly optimistic.
The data is a public sample, so real company data may behave differently.
SHAP reasons describe the model's behavior, not proven causes of churn.
Planned: batch prediction from CSV, automated tests and Docker.
