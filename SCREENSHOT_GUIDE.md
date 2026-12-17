# Screenshot guide for the corrected churn lab

The old evidence PDF belongs to the earlier Breast Cancer experiment and must not be used
as evidence for this churn version. After running the churn scripts, capture fresh images:

1. `01_churn_three_runs.png` – MLflow experiment `churn`, showing the three model runs.
2. `02_churn_metrics.png` – F1 overall, F1 new customers, P95 latency, model size.
3. `03_churn_registry.png` – registered model `churn` and its `@champion` alias.
4. `04_churn_promotion_gate.png` – output of `python promotion_gate.py`.
5. `05_churn_verify_registry.png` – output of `python verify_registry.py`.

Use Win+Shift+S on Windows. Save images in a folder named `Screenshots`.
