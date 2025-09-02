# src/app/summarization/summarizer.py
from __future__ import annotations
from typing import Dict, List
from pathlib import Path
from datetime import datetime

from src.app.common.constants import Language
from src.app.discovery.project_scanner import iter_code_files
from src.app.summarization.chunking import chunk_python_file
from src.app.summarization.density_profile import get_density
from src.app.summarization.lmstudio_client import (
    from_env, summarize_via_lmstudio, heuristic_fallback_summary, lm_status_msg
)

PROMPT_TEMPLATE = """Summarize the following {kind} code *concisely* for context building.
Keep only essential behavior, side-effects, key branches, IO, exceptions, and external calls.
Do NOT restate signatures. Avoid line-by-line paraphrase. Output 5-12 bullet points.

File: {path_rel}
Entity: {name}
Max tokens: {max_tokens}

```code
{code}
```"""

def _truncate_code(code: str, max_chars: int) -> str:
    if len(code) <= max_chars:
        return code
    # простая обрезка по символам + хвост-указатель
    return code[:max_chars] + "\n# ... [truncated]"

def build_level3_payload(project_root: Path, language: Language, density_name: str | None) -> Dict:
    """
    Возвращает YAML-готовый словарь:
    {
      project_root: ".",
      language: "python",
      generated_at: "...Z",
      count: N,
      items: [ {path_rel, kind, name, summary} ]
    }
    """
    density = get_density(density_name)
    lm_cfg = from_env()  # None => используем эвристику
    print(lm_status_msg(lm_cfg))

    items: List[Dict] = []

    if language == Language.PYTHON:
        for fpath in iter_code_files(project_root, language):
            for ch in chunk_python_file(fpath, project_root):
                code = _truncate_code(ch["code"], density.max_chunk_chars)
                prompt = PROMPT_TEMPLATE.format(
                    kind=ch["kind"],
                    path_rel=ch["path_rel"],
                    name=ch["name"],
                    max_tokens=density.max_summary_tokens,
                    code=code
                )
                try:
                    if lm_cfg:
                        summary = summarize_via_lmstudio(prompt, lm_cfg)
                    else:
                        summary = heuristic_fallback_summary(code)
                except Exception:
                    summary = heuristic_fallback_summary(code)

                items.append({
                    "path_rel": ch["path_rel"],
                    "kind": ch["kind"],
                    "name": ch["name"],
                    "summary": summary
                })
    else:
        # для других языков позже добавим адаптеры чанкинга
        pass

    # сортировка для стабильности
    items.sort(key=lambda d: (d["path_rel"].lower(), d["kind"], d["name"]))

    return {
        "project_root": ".",
        "language": language.value,
        "density": density.name,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "count": len(items),
        "items": items
    }
