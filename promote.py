import mlflow
from mlflow.tracking import MlflowClient

TRACKING_URI = "http://localhost:5001"
EXPERIMENT_NAME = "churn"
MODEL_NAME = "churn"
SLO_MS = 50.0

mlflow.set_tracking_uri(TRACKING_URI)
client = MlflowClient(tracking_uri=TRACKING_URI)
exp = client.get_experiment_by_name(EXPERIMENT_NAME)
if exp is None:
    raise RuntimeError("Run train.py first.")

runs = client.search_runs([exp.experiment_id],
                          order_by=["metrics.f1_new_customers DESC"])
runs = [r for r in runs if all(k in r.data.metrics for k in
        ("f1_overall", "f1_new_customers", "p95_latency_ms"))]
try:
    current = client.get_model_version_by_alias(MODEL_NAME, "champion")
    old_metrics = client.get_run(current.run_id).data.metrics
except Exception:
    current = None
    old_metrics = None

pool = [r for r in runs if r.data.metrics["p95_latency_ms"] <= SLO_MS]
if current:
    pool = [r for r in pool if r.info.run_id != current.run_id]
if not pool:
    raise RuntimeError("No eligible challenger meets the latency SLO.")

pool.sort(key=lambda r: (
    r.data.metrics["f1_new_customers"],
    r.data.metrics["f1_overall"],
    -r.data.metrics["p95_latency_ms"]
), reverse=True)
winner = pool[0]
m = winner.data.metrics

if old_metrics is not None:
    if m["f1_new_customers"] <= old_metrics.get("f1_new_customers", -1):
        raise RuntimeError("Promotion blocked: new-customer F1 did not improve.")
    if m["f1_overall"] < old_metrics.get("f1_overall", -1):
        raise RuntimeError("Promotion blocked: overall F1 regressed.")

try:
    client.get_registered_model(MODEL_NAME)
except Exception:
    client.create_registered_model(MODEL_NAME)

if current:
    client.set_registered_model_alias(MODEL_NAME, "previous_champion",
                                      str(current.version))

version = mlflow.register_model(f"runs:/{winner.info.run_id}/model", MODEL_NAME)
client.set_registered_model_alias(MODEL_NAME, "champion", str(version.version))
print("PROMOTED", winner.data.params.get("model"))
print("Version:", version.version)
print("Run ID:", winner.info.run_id)
print("Serving URI: models:/churn@champion")
