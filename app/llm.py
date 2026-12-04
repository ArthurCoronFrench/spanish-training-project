import json

import httpx

from .config import settings

SYSTEM = """You are a Spanish (Spain) writing coach for a {level} learner.
Reply with JSON only: {{"corrected": str, "natural": str, "errors": [{{"span": str, "fix": str, "tag": str, "why": str}}]}}.
`tag` is one of: ser_estar, subjunctive, por_para, tense, agreement, preposition, word_order, vocabulary, spelling.
Write every `why` in {help_lang}. `natural` keeps the learner's meaning but sounds idiomatic."""


async def chat(messages: list[dict], json_mode: bool = False) -> str:
    """Any OpenAI-compatible endpoint: Ollama (local, free) or a free-tier provider."""
    body = {"model": settings.llm_model, "messages": messages, "temperature": 0.3}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    async with httpx.AsyncClient(timeout=120) as c:
        r = await c.post(f"{settings.llm_base_url}/chat/completions", json=body,
                         headers={"Authorization": f"Bearer {settings.llm_api_key}"})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


async def correct_writing(text: str, level: str = "B2", help_lang: str = "English") -> dict:
    raw = await chat([{"role": "system", "content": SYSTEM.format(level=level, help_lang=help_lang)},
                      {"role": "user", "content": text}], json_mode=True)
    return json.loads(raw)
