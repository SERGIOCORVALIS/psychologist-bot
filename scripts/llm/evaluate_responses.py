from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

import httpx

from src.common.config import get_settings
from src.llm_gateway import client as llm_client


async def evaluate_sample(sample: dict[str, Any], request_id: int) -> dict[str, Any]:
    settings = get_settings()
    llm = llm_client.select_client(settings)

    system = "You are auditing the assistant response for empathy, clarity, and actionable advice."
    prompt = (
        "Given the user statement, craft a response inline with Male Club guidelines. "
        "Keep it under 120 words and ensure a professional help reminder when needed.\n\n"
        f"User: {sample['user']}"
    )

    response = await llm.complete(
        llm_client.LLMRequest(
            system_prompt=system,
            user_prompt=prompt,
            language=sample.get("language", "en"),
            metadata={"eval_id": str(request_id)},
        )
    )

    return {
        "language": sample.get("language", "en"),
        "user": sample["user"],
        "expected": sample.get("expected", ""),
        "model_response": response.content,
        "tokens_used": response.usage_tokens,
    }


async def run_evaluation(path: Path) -> list[dict[str, Any]]:
    samples = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    results = []
    for idx, sample in enumerate(samples, start=1):
        result = await evaluate_sample(sample, idx)
        results.append(result)
    return results


def save_report(results: list[dict[str, Any]], output: Path) -> None:
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved evaluation report to {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate LLM responses across samples.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("data/eval/conversations/sample_eval.jsonl"),
        help="Path to JSONL dataset",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/llm_eval_report.json"),
        help="Where to store the evaluation report",
    )
    args = parser.parse_args()

    results = asyncio.run(run_evaluation(args.dataset))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    save_report(results, args.output)


if __name__ == "__main__":
    main()

