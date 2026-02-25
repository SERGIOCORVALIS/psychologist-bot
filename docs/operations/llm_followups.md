## LLM Follow-up Operations

### Weekly Quality Audit (Every Wednesday)
- Run `poetry run python scripts/llm/evaluate_responses.py --dataset data/eval/conversations/sample_eval.jsonl --output reports/llm_eval_{yyyy_mm_dd}.json`.
- Psychology Lead reviews report, rates responses (scale 1-5) and records comments in `reports/llm_eval_index.csv`.
- Flagged failures trigger prompt update tickets with expected remediation date.

### Provider Benchmark (Monthly)
- Command: `poetry run python scripts/llm/benchmark_providers.py "Prompt about managing stress"`.
- Compare token usage, response preview, and finish reasons for each provider configuration in `configs/llm/providers.yml`.
- Update configuration or cost forecasts accordingly and log summary in `reports/llm_benchmark_log.md`.

### Crisis Classifier Retraining (Quarterly)
- Aggregate anonymised transcripts from `data/anonymized/crisis/` into `data/training/crisis_samples.csv`.
- Execute `poetry run python scripts/safety/retrain_crisis_classifier.py`.
- Publish metrics to safety dashboard and store artefacts under `models/crisis/`.
- Update deployment checklist to redeploy classifier service with new artefacts and rollback plan.

