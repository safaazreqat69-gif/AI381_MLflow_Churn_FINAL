# Cost estimate guide – AKS comparison

The current `COST.md` records the incremental cost of the local Minikube lab as zero and explicitly excludes electricity, hardware, internet, and subscriptions. That is appropriate for the local setup but is not an AKS price quote.

For a defensible AKS estimate, state region, currency, month length, uptime, node VM SKU/count, managed disk size/type, load balancer/public IP, outbound bandwidth, Log Analytics ingestion/retention, container registry, and any support tier. Use the official Azure Pricing Calculator for the selected region and record the date and assumptions.

Monthly estimate formula:
`AKS management tier + (node hourly price × node count × hours) + disks + load balancer/IP + outbound data + monitoring/log ingestion + registry`.

Do not put invented dollar figures into the report. If no Azure deployment was provisioned, label the AKS figure as an estimate and the local-lab cost as the only measured/known cost.
