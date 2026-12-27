# AI381 — Customer Churn MLOps and LLM Agent

This repository contains the customer-churn ML service and its MLOps work, followed by a Lab 6 LLM-agent extension. Work is organized by lab so the original churn/MLOps implementation remains distinguishable from the LLM extension.

## Project overview

- **Base service:** FastAPI customer-churn prediction API.
- **Experiment tracking:** MLflow experiments, candidate comparison, promotion gate, model registry and lineage.
- **Deployment and operations:** Docker/Minikube deployment, Kubernetes resources, Prometheus/Grafana monitoring, SLO rules and drift analysis.
- **Lab 6 extension:** bilingual retrieval-augmented assistant, guarded LLM interactions, an explicit churn-prediction tool, golden-set evaluation, and LLM gateway metrics.

## Lab 6 — LLM and Agent Extension

### Architecture

```text
User question
    |
    v
Input guardrails
(length, PII, prompt-injection checks; English and Arabic)
    |
    v
Agent
    |-------------------------------|
    |                               |
    v                               v
Knowledge retrieval             Churn intent detector
(RAG over project docs)             |
    |                               v
    v                         predict_churn tool
LLM response                        |
    |                               v
    |                         FastAPI churn API
    |                               |
    |-------------------------------|
                    |
                    v
          Answer with retrieved
          source / prediction result
```

The local model used for the recorded checks is **Qwen 2.5 3B** through Ollama and an OpenAI-compatible gateway.

### Implemented capabilities

- Retrieval-based answers grounded in the Wadi Telecom knowledge documents.
- English and Arabic question handling and retrieval tests.
- Input length limits and detection of email addresses, payment-card-like numbers, Jordanian phone numbers and 10-digit national IDs.
- English and Arabic prompt-injection pattern checks.
- Refusal before model invocation when an input fails guardrails.
- Explicit intent routing to the `predict_churn` function; the tool validates the customer fields and calls the existing churn API.
- MLflow tracing hooks for agent, retriever and tool spans.
- A lightweight OpenAI-compatible gateway exposing Prometheus metrics for request counts, prompt tokens, generation tokens, request latency and time-to-first-token.
- A golden evaluation dataset and an LLM-as-judge evaluation runner.
- A GitHub Actions evaluation workflow for RAG and refusal cases. Tool cases are run locally because the CI runner cannot reach the developer's local Kubernetes service.

### Evaluation evidence

The committed golden set contains **20 cases**:
- 12 RAG questions
- 5 churn-tool questions
- 3 refusal questions
- 14 English and 6 Arabic cases

Recorded local verification:
- LLM unit tests: **23 passed**
- Full project test suite: **32 passed**
- RAG + refusal evaluation: **15/15 exact matches**, with the local judge scoring 1.0 for each recorded case
- Churn-tool evaluation: **5 cases passed** in the local environment
- Ruff lint: passed locally
- The evaluation JSON reports are stored under `reports/llm_eval*.json`.

These are local test results, not a claim that every GitHub Actions check is green. Check the Actions tab for the latest CI status before submission.

### Run locally (PowerShell)

Start Ollama and make sure the model is available:

```powershell
ollama pull qwen2.5:3b
python -m llm.gateway  # leave this terminal running
```

From the repository root, configure the local endpoints (adjust ports if your services use different ports):

```powershell
$env:LLM_BASE_URL = "http://127.0.0.1:8001/v1"
$env:LLM_MODEL = "qwen2.5:3b"
$env:LLM_API_KEY = "none"
$env:CHURN_API_URL = "http://127.0.0.1:18000"
```

Run tests and evaluations:

```powershell
.\.venv\Scripts\python.exe -m pytest .\llm\tests -q
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m llm.eval.run_eval --types rag,refusal --threshold 0.7 --out reports/llm_eval_rag_refusal.json
.\.venv\Scripts\python.exe -m llm.eval.run_eval --types tool --threshold 0.7 --out reports/llm_eval_tool.json
```

