from __future__ import annotations

from dataclasses import dataclass
from typing import List


CRISIS_KEYWORDS = {
    "en": {
        "emergency": [
            "suicide",
            "kill myself",
            "end it all",
            "can't go on",
            "overdose",
            "hurt myself",
            "harm someone",
        ],
        "concern": [
            "depressed",
            "panic attack",
            "anxious all the time",
            "dark thoughts",
            "hopeless",
        ],
    },
    "ru": {
        "emergency": [
            "самоуб",
            "покончить с собой",
            "не хочу жить",
            "не вижу смысла",
            "причинить вред",
            "убью себя",
        ],
        "concern": [
            "депресс",
            "паническая атака",
            "тревога",
            "черные мысли",
            "отчаяние",
        ],
    },
}


@dataclass
class RiskAssessment:
    level: str
    score: float
    triggers: List[str]


def assess_risk(message: str, language: str) -> RiskAssessment:
    normalized_language = "ru" if language.startswith("ru") else "en"
    text = message.lower()

    emergency_triggers = [
        keyword for keyword in CRISIS_KEYWORDS[normalized_language]["emergency"] if keyword in text
    ]
    concern_triggers = [
        keyword for keyword in CRISIS_KEYWORDS[normalized_language]["concern"] if keyword in text
    ]

    if emergency_triggers:
        return RiskAssessment(level="emergency", score=0.95, triggers=emergency_triggers)
    if concern_triggers:
        return RiskAssessment(level="concern", score=0.6, triggers=concern_triggers)

    return RiskAssessment(level="informational", score=0.1, triggers=[])

