import hashlib
import os
import tempfile
import time
import numpy as np
import pandas as pd
import mlflow
import mlflow.sklearn
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import f1_score, precision_score, recall_score

TRACKING_URI = "http://localhost:5001"
EXPERIMENT_NAME = "churn"
DATA_V1 = "data/churn_v1.csv"
DATA_V2 = "data/churn_v2.csv"
SLO_MS = 50.0

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

# v1 is the training dataset; v2 is a separate, untouched evaluation dataset.
train_df = pd.read_csv(DATA_V1)
test_df = pd.read_csv(DATA_V2)

# Harmonize the one renamed column between the two data versions.
train_df = train_df.rename(columns={"monthly_charges": "monthly_charges"})
test_df = test_df.rename(columns={"monthly_fee": "monthly_charges"})

feature_cols = [
    "tenure_months", "monthly_charges", "contract",
    "internet_service", "support_calls"
]
X_train = train_df[feature_cols].copy()
y_train = train_df["churn"].astype(int)
X_test = test_df[feature_cols].copy()
y_test = test_df["churn"].astype(int)

# The important slice follows Topic 5's "new customers" example:
# customers with tenure <= 12 months.
new_customer_mask = X_test["tenure_months"] <= 12
if new_customer_mask.sum() == 0:
    raise ValueError("No new-customer rows (tenure <= 12) in churn_v2.csv.")

numeric = ["tenure_months", "monthly_charges", "support_calls"]
categorical = ["contract", "internet_service"]

def make_preprocessor():
    return ColumnTransformer([
        ("numeric", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler())
        ]), numeric),
        ("categorical", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore"))
        ]), categorical)
    ])

candidates = {
    "LogisticRegression": LogisticRegression(
        max_iter=2000, class_weight="balanced", random_state=42
    ),
    "RandomForest": RandomForestClassifier(
        n_estimators=200, max_depth=8, class_weight="balanced",
        random_state=42, n_jobs=-1
    ),
    "GradientBoosting": GradientBoostingClassifier(
        n_estimators=120, learning_rate=0.08, max_depth=2,
        random_state=42
    )
}

mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment(EXPERIMENT_NAME)

hash_v1 = sha256(DATA_V1)
hash_v2 = sha256(DATA_V2)

rows = []
for model_name, estimator in candidates.items():
    model = Pipeline([
        ("preprocess", make_preprocessor()),
        ("classifier", estimator)
    ])
    with mlflow.start_run(run_name=model_name) as run:
        model.fit(X_train, y_train)
        pred = model.predict(X_test)

        f1_overall = f1_score(y_test, pred, zero_division=0)
        f1_new = f1_score(
            y_test[new_customer_mask],
            pred[new_customer_mask],
            zero_division=0
        )

        # Local single-row prediction latency, 200 repetitions.
        sample = X_test.iloc[[0]]
        timings = []
        for _ in range(200):
            start = time.perf_counter()
            model.predict(sample)
            timings.append((time.perf_counter() - start) * 1000)
        p95_latency = float(np.percentile(timings, 95))

        with tempfile.NamedTemporaryFile(suffix=".joblib", delete=False) as tmp:
            temp_path = tmp.name
        try:
            joblib.dump(model, temp_path)
            model_size_kb = os.path.getsize(temp_path) / 1024
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

        mlflow.log_params({
            "model": model_name,
            "training_dataset": "churn_v1.csv",
            "evaluation_dataset": "churn_v2.csv",
            "train_rows": len(train_df),
            "evaluation_rows": len(test_df),
            "new_customer_definition": "tenure_months <= 12",
            "random_state": 42
        })
        mlflow.log_metrics({
            "f1_overall": f1_overall,
            "f1_new_customers": f1_new,
            "p95_latency_ms": p95_latency,
            "model_size_kb": model_size_kb,
            "new_customer_count": int(new_customer_mask.sum())
        })
        mlflow.set_tags({
            "data_sha256_v1": hash_v1,
            "data_sha256_v2": hash_v2,
            "combined_data_fingerprint": hashlib.sha256(
                (hash_v1 + hash_v2).encode()
            ).hexdigest(),
            "dataset_role": "v1_train_v2_evaluation",
            "positive_class": "churn=1"
        })

        # Input example records the model input signature.
        mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            input_example=X_train.head(5)
        )

        rows.append({
            "run_id": run.info.run_id,
            "model": model_name,
            "f1_overall": f1_overall,
            "f1_new_customers": f1_new,
            "p95_latency_ms": p95_latency,
            "model_size_kb": model_size_kb
        })

pd.DataFrame(rows).to_csv("model_comparison.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
print("v1 SHA256:", hash_v1)
print("v2 SHA256:", hash_v2)
print("New-customer slice size:", int(new_customer_mask.sum()))
print("Three churn candidates logged to MLflow experiment 'churn'.")
