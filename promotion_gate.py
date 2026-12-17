import mlflow
from mlflow.tracking import MlflowClient

TRACKING_URI = "http://localhost:5001"
EXPERIMENT_NAME = "churn"
MODEL_NAME = "churn"
SLO_MS = 50.0

mlflow.set_tracking_uri(TRACKING_URI)
client = MlflowClient(tracking_uri=TRACKING_URI)

experiment = client.get_experiment_by_name(EXPERIMENT_NAME)
if experiment is None:
    raise RuntimeError("Run train.py first; experiment 'churn' was not found.")

runs = client.search_runs(
    [experiment.experiment_id],
    order_by=["metrics.f1_new_customers DESC"]
)
candidates = [
    r for r in runs
    if all(k in r.data.metrics for k in
           ("f1_overall", "f1_new_customers", "p95_latency_ms"))
]
if not candidates:
    raise RuntimeError("No complete churn candidate runs found.")

try:
    champion = client.get_model_version_by_alias(MODEL_NAME, "champion")
    old = client.get_run(champion.run_id).data.metrics
except Exception:
    champion = None
    old = None

# Best eligible challenger, excluding the currently deployed run.
pool = [r for r in candidates if champion is None or r.info.run_id != champion.run_id]
pool = [r for r in pool if r.data.metrics["p95_latency_ms"] <= SLO_MS]
if not pool:
    print("BLOCKED: no challenger meets the 50 ms latency SLO.")
    raise SystemExit(1)

pool.sort(key=lambda r: (
    r.data.metrics["f1_new_customers"],
    r.data.metrics["f1_overall"],
    -r.data.metrics["p95_latency_ms"]
), reverse=True)
challenger = pool[0]
m = challenger.data.metrics

checks = {
    "P95 latency <= 50 ms": m["p95_latency_ms"] <= SLO_MS,
    "New-customer F1 improves": (
        True if old is None else
        m["f1_new_customers"] > old.get("f1_new_customers", -1)
    ),
    "Overall F1 does not regress": (
        True if old is None else
        m["f1_overall"] >= old.get("f1_overall", -1)
    )
}
print("PROMOTION GATE (read-only)")
for label, passed in checks.items():
    print(("PASS" if passed else "FAIL"), "-", label)
if all(checks.values()):
    print("ELIGIBLE challenger run:", challenger.info.run_id)
    print("Run promote.py only after reviewing the candidate.")
else:
    print("BLOCKED: current champion remains unchanged.")
