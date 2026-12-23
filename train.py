import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier

URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
THRESHOLD = 0.35  # chosen with cross-validation in the notebook

df = pd.read_csv(URL)
X = df.drop(columns=["customerID", "TotalCharges", "Churn"])
y = (df["Churn"] == "Yes").astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

numbers = ["SeniorCitizen", "tenure", "MonthlyCharges"]
text = [c for c in X.columns if c not in numbers]

# Encoding lives INSIDE the model, so the app can send raw values.
# Trees do not need scaling, so there is no scaler.
model = Pipeline([
    ("prepare", ColumnTransformer(
        [("text", OneHotEncoder(handle_unknown="ignore"), text)],
        remainder="passthrough")),
    ("xgb", XGBClassifier(
        max_depth=3, learning_rate=0.05, n_estimators=100,
        subsample=0.7, colsample_bytree=0.9,
        random_state=42, eval_metric="logloss")),
])
model.fit(X_train, y_train)

prob = model.predict_proba(X_test)[:, 1]
print("ROC-AUC:", round(roc_auc_score(y_test, prob), 4))
print(classification_report(y_test, (prob >= THRESHOLD).astype(int)))

joblib.dump({
    "model": model,
    "threshold": THRESHOLD,
    "columns": list(X.columns),
    "options": {c: sorted(X[c].unique().tolist()) for c in text},
}, "churn_model.joblib")
