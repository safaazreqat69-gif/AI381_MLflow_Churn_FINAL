# AI381 Topic 5 – Customer Churn with MLflow

This package uses the two supplied course datasets:
- `data/churn_v1.csv`: training data (1,200 rows)
- `data/churn_v2.csv`: separate evaluation data (1,500 rows)

The scripts harmonize `monthly_charges` / `monthly_fee`, exclude `customer_id` from
features, and define new customers as `tenure_months <= 12`.

## Setup
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
docker compose up -d
```
Open http://localhost:5001.

## Train three candidates
```powershell
python train.py
```
This logs Logistic Regression, Random Forest, and Gradient Boosting to experiment `churn`.
It creates `model_comparison.csv` and logs parameters, metrics, data hashes, signature,
and model artifacts.

## Gate and promotion
```powershell
python promotion_gate.py
```
The gate is read-only. If the candidate is eligible and reviewed, run:
```powershell
python promote.py
```
Then verify:
```powershell
python verify_registry.py
```
Rollback only when intentionally required:
```powershell
python rollback.py
```

SLO: P95 <= 50 ms, following the Topic 5 worked example. The gate also requires new-customer
F1 improvement and no overall-F1 regression once a champion exists.

Note: The scripts have been syntax-checked in the prepared package, but must be run in
the user's local Python environment against the user's live MLflow server to create the
actual churn experiment and registry entries. The earlier Breast Cancer registry is
separate and is not the churn deliverable.
