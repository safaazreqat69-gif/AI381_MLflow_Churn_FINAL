# Customer Churn Model Lineage

## Data
- Training dataset: `data/churn_v1.csv`
- Evaluation dataset: `data/churn_v2.csv`
- v1 SHA-256: `76a6447e764b80e9b6b80aba1f294d96fab68f79e608c78e2a7af09ae6ea91fa`
- v2 SHA-256: `ed1bb3ea36ee5a65ff087b061af6df35001a3617b77dcc448ae81a4de541d37d`
- Combined fingerprint (hash of the two SHA values): `62c7cb0eeff3c97ce0143d5b888725978d32f5f8207219bf36744068c45ff6ea`

## Features and slice
Features: tenure_months, monthly_charges, contract, internet_service, support_calls.
Customer ID is excluded. New-customer slice: tenure_months <= 12.

## Tracking
- MLflow experiment: `churn`
- Tracking URI: `http://localhost:5001`
- Docker image: `ghcr.io/mlflow/mlflow:v3.6.0`

## Model lineage
Each run logs the two dataset hashes, model parameters, evaluation metrics, model artifact,
and MLflow run ID. Registry versions and aliases are available in the MLflow UI.
After running the churn workflow, update this file with the actual churn champion version
and its run ID. The earlier Breast Cancer registry versions are a separate experiment and
must not be presented as churn model lineage.

## Source control
Record the final local Git commit SHA after adding this churn implementation.

## Deployed Churn Champion

- Registered model: churn
- Champion alias: champion
- Champion version: 1
- Champion run ID: 8dd29a9c05564723a8d2bf515786ad6a
- Model status: READY
- Serving URI: models:/churn@champion

## Promotion Validation

- Promotion gate: PASS
- Negative promotion test: PASS (bad candidate rejected)
- Champion remained unchanged after negative test.
- P95 latency SLO: 50 ms

## Rollback

- Previous champion alias: Not available.
- Reason: Version 1 was the initial deployment.
- Rollback has not been executed.


## Git Implementation Commit

- Initial implementation commit:
  `4580cdefa5b872171882c353a979b7a73ef66c9d`
- Branch: master
- Repository: Local Git repository
