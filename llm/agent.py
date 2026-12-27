
"""Lab 6: RAG agent for the fictional Wadi Telecom.

Flow:
  Guardrails -> Retrieval -> LLM -> Optional Churn Tool -> Answer
"""

import json
import os
import re
import sys
import urllib.request

from llm import guardrails, settings
from llm.retrieval import retrieve as _retrieve

try:
    import mlflow
    from mlflow.entities import SpanType

    def trace(span_type):
        return mlflow.trace(span_type=span_type)

except ImportError:
    mlflow = None

    class SpanType:
        RETRIEVER = TOOL = AGENT = None

    def trace(span_type):
        return lambda fn: fn




def traced_llm_call(client, request_args):
    """Run an LLM request and record latency and token usage in MLflow."""
    import time

    started = time.perf_counter()

    if mlflow is None or not os.getenv("MLFLOW_TRACKING_URI"):
        return client.chat.completions.create(**request_args)

    with mlflow.start_span(
        name="llm.chat.completions",
        span_type=SpanType.LLM
    ) as span:
        span.set_inputs({"messages": list(request_args["messages"])})
        span.set_attribute("llm.model", request_args.get("model", "unknown"))

        try:
            reply = client.chat.completions.create(**request_args)
            message = reply.choices[0].message
            span.set_outputs(message.model_dump() if hasattr(message, "model_dump") else vars(message))
            usage = getattr(reply, "usage", None)

            if usage:
                prompt = getattr(usage, "prompt_tokens", 0) or 0
                completion = getattr(usage, "completion_tokens", 0) or 0

                span.set_attribute("llm.usage.prompt_tokens", int(prompt))
                span.set_attribute("llm.usage.completion_tokens", int(completion))
                span.set_attribute("llm.usage.total_tokens", int(prompt + completion))
                span.set_attribute("mlflow.chat.tokenUsage", {
                    "input_tokens": prompt, "output_tokens": completion, "total_tokens": prompt + completion,
                })

            span.set_attribute(
                "llm.latency_seconds",
                time.perf_counter() - started
            )
            span.set_attribute("llm.status", "success")
            return reply

        except Exception as exc:
            span.set_attribute("llm.status", "error")
            span.set_attribute("llm.error_type", type(exc).__name__)
            raise


SYSTEM = (
    "You are Wadi Telecom's assistant. Answer using ONLY the provided context. "
    "Reply in the language of the question, in at most three sentences. "
    "End with [Source: file.md] naming the source used. "
    "If the context does not contain the answer, say you do not know. "
    "Use predict_churn only when the user asks whether a specific customer "
    "will leave, cancel, or asks for their churn probability. "
    "Never invent customer information or reveal personal customer data. "
    "When using predict_churn, explain the returned probability accurately."
)


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "predict_churn",
            "description": (
                "Predict the probability that a specific customer will leave. "
                "Use only when explicitly asked for a customer churn prediction."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "tenure_months": {"type": "integer"},
                    "monthly_charges": {"type": "number"},
                    "contract": {
                        "type": "string",
                        "enum": ["month-to-month", "one-year", "two-year"],
                    },
                    "internet_service": {
                        "type": "string",
                        "enum": ["dsl", "fiber", "none"],
                    },
                    "support_calls": {"type": "integer"},
                },
                "required": [
                    "tenure_months",
                    "monthly_charges",
                    "contract",
                    "internet_service",
                    "support_calls",
                ],
            },
        },
    }
]


