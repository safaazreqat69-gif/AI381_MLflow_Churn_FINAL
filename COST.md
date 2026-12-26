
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

## Lab 6 – LLM Benchmark and Cost Analysis

### Benchmark Environment

The cloud-size configuration was simulated locally using Docker Desktop.

- Model: Qwen 2.5 3B (Q4_K_M)
- Runtime: Ollama
- CPU limit: 2 vCPU
- Memory limit: 4 GiB
- Benchmark endpoint: localhost:8012
- Laptop benchmark: Local Ollama gateway

### Performance Comparison

| Metric | Laptop | Cloud-size |
|---|---:|---:|
| CPU | Host CPU | 2 vCPU |
| RAM | Host memory | 4 GiB |
| TTFT median, concurrency 1 | 2.14 s | 0.49 s |
| TTFT worst, concurrency 1 | 2.16 s | 0.49 s |
| Throughput, concurrency 1 | 19.9 tokens/s | 2.2 tokens/s |

Note: The laptop and cloud-size benchmark runs used different request and token settings. The results are indicative, not a controlled performance comparison. The cloud-size run used one request per concurrency level, so concurrency 4 was not independently validated.

### Cost per Million Generated Tokens

For an illustrative hourly compute price of $0.216:

Formula:

Cost per million tokens =
(Hourly cost / (Tokens per second × 3600)) × 1,000,000

| Environment | Throughput | Assumed hourly cost | Cost per 1M tokens |
|---|---:|---:|---:|
| Laptop reference | 19.9 tokens/s | $0.216 | $3.02 |
| Cloud-size simulation | 2.2 tokens/s | $0.216 | $27.27 |

These are illustrative estimates, not actual Azure invoices or verified Azure Container Apps prices. The same hourly rate is assumed for both environments solely to isolate the throughput effect.

### Discussion

The laptop benchmark achieved higher measured throughput in these runs. The cloud-size configuration had lower time to first token, but substantially lower throughput.

The constrained CPU and memory configuration limits parallel inference performance. Increasing CPU resources or using GPU acceleration could improve throughput, but would increase infrastructure cost.

Actual deployment costs depend on the selected Azure region, compute configuration, active hours, storage, networking and monitoring.

