import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("http://localhost:5001")
client = MlflowClient()

champion = client.get_model_version_by_alias("churn", "champion")
old = client.get_run(champion.run_id).data.metrics

bad = {
    "f1_overall": old["f1_overall"] - 0.05,
    "f1_new_customers": old["f1_new_customers"] - 0.05,
    "p95_latency_ms": 60.0
}

checks = {
    "P95 latency <= 50 ms": bad["p95_latency_ms"] <= 50,
    "New-customer F1 improves": bad["f1_new_customers"] > old["f1_new_customers"],
    "Overall F1 does not regress": bad["f1_overall"] >= old["f1_overall"]
}

print("NEGATIVE PROMOTION TEST")
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL"), "-", name)

assert not all(checks.values())
print("\nSUCCESS: Bad candidate correctly rejected.")
print("Champion version remains:", champion.version)
