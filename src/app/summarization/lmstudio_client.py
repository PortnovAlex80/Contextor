# src/app/summarization/lmstudio_client.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

import os
import json
import requests

@dataclass
class LMConfig:
    base_url: str        # например: http://127.0.0.1:1234
    model: str           # имя загруженной модели
    timeout: int = 60

def from_env() -> Optional[LMConfig]:
    base = os.getenv("LMSTUDIO_BASE_URL")
    model = os.getenv("LMSTUDIO_MODEL")
    if not base or not model:
        return None
    return LMConfig(base_url=base, model=model)

def summarize_via_lmstudio(prompt: str, cfg: LMConfig) -> str:
    """
    Минимальный клиент под LM Studio OpenAI-compatible API (chat/completions).
    Если у тебя другой эндпоинт — поправь.
    """
    url = f"{cfg.base_url}/v1/chat/completions"
    payload = {
        "model": cfg.model,
        "messages": [
            {"role": "system", "content": "You are a concise code summarizer."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 512
    }
    r = requests.post(url, json=payload, timeout=cfg.timeout)
    r.raise_for_status()
    data = r.json()
    return data["choices"][0]["message"]["content"].strip()

def heuristic_fallback_summary(code: str, max_lines: int = 20) -> str:
    """
    Запасной вариант (если LM Studio не настроен): короткий хедлайн + первые N значимых строк.
    """
    lines = [ln.strip() for ln in code.splitlines() if ln.strip()]
    head = "Heuristic summary: module/class/function body shortened."
    body = "\n".join(lines[:max_lines])
    return f"{head}\n\n{body}"

def lm_status_msg(cfg: Optional[LMConfig]) -> str:
    if not cfg:
        return "[L3] LM Studio: not configured (.env not loaded?) → using heuristic fallback"
    return f"[L3] LM Studio: {cfg.base_url} | model={cfg.model}"

