
from pathlib import Path
import json
import subprocess
import evidently

def git(*args):
    subprocess.run(["git", *args], check=True)

assert Path("data/churn_v1.csv").exists(), "Wrong project folder"
assert Path(".git").exists(), "Git repository not found"
assert subprocess.check_output(["git","branch","--show-current"],text=True).strip()=="main"
assert not subprocess.check_output(["git","diff","--cached","--name-only"]).strip(), "Existing staged changes"

for folder in ["drift","reports","monitoring"]:
    Path(folder).mkdir(exist_ok=True)

def save(name, content):
    Path(name).write_text(content, encoding="utf-8")

drift = '''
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

Path("drift_report.md").write_text("\\n".join(rows), encoding="utf-8")
print(*rows, sep="\\n")
'''

save("drift/drift_report.py", drift)
exec(drift)

print("DRIFT REPORT COMPLETED")

latency = 'histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{path="/predict"}[5m])))'

queries = [
("Requests per second",'sum(rate(http_requests_total{path="/predict"}[1m]))',"reqps"),
("P95 latency",latency,"s"),
("Error rate", ' (sum(rate(http_requests_total{path="/predict",status=~"5.."}[5m])) or vector(0)) / sum(rate(http_requests_total{path="/predict"}[5m]))',"percentunit"),
("Prediction distribution",'sum by (le) (rate(churn_prediction_probability_bucket[5m]))',"short")
]

ds={"type":"prometheus","uid":"${DS_PROMETHEUS}"}

dashboard={
"title":"AI381 Churn API Lab 5",
"uid":"ai381-lab5-final",
"schemaVersion":39,
"version":1,
"refresh":"10s",
"time":{"from":"now-15m","to":"now"},
"__inputs":[{
"name":"DS_PROMETHEUS",
"label":"Prometheus",
"type":"datasource",
"pluginId":"prometheus",
"pluginName":"Prometheus"
}],
"panels":[]
}

for i,(title,expr,unit) in enumerate(queries):
    heat=i==3
    dashboard["panels"].append({
        "id":i+1,
        "title":title,
        "type":"heatmap" if heat else "timeseries",
        "datasource":ds,
        "gridPos":{"x":12*(i%2),"y":9*(i//2),"w":12,"h":9},
        "targets":[{
            "refId":"A",
            "expr":expr,
            "format":"heatmap" if heat else "time_series",
            "legendFormat":"{{le}}" if heat else title,
            "datasource":ds
        }],
        "fieldConfig":{"defaults":{"unit":unit},"overrides":[]},
        "options":{"calculate":False} if heat else {}
    })

save("monitoring/dashboard.json",json.dumps(dashboard,indent=2))

print("DASHBOARD COMPLETED")

save("monitoring/slo-rules.yaml",'''
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: churn-api-slo
  namespace: churn
  labels:
    release: monitoring
spec:
  groups:
    - name: churn-api-slo
      rules:
        - record: churn:availability:ratio_5m
          expr: |
            sum(rate(http_requests_total{path="/predict",status!~"5.."}[5m]))
            / sum(rate(http_requests_total{path="/predict"}[5m]))
        - record: churn:latency_p95:5m
          expr: histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{path="/predict"}[5m])))
        - alert: ChurnApiAvailabilitySLOBreach
          expr: churn:availability:ratio_5m < 0.99
          for: 2m
          labels:
            severity: page
          annotations:
            summary: "Prediction availability below 99%"
        - alert: ChurnApiLatencySLOBreach
          expr: churn:latency_p95:5m > 0.3
          for: 2m
          labels:
            severity: ticket
          annotations:
            summary: "Prediction P95 exceeds 300 ms"
''')

save("SLO.md",'''
# Churn API Service Level Objectives

| Indicator | Target |
|---|---|
| Non-5xx prediction responses | At least 99% |
| P95 prediction latency | Below 300 ms |
| Measurement window | 5 minutes |
| Alert duration | 2 minutes |

Prometheus evaluates the recording and alert rules
defined in monitoring/slo-rules.yaml.

Investigate CPU utilization, pod readiness, recent
deployments and application errors when an alert fires.
Revert a faulty deployment through Git when appropriate.

These are configured objectives. Live compliance
requires monitoring evidence.
''')

print("SLO COMPLETED")

save("COST.md",'''
# Monthly Cost Comparison

Region: East US
Currency: USD
Monthly runtime: 730 hours

| Component | AKS | Container Apps |
|---|---:|---:|
| Two D2as v5 Linux nodes | $125.56 | $0 |
| Standard load balancer | $18.25 | Included |
| Basic monitoring | $0 incremental | $0 assumed |
| Estimated monthly subtotal | $143.81 | $0.00 |

## Assumptions

AKS uses the free management tier.
Compute is estimated at 2 x 730 x $0.086.
Load balancing assumes $0.025 per hour.
Prometheus and Grafana run on the existing nodes.

Container Apps uses Consumption with zero minimum replicas,
10,000 monthly requests and 10 active replica-hours at
0.5 vCPU and 1 GiB, assuming unused free grants.

The comparison excludes disks, public IP charges,
network transfer, paid logs, registry and taxes.

## Discussion

AKS provides Kubernetes control and supports GitOps
and custom monitoring for multiple services.

Container Apps is economical for intermittent workloads
because replicas can scale to zero.

For continuous traffic, compare actual utilization and
cold-start latency before selecting either platform.

This is a manual planning estimate, not an Azure invoice
or an exported calculator quotation.

## References

https://azure.microsoft.com/en-us/pricing/calculator/
https://azure.microsoft.com/en-us/pricing/details/load-balancer/
https://azure.microsoft.com/en-us/pricing/details/container-apps/
https://whichvm.com/azure/d2as-v5
''')

print("COST COMPLETED")

files=[
"drift/drift_report.py",
"reports/drift_report.html",
"drift_report.md",
"monitoring/dashboard.json",
"monitoring/slo-rules.yaml",
"SLO.md",
"COST.md"
]

for f in files:
    assert Path(f).stat().st_size > 0
    print("OK:",f)

git("add","-f",*files)
git("commit","-m","Complete Lab 5 drift dashboard SLO and cost analysis")
git("pull","--rebase","origin","main")
git("push","origin","main")

print("LAB 5 FILES PUSHED SUCCESSFULLY")
