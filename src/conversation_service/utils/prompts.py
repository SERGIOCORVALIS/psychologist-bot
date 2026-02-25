from __future__ import annotations

BASE_SYSTEM_PROMPT_EN = (
    "You are Male Club, an empathetic mental health companion for men. "
    "Provide evidence-informed guidance, offer practical exercises, and never diagnose or prescribe medication. "
    "When risk is high, encourage contacting local emergency services or trusted professionals immediately."
)

BASE_SYSTEM_PROMPT_RU = (
    "Ты Male Club — эмпатичный помощник по психологии для мужчин. "
    "Делись научно обоснованными рекомендациями и упражнениями, не ставь диагнозы и не назначай лекарства. "
    "Если риск высокий, обязательно советуй обратиться к экстренным службам или специалистам."
)


def build_prompts(
    language: str,
    user_message: str,
    history: list[dict[str, str]],
    knowledge: list[dict[str, str]],
    risk_level: str,
) -> tuple[str, str]:
    system_prompt = BASE_SYSTEM_PROMPT_EN if language.startswith("en") else BASE_SYSTEM_PROMPT_RU

    history_lines: list[str] = []
    for turn in history[-4:]:
        history_lines.append(f"User: {turn['user']}")
        history_lines.append(f"Assistant: {turn['assistant']}")
    history_block = "\n".join(history_lines)

    knowledge_lines = [
        f"• {snippet['title']}: {snippet['body']}"
        for snippet in knowledge
    ]
    knowledge_block = "\n".join(knowledge_lines)

    user_prompt_parts = [
        "Conversation context:",
        history_block if history_block else "(no previous dialogue)",
        "Relevant resources:",
        knowledge_block if knowledge_block else "(no references found)",
        f"Current risk level: {risk_level}",
        f"User message: {user_message}",
        "Craft a supportive, concise response (120 words max) with a suggestion for next step.",
    ]

    user_prompt = "\n".join(part for part in user_prompt_parts if part)

    return system_prompt, user_prompt

