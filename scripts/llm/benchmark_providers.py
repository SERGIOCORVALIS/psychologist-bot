from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
from typing import Any, Dict

import yaml

from src.llm_gateway import client as llm_client
from src.llm_gateway.providers.openai_client import OpenAILLMClient
from src.common.config import Settings


async def benchmark(provider_conf: Dict[str, Any], prompt: str) -> dict[str, Any]:
    name = provider_conf["name"]
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY must be set for benchmarking")

    settings = Settings(  # type: ignore[arg-type]
        telegram_bot_token="benchmark-token",
        openai_api_key=api_key,
        openai_model=provider_conf.get("model"),
        openai_temperature=provider_conf.get("temperature", 0.6),
        openai_max_tokens=provider_conf.get("max_tokens", 512),
    )
    client = OpenAILLMClient(settings)
    response = await client.complete(
        llm_client.LLMRequest(
            system_prompt="Provide an empathetic psychological support message.",
            user_prompt=prompt,
            language="en",
            metadata={"benchmark": name},
        )
    )
    return {
        "provider": name,
        "finish_reason": response.finish_reason,
        "tokens": response.usage_tokens,
        "content_preview": response.content[:120],
    }


async def run(config_path: Path, prompt: str) -> list[dict[str, Any]]:
    conf = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    providers = conf.get("providers", [])
    results = []
    for provider in providers:
        result = await benchmark(provider, prompt)
        results.append(result)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark configured LLM providers")
    parser.add_argument("prompt", help="Prompt text to evaluate")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/llm/providers.yml"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/llm_benchmark.json"),
    )
    args = parser.parse_args()

    results = asyncio.run(run(args.config, args.prompt))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved benchmark results to {args.output}")


if __name__ == "__main__":
    main()

