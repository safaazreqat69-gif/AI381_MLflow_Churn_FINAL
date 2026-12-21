# Drift measurement – method and evidence

The current `drift_report.md` correctly states that numeric drift has not yet been quantified. Do not claim a measured drift result without a reference dataset and a later/current dataset.

For this churn project, compare the same five model features in both datasets:
- `tenure_months`
- `monthly_charges`
- `contract`
- `internet_service`
- `support_calls`

Recommended method:
1. Use the training/reference split as the baseline.
2. Use a later evaluation or production-like sample as the current dataset.
3. Ensure both files use the same units, feature names, and preprocessing.
4. Calculate Population Stability Index (PSI) per feature.
5. Report sample sizes, missing-value handling, binning, each PSI, and the interpretation.
6. PSI bands used in this project: below 0.10 = low; 0.10–0.25 = investigate; 0.25 or above = significant.

The existing `data/churn_v1.csv` and `data/churn_v2.csv` may be suitable only if their roles and feature distributions are confirmed. Do not call a training-vs-evaluation comparison production drift unless the instructor accepts that as a proxy.
