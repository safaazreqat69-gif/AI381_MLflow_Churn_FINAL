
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
