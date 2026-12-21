import http from "k6/http";
import { check, sleep } from "k6";
import { Rate } from "k6/metrics";
import { textSummary } from "https://jslib.k6.io/k6-summary/0.0.1/index.js";

const failures = new Rate("request_failures");
const BASE_URL = (__ENV.URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export const options = {
  stages: [
    { duration: "30s", target: 5 },
    { duration: "60s", target: 20 },
    { duration: "60s", target: 35 },
    { duration: "30s", target: 0 },
  ],
  thresholds: {
    http_req_failed: ["rate<0.05"],
    http_req_duration: ["p(95)<1000"],
    request_failures: ["rate<0.05"],
  },
};

const payload = JSON.stringify({
  tenure_months: 8,
  monthly_charges: 85.5,
  contract: "month-to-month",
  internet_service: "fiber",
  support_calls: 3,
});

export default function () {
  const response = http.post(`${BASE_URL}/predict`, payload, {
    headers: { "Content-Type": "application/json" },
    tags: { endpoint: "predict" },
  });
  const ok = check(response, {
    "status is 200": (r) => r.status === 200,
    "response has churn probability": (r) => {
      try {
        return typeof r.json().churn_probability === "number";
      } catch (_) {
        return false;
      }
    },
  });
  failures.add(!ok);
  sleep(0.2);
}

export function handleSummary(data) {
  return {
    "loadtest/summary.json": JSON.stringify(data, null, 2),
    stdout: textSummary(data, { indent: " ", enableColors: false }),
  };
}
