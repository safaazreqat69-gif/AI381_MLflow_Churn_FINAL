# Simulated input drift
Reference 1200 rows vs 500 shifted requests (seed 7).

|Feature|Method|Score|Threshold|Drift|
|---|---|---:|---:|---|
|tenure_months|Wasserstein distance (normed)|1.0094|0.1|True|
|monthly_charges|Wasserstein distance (normed)|0.6107|0.1|True|
|contract|Jensen-Shannon distance|0.1272|0.1|True|
|internet_service|Jensen-Shannon distance|0.0030|0.1|False|
|support_calls|Jensen-Shannon distance|0.0478|0.1|False|

The simulation shortens tenure, raises charges and changes contract mix. Check data quality and performance on labeled examples before retraining.

[Evidently report](reports/drift_report.html)