The tool evaluation requires the churn API to be reachable through `CHURN_API_URL`. Do not publish API keys or local `.env` files.

### LLM gateway and benchmark

The gateway's `/metrics` endpoint exposes:
- `llm_requests_total`
- `llm_prompt_tokens_total`
- `llm_generation_tokens_total`
- `llm_request_latency_seconds`
- `llm_time_to_first_token_seconds`

See [COST.md](COST.md) for paired measurements. The [Grafana capture](Screenshots/Lab6/graphs.png) shows a local Docker Prometheus instance scraping the gateway every 5 seconds through host.docker.internal:8001. The Lab 5 cluster was offline. For Minikube, use monitoring/values-llm.yaml and import [the combined dashboard](monitoring/dashboard.json), selecting Prometheus.

### Agent evidence

The [full run](reports/llm_eval.json) scored 20/20 on substring matching and 1.0 on the normalized judge metric. Separate subset reports reflect earlier runs. A match on "0." alone cannot establish a real API call. The [tool span](Screenshots/Lab6/tool.png) and [agent response](Screenshots/Lab6/agent.json) show the returned probability of 0.827. The [bilingual examples](Screenshots/Lab6/examples.json) also show input rejections.

A fresh MLflow store recorded the [agent trace](Screenshots/Lab6/agenttrace.png), [model messages](Screenshots/Lab6/usage.png) and [usage attributes](Screenshots/Lab6/tokens.png). The two calls used 528 + 60 and 617 + 39 tokens respectively, or 1,244 total. Start an MLflow server on port 5001, set MLFLOW_TRACKING_URI to http://127.0.0.1:5001 and run the q13 prompt from the golden set with python -m llm.agent.

### Evaluation gate

CI checks retrieval and refusal cases at 0.70. This allows occasional variations in phrasing while blocking a drop below 70% in either metric. The [negative control](https://github.com/safaazreqat69-gif/AI381_MLflow_Churn_FINAL/actions/runs/52135974295) simulates a mismatch in a temporary copy of three refusal cases. Two matches out of three fall below 0.99. The original golden set is unchanged.

## Base churn MLOps work (Labs 1–5)

The repository also retains the original churn prediction service and MLOps deliverables:
- training and model comparison
- MLflow tracking and model promotion/registry
- API and Docker packaging
- Minikube/Kubernetes deployment resources
- Prometheus/Grafana monitoring and SLO rules
- drift analysis, cost discussion and operational runbook

See `MODEL_SELECTION.md`, `LINEAGE.md`, `MODEL_CARD.md`, `SLO.md`, `DRIFT_METHOD.md`, `COST.md` and `LAB5_RUNBOOK.md` for the corresponding details.

## Repository layout

- `llm/agent.py` — agent orchestration and churn-tool routing
- `llm/guardrails.py` — PII and prompt-injection checks
- `llm/retrieval.py` — knowledge retrieval
- `llm/gateway.py` — OpenAI-compatible proxy and Prometheus metrics
- `llm/eval/golden.jsonl` — 20-case evaluation set
- `llm/eval/run_eval.py` — exact-match and LLM-as-judge evaluator
- `llm/benchmark.py` — latency and throughput benchmark
- `llm/tests/` — agent and guardrail tests
- `.github/workflows/llm-eval.yml` — CI evaluation gate
- `reports/llm_eval*.json` — committed local evaluation reports

## Submission reminders

1. Submit the repository branch required by the instructor and verify the latest GitHub Actions results.
2. Include the required report and a short demo/video if requested by the course instructions.
3. Demonstrate one grounded RAG question, one Arabic question, one refused prompt-injection attempt, and one churn prediction using the tool.
4. Show the evaluation summary and gateway metrics.
5. Do not claim that local evaluation, MLflow logging, cloud deployment or GitHub CI succeeded unless the corresponding evidence is available.
