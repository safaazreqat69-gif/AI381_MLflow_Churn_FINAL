
from pathlib import Path

import numpy as np
import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

cols = "tenure_months monthly_charges contract internet_service support_calls".split()
ref = pd.read_csv("data/churn_v1.csv")[cols]
rng = np.random.default_rng(7)
cur = ref.sample(500, replace=True, random_state=7).reset_index(drop=True)
cur.tenure_months = (cur.tenure_months * .4).round().astype(int)
cur.monthly_charges = (cur.monthly_charges * 1.25 + rng.normal(0, 5, 500)).round(2)
cur.loc[rng.random(500) < .3, "contract"] = "month-to-month"

snap = Report([DataDriftPreset()]).run(reference_data=ref, current_data=cur)
Path("reports").mkdir(exist_ok=True)
snap.save_html("reports/drift_report.html")

rows = ["# Simulated input drift", f"Reference {len(ref)} rows vs 500 shifted requests (seed 7).", "", "|Feature|Method|Score|Threshold|Drift|","|---|---|---:|---:|---|"]

for m in snap.dict()["metrics"]:
    c = m["config"]
    if "column" in c:
        v, t = m["value"], c["threshold"]
        rows.append(f"|{c['column']}|{c['method']}|{v:.4f}|{t}|{v > t}|")

assert len(rows) == 10
rows += ["", "The simulation shortens tenure, raises charges and changes contract mix. Check data quality and performance on labeled examples before retraining.", "", "[Evidently report](reports/drift_report.html)"]

Path("drift_report.md").write_text("\n".join(rows), encoding="utf-8")
print(*rows, sep="\n")
