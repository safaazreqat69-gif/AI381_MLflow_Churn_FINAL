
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
