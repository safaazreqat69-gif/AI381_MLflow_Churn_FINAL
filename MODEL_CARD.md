# Model Card – Customer Churn

## Model
Customer churn binary classifier. The positive class is `churn=1`.

## Intended use
Educational demonstration of churn-risk classification, experiment tracking, model
comparison, model registry, and promotion governance. It is not a guarantee that a
customer will churn and should not be used as the sole basis for adverse customer actions.

## Data
- Training: `churn_v1.csv`
- Evaluation: `churn_v2.csv`
- Features: tenure months, monthly charges, contract, internet service, support calls.
- Customer ID is excluded from model features.
- Important slice: customers with tenure <= 12 months.

## Candidate algorithms
Logistic Regression, Random Forest, Gradient Boosting.

## Reference performance
Logistic Regression: overall F1 0.5381; new-customer F1 0.6507;
local P95 latency 3.97 ms; serialized size 4.42 KB.

## Limitations
The model is evaluated on the supplied v2 dataset only. Performance may change on future
customers, different populations, or production traffic. Latency is a local measurement.
Monitor drift and per-slice performance before any real deployment.
