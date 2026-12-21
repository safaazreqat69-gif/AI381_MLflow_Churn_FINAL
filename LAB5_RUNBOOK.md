# AI381 Lab 5 – Runbook and Evidence Checklist

This runbook describes the intended local Minikube setup. Run commands only after Docker Engine and Minikube are healthy.

## Assumptions
- API namespace: `churn`
- Monitoring namespace: `monitoring`
- Deployment and Service: `churn-api`
- HPA: `churn-api`
- Prometheus release label: `release: monitoring`

Check the Argo CD Application destination namespace before applying anything. If Argo CD already owns these manifests, commit changes and sync through Argo CD rather than applying conflicting copies manually.

## Start and verify
```powershell
docker info
minikube status
minikube start --driver=docker
kubectl config use-context minikube
kubectl get nodes
kubectl get pods -A
```
If startup fails, capture the complete error and inspect `minikube logs --problems`. Do not run `minikube delete` as a troubleshooting shortcut.

## Check Kubernetes and Argo CD
```powershell
kubectl get applications -A
kubectl get deploy,svc,hpa -n churn
kubectl get pods -n churn -o wide
```

## Prometheus discovery
The API exposes metrics at `/metrics`. The ServiceMonitor in this pack expects the Service to have label `app: churn-api` and named port `http`. The replacement `deploy/service.yaml` adds those fields.

Before applying monitoring resources, verify the Prometheus Operator CRDs:
```powershell
kubectl get crd servicemonitors.monitoring.coreos.com prometheusrules.monitoring.coreos.com
```
Then, after confirming namespaces and release labels:
```powershell
kubectl apply -f monitoring/churn-api-servicemonitor.yaml
kubectl apply -f monitoring/churn-api-alerts.yaml
```
Verify the target is UP in Prometheus and the rules are loaded. A YAML file existing in GitHub is not proof of live monitoring.

## k6 load test
The script posts valid customer records to `/predict`, ramps to 35 virtual users, and writes `loadtest/summary.json`.
For an in-cluster run, use the service DNS name including port 8000:
```powershell
$env:URL = "http://churn-api.churn.svc.cluster.local:8000"
k6 run loadtest/k6.js
```
For a host-side run, set URL to the actual reachable NodePort or port-forward address. Do not assume `127.0.0.1:8000` works unless port-forwarding is active.

## HPA verification
```powershell
kubectl get hpa -n churn -w
kubectl top pods -n churn
kubectl get deployment churn-api -n churn
```
HPA requires Metrics Server and CPU requests. A scaling event is proven only by observing replica counts change under load. Record before, peak, and after replica counts.

## Evidence to save
- `kubectl get nodes`
- `kubectl get pods -A`
- HPA before/during/after load
- Prometheus target and alert-rule pages
- Grafana dashboard under load
- k6 terminal output and `loadtest/summary.json`
- Argo CD healthy / failed rollout / recovered states

## Truthful reporting
SLO values are targets, not proof of a 30-day production SLO. Numeric drift is not established until reference and current datasets are compared. Cost is a planning estimate, not an Azure invoice. State these limitations in the video.
