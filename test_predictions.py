import mlflow.pyfunc
import pandas as pd

print("Loading local model...")

model = mlflow.pyfunc.load_model(
    "recovered_model_artifacts"
)

data = pd.read_csv("data/churn_v2.csv")

# Select features and rename monthly_fee
features = data[
    [
        "tenure_months",
        "monthly_fee",
        "contract",
        "internet_service",
        "support_calls"
    ]
].rename(columns={
    "monthly_fee": "monthly_charges"
})

sample = features.head(5)

predictions = model.predict(sample)

print("\nLOCAL PREDICTION TEST")
print("=====================")

print("\nInput:")
print(sample.to_string(index=False))

print("\nPredictions:")
print(predictions)

print("\nSUCCESS: Local predictions generated!")
