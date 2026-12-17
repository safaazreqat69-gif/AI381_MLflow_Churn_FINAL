# Churn API SLO

- Availability target: 99% over 30 days.
- Prediction latency target: P95 below 250 ms.
- Warning alert: P95 exceeds 250 ms for 5 minutes.
- Critical alert: fewer than 2 available replicas for 5 minutes.

Metrics are exposed through /metrics.
These are project targets, not verified 30-day production measurements.
