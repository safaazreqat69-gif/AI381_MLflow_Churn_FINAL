# AI381 – One-Page Project Proposal

## Title
Customer Churn Experiment Tracking and Governed Model Promotion with MLflow

## Problem
Customer churn prediction helps identify customers who may discontinue a service. Model
selection must consider not only overall performance but also performance for new
customers, inference latency, and model size.

## Data
Two supplied course datasets are used. `churn_v1.csv` (1,200 rows) is the training
dataset and `churn_v2.csv` (1,500 rows) is a separate evaluation dataset. The monthly
charge field is harmonized because it is named `monthly_charges` in v1 and `monthly_fee`
in v2. Customer ID is excluded from model inputs.

## Method
Train Logistic Regression, Random Forest, and Gradient Boosting. Log parameters, F1
overall, F1 for new customers (tenure <= 12 months), P95 single-row inference latency,
model size, data hashes, and model artifacts in MLflow.

## SLO and promotion policy
The target P95 latency is <= 50 ms, matching the Topic 5 worked example. Promote only
a candidate that meets the latency SLO, improves F1 on new customers, and does not
regress overall F1 relative to the current champion.

## Roles
Individual submission: one student is responsible for data preparation, model training,
evaluation, MLflow tracking, registry management, documentation, and demonstration.

## Deliverables
Three tracked candidate runs, MODEL_SELECTION.md, MLflow Model Registry with a champion
alias, promotion gate, rollback script, lineage documentation, and evidence screenshots.
