from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List, TypedDict

import orjson
from difflib import SequenceMatcher


class KnowledgeSnippet(TypedDict):
    id: str
    title: str
    body: str
    topics: List[str]


CONTENT_ROOT = Path(__file__).resolve().parents[3] / "content" / "knowledge"


@lru_cache(maxsize=8)
def _load_snippets(language: str) -> List[KnowledgeSnippet]:
    lang_folder = "ru" if language.startswith("ru") else "en"
    file_path = CONTENT_ROOT / lang_folder / "essentials.json"
    if not file_path.exists():
        return []

    with file_path.open("rb") as fp:
        data = orjson.loads(fp.read())
    return data


def retrieve_snippets(language: str, query: str, limit: int = 3) -> List[KnowledgeSnippet]:
    snippets = _load_snippets(language)
    if not snippets or not query.strip():
        return []

    scored = []
    for snippet in snippets:
        ratio = SequenceMatcher(None, query.lower(), snippet["body"].lower()).ratio()
        topic_bonus = 0.1 if any(topic in query.lower() for topic in snippet["topics"]) else 0.0
        scored.append((ratio + topic_bonus, snippet))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[:limit] if item[0] > 0.2]

