from __future__ import annotations

import logging
from typing import Any, Dict, List

from langdetect import DetectorFactory, LangDetectException, detect

from src.common.config import get_settings
from src.llm_gateway import client as llm_client
from src.conversation_service.services import crisis_detector, retrieval
from src.conversation_service.state import session_store
from src.conversation_service.utils import prompts


DetectorFactory.seed = 42
logger = logging.getLogger(__name__)


def _detect_language(text: str, fallback: str) -> str:
    try:
        detected = detect(text)
        if detected:
            return detected
    except LangDetectException:
        logger.debug("Unable to detect language, using fallback", extra={"fallback": fallback})
    return fallback or "en"


def _fallback_reply(language: str, knowledge: List[Dict[str, str]], risk_level: str) -> str:
    if risk_level == "emergency":
        return (
            "If you are in immediate danger, please contact emergency services or a trusted person "
            "right now. You are not alone, and help is available."
            if language.startswith("en")
            else "Если вам угрожает опасность, пожалуйста, обратитесь в экстренные службы или к "
            "близкому человеку сейчас же. Вы не один, помощь рядом."
        )

    if knowledge:
        snippet = knowledge[0]
        return snippet["body"]

    return (
        "I'm here with you. Let's take a slow breath together and think about one small step you "
        "can take today."
        if language.startswith("en")
        else "Я рядом. Давай сделаем медленный вдох и подумаем об одном небольшом шаге, который "
        "ты можешь сделать сегодня."
    )


async def process_message(payload) -> dict[str, Any]:  # type: ignore[no-untyped-def]
    text = (payload.message.text or "").strip()
    if not text:
        raise ValueError("Empty message is not allowed")

    session = await session_store.get_session(payload.telegram_user_id)
    stored_history: List[Dict[str, str]] = session.context.get("history", [])

    language = payload.message.language or session.language
    language = _detect_language(text, language)

    risk = crisis_detector.assess_risk(text, language)
    knowledge = retrieval.retrieve_snippets(language, text)

    system_prompt, user_prompt = prompts.build_prompts(
        language=language,
        user_message=text,
        history=stored_history,
        knowledge=knowledge,
        risk_level=risk.level,
    )

    settings = get_settings()
    llm = llm_client.select_client(settings)

    try:
        llm_response = await llm.complete(
            llm_client.LLMRequest(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                language=language,
                metadata={"telegram_user_id": str(payload.telegram_user_id)},
            )
        )
        reply_text = llm_response.content.strip()
    except Exception as exc:  # noqa: BLE001
        logger.exception("LLM completion failed, using fallback", extra={"error": str(exc)})
        reply_text = _fallback_reply(language, knowledge, risk.level)

    new_history = stored_history + [{"user": text, "assistant": reply_text}]
    context = {
        "history": new_history[-6:],
        "last_risk_level": risk.level,
        "last_response_language": language,
    }

    await session_store.update_session(
        telegram_user_id=payload.telegram_user_id,
        language=language,
        context=context,
    )

    actions: list[str] = []
    if risk.level == "emergency":
        actions.append("notify_crisis_team")
    elif risk.level == "concern":
        actions.append("offer_human_handoff")

    logger.info(
        "Processed message",
        extra={
            "telegram_user_id": payload.telegram_user_id,
            "risk_level": risk.level,
            "knowledge_hits": len(knowledge),
        },
    )

    return {
        "reply": {"type": "text", "payload": {"text": reply_text}},
        "state": {
            "language": language,
            "risk_level": risk.level,
            "triggers": risk.triggers,
        },
        "actions": actions,
    }