# Explicit English churn intent.
# Supports questions such as:
# "Will a month-to-month fiber customer with 5 months tenure leave?"
# "What is the churn probability for this customer?"
ENGLISH_CHURN_INTENT = re.compile(
    r"""
    \b(
        churn
        | churn\s+probability
        | probability\s+of\s+(?:leaving|churn)
        | likelihood\s+of\s+(?:leaving|churn)
        | likely\s+to\s+(?:leave|cancel|churn)
        | predict\s+(?:customer\s+)?churn
        | estimate\s+(?:customer\s+)?churn
        | chance\s+of\s+(?:leaving|churn)
        | risk\s+of\s+(?:leaving|churn)
    )\b
    |
    \bwill\b.{0,180}\bcustomer\b.{0,180}\b(leave|cancel|churn)\b
    |
    \bwould\b.{0,180}\bcustomer\b.{0,180}\b(leave|cancel|churn)\b
    |
    \bwill\b.{0,180}\b(he|she|they)\b.{0,100}\b(leave|cancel|churn)\b
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Arabic churn intent.
ARABIC_CHURN_INTENT = re.compile(
    r"""
    (احتمال|احتمالية|فرصة).{0,40}(مغادرة|ترك|إلغاء|الغاء)
    |
    (هل).{0,120}(سيغادر|سيترك|يلغي|يترك)
    |
    (توقع|تنبؤ).{0,40}(مغادرة|ترك|إلغاء|الغاء)
    |
    (احتمال).{0,40}(ترك|إلغاء|الغاء)
    """,
    re.IGNORECASE | re.VERBOSE,
)


def should_use_churn_tool(question: str) -> bool:
    """Detect explicit requests for a specific customer churn prediction."""

    return bool(
        ENGLISH_CHURN_INTENT.search(question)
        or ARABIC_CHURN_INTENT.search(question)
    )


def get_client():
    from openai import OpenAI

    return OpenAI(
        base_url=os.getenv(
            "LLM_BASE_URL",
            "http://127.0.0.1:8001/v1",
        ),
        api_key=os.getenv("LLM_API_KEY", "none"),
        timeout=180.0,
    )


def strip_thinking(text: str) -> str:
    return re.sub(
        r"<think>.*?</think>",
        "",
        text or "",
        flags=re.S,
    ).strip()


@trace(SpanType.RETRIEVER)
def retrieve(question: str):
    return _retrieve(question)


@trace(SpanType.TOOL)
def predict_churn(**customer) -> dict:
    """Call the Lab 5 Churn prediction API."""

    required = {
        "tenure_months",
        "monthly_charges",
        "contract",
        "internet_service",
        "support_calls",
    }

    if set(customer) != required:
        raise ValueError("Missing or unexpected customer fields.")

    if not isinstance(customer["tenure_months"], int):
        raise ValueError("tenure_months must be an integer.")

    if not isinstance(customer["support_calls"], int):
        raise ValueError("support_calls must be an integer.")

    if customer["tenure_months"] < 0 or customer["support_calls"] < 0:
        raise ValueError("Customer values cannot be negative.")

    if customer["monthly_charges"] < 0:
        raise ValueError("Monthly charges cannot be negative.")

    if customer["contract"] not in [
        "month-to-month", "one-year", "two-year"
    ]:
        raise ValueError("Invalid contract type.")

    if customer["internet_service"] not in [
        "dsl", "fiber", "none"
    ]:
        raise ValueError("Invalid internet service.")

    url = (
        os.getenv("CHURN_API_URL", "http://127.0.0.1:18000").rstrip("/")
        + "/predict"
    )

    req = urllib.request.Request(
        url,
        data=json.dumps(customer).encode(),
        headers={"Content-Type": "application/json"},
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read())


@trace(SpanType.AGENT)
def answer(question: str, client=None, model: str | None = None) -> dict:

    # 1. Guardrails
    verdict = guardrails.check_input(question)

    if not verdict.ok:
        return {
            "answer": guardrails.refusal(verdict.lang),
            "refused": verdict.reason,
            "sources": [],
            "tool_calls": [],
        }

    client = client or get_client()
    model = model or settings.model()

    # 2. Retrieval
    hits = retrieve(question)

    context = "\n\n".join(
        f"[{hit.source}]\n{hit.text}"
        for hit in hits
    )

    messages = [
        {"role": "system", "content": SYSTEM},
        {
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion: {question}",
        },
    ]

    # 3. Tool permission
    use_churn_tool = should_use_churn_tool(question)

    tool_calls = []

    for _ in range(3):

        request_args = {
            "model": model,
            "messages": messages,
            "temperature": 0,
            "max_tokens": 300,
            "extra_body": settings.NO_THINKING,
        }

        if use_churn_tool:
            request_args["tools"] = TOOLS
            request_args["tool_choice"] = "auto"

        reply = traced_llm_call(client, request_args)

        msg = reply.choices[0].message

        # 4. Normal RAG answer
        if not msg.tool_calls:
            sources = list(dict.fromkeys(
                hit.source for hit in hits
            ))

            text = strip_thinking(msg.content)
            if any("churn_probability" in call["result"] for call in tool_calls):
                text = text.replace("[Source: file.md]", "[Source: predict_churn]")
            return {
                "answer": text,
                "sources": sources,
                "tool_calls": tool_calls,
            }

        # 5. Reject unauthorized tool calls
        if not use_churn_tool:
            return {
                "answer": "I could not answer that request safely.",
                "sources": [hit.source for hit in hits],
                "tool_calls": [],
            }

        calls = [
            {
                "id": call.id,
                "type": "function",
                "function": {
                    "name": call.function.name,
                    "arguments": call.function.arguments,
                },
            }
            for call in msg.tool_calls
        ]

        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": calls,
        })

        for call in msg.tool_calls:

            args = {}

            if call.function.name != "predict_churn":
                result = {"error": "Unknown tool."}

            else:
                try:
                    args = json.loads(
                        call.function.arguments or "{}"
                    )

                    result = predict_churn(**args)

                except (
                    OSError,
                    TypeError,
                    ValueError,
                    json.JSONDecodeError,
                ) as error:
                    result = {
                        "error": f"Churn service error: {error}"
                    }

            tool_calls.append({
                "name": call.function.name,
                "arguments": args,
                "result": result,
            })

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),
            })

    return {
        "answer": "I could not finish. Please try again.",
        "sources": [hit.source for hit in hits],
        "tool_calls": tool_calls,
    }


def setup_tracing(experiment: str = "lab6-agent") -> None:
    """Configure MLflow tracing."""

    import mlflow

    mlflow.set_tracking_uri(
        os.getenv(
            "MLFLOW_TRACKING_URI",
            "http://localhost:5001",
        )
    )

    mlflow.set_experiment(experiment)
    # traced_llm_call records the messages and usage once per model request.


if __name__ == "__main__":

    if os.getenv("MLFLOW_TRACKING_URI"):
        setup_tracing()

    question = " ".join(sys.argv[1:]) or (
        "How much does the Fiber 100 plan cost per month?"
    )

    result = answer(question)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))
