# Submission checklist

1. Start Docker Compose and confirm MLflow opens at http://localhost:5001.
2. Install requirements.
3. Run `python train.py`; confirm exactly three candidate families appear in experiment `churn`.
4. Capture the run comparison showing F1 overall, F1 new customers, P95 latency, and model size.
5. Review `MODEL_SELECTION.md`.
6. Run `python promotion_gate.py` and capture the output.
7. If eligible, run `python promote.py`, then `python verify_registry.py`.
8. Capture the churn registry alias/version and verification.
9. Update `LINEAGE.md` with the actual churn champion version, run ID, and final Git SHA.
10. Submit the code, both CSVs in `data/`, documentation, and fresh churn screenshots.

Do not submit the old Breast Cancer screenshots as evidence for the churn experiment.
The Breast Cancer experiment is separate from this corrected churn workflow.
