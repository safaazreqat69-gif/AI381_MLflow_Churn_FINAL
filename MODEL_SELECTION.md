# MODEL_SELECTION – Customer Churn

## Data protocol
- `data/churn_v1.csv` (1,200 rows) is the training dataset.
- `data/churn_v2.csv` (1,500 rows) is held out as a separate evaluation dataset.
- The v1 column `monthly_charges` and v2 column `monthly_fee` are harmonized to `monthly_charges`.
- `customer_id` is excluded from model features.
- Positive class: `churn = 1`.
- Important slice: new customers with `tenure_months <= 12`.
- Target P95 latency SLO: 50 ms, following the Topic 5 worked example.

## Dataset fingerprints
- v1 SHA-256: `76a6447e764b80e9b6b80aba1f294d96fab68f79e608c78e2a7af09ae6ea91fa`
- v2 SHA-256: `ed1bb3ea36ee5a65ff087b061af6df35001a3617b77dcc448ae81a4de541d37d`

## Offline reference results
These are local reference measurements from the supplied CSVs, with v1 used for training and v2 used for evaluation. Your MLflow run values may differ slightly because latency is machine-dependent.

| Candidate | F1 overall | F1 new customers | P95 latency (ms) | Size (KB) |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.5381 | 0.6507 | 3.97 | 4.42 |
| Random Forest | 0.4957 | 0.6186 | 75.38 | 3605.21 |
| Gradient Boosting | 0.4449 | 0.5714 | 4.18 | 101.23 |

## Selection
Logistic Regression is the preferred candidate in this evaluation:
- Highest overall F1 and highest F1 on the new-customer slice.
- P95 latency is below the 50 ms SLO.
- Smallest serialized model size.

Random Forest does not meet the 50 ms SLO in the offline reference measurement. Gradient Boosting meets the latency SLO but has lower F1 scores.

## Limitations
These are supplied course datasets with different versions and a renamed monthly-charge field. This experiment treats v1 as training data and v2 as a separate evaluation set; it does not assume the two files are interchangeable rows. The local latency measurement is not a production-serving benchmark.
