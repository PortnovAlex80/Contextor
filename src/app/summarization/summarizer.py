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

import re

def _has_executable_logic(code: str) -> bool:
    if not code or code.strip() in ("pass", "..."):
        return False
    if re.search(r'^\s*(?:async\s+def|def)\s+\w+\s*\(', code, re.M):
        return True
    if "class " in code and re.search(r'^\s*def\s+\w+\s*\(', code, re.M):
        return True
    if re.search(r'^\s*(return|yield|raise|with |for |while |if |try:)', code, re.M):
        return True
    return False

def _is_trivial_class(code: str) -> bool:
    if "class " not in code:
        return False
    has_method = re.search(r'^\s*(?:async\s+def|def)\s+\w+\s*\(', code, re.M)
    return not bool(has_method)

# ⬇️ УДАЛИ ТОП-ЛЕВЕЛ-ФРАГМЕНТ С chunks = chunk_python_file(...)

PROMPT_TEMPLATE = """You are a precise code summarizer. Work ONLY with the code provided.

If the code has NO executable logic (only imports/empty __init__/pass/docstring):
- Output exactly:
  EMPTY: no classes or functions; skip.
- Do not add anything else.

Otherwise, produce 5–10 bullet points that cover, in this order:
1) Purpose (what this {kind} does), inputs,
2) Outputs (shape/ordering/guarantees),
3) Core steps/algorithms (essential only),
4) Error handling & fallbacks,
5) Side effects & external calls,
6) Version/compatibility constraints (only if evident from code),
7) Limitations/non-goals,
8) Performance notes (only if evident).

Hard constraints:
- Use bullets starting with "- ".
- DO NOT restate the exact signature.
- DO NOT mention this instruction, the word "Purpose and inputs" rubric, or checklists.
- DO NOT invent behavior you cannot point to in the code.
- Prefer concrete names from the code (identifiers, APIs) over generic phrases.

Context:
File: {path_rel}
Entity: {name}
Max tokens: {max_tokens}

```code
{code}
```"""

_BAD_PATTERNS = (
    "Purpose and inputs", "Core steps/algorithms", "Version/compatibility constraints",
    "Performance notes", "[x] 1)", "### Feedback", "EMPTY: no classes or functions; skip."
)

def _looks_like_rubric(s: str) -> bool:
    if not s:
        return True
    low = s.lower()
    return any(p.lower() in low for p in _BAD_PATTERNS)

def _truncate_code(code: str, max_chars: int) -> str:
    if len(code) <= max_chars:
        return code
    return code[:max_chars] + "\n# ... [truncated]"

def build_level3_payload(project_root: Path, language: Language, density_name: str | None) -> Dict:
    """
    Возвращает YAML-готовый словарь:
    {
      project_root: ".",
      language: "python",
      density: "<profile>",
      generated_at: "...Z",
      count: N,
      items: [ {path_rel, kind, name, summary} ]
    }
    """
    density = get_density(density_name)
    lm_cfg = from_env()  # None => эвристика
    print(lm_status_msg(lm_cfg))

    items: List[Dict] = []
    total_chunks = 0
    skipped_empty = 0
    skipped_rubric = 0

    if language == Language.PYTHON:
        for fpath in iter_code_files(project_root, language):
            for ch in chunk_python_file(fpath, project_root):
                total_chunks += 1
                code = ch["code"]
                kind = ch["kind"]

                # 🔎 фильтрация пустышек до LLM (экономим токены)
                if (kind == "module" and not _has_executable_logic(code)) \
                   or (kind == "class" and _is_trivial_class(code)) \
                   or (kind == "function" and not _has_executable_logic(code)):
                    skipped_empty += 1
                    continue

                code_trunc = _truncate_code(code, density.max_chunk_chars)
                prompt = PROMPT_TEMPLATE.format(
                    kind=kind,
                    path_rel=ch["path_rel"],
                    name=ch["name"],
                    max_tokens=density.max_summary_tokens,
                    code=code_trunc
                )
                try:
                    summary = summarize_via_lmstudio(prompt, lm_cfg) if lm_cfg else heuristic_fallback_summary(code_trunc)
                except Exception:
                    summary = heuristic_fallback_summary(code_trunc)

                # 🧹 пост-валидация: если модель вернула рубрику/пустое — заменяем эвристикой/пропускаем
                if _looks_like_rubric(summary):
                    # если после эвристики всё ещё пусто — пропустим
                    alt = heuristic_fallback_summary(code_trunc)
                    if _looks_like_rubric(alt):
                        skipped_rubric += 1
                        continue
                    summary = alt

                items.append({
                    "path_rel": ch["path_rel"],
                    "kind": kind,
                    "name": ch["name"],
                    "summary": summary
                })

    # сортировка для стабильности
    items.sort(key=lambda d: (d["path_rel"].lower(), d["kind"], d["name"]))

    return {
        "project_root": ".",
        "language": language.value,
        "density": density.name,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "count": len(items),
        "items": items,
        "stats": {
            "chunks_total": total_chunks,
            "chunks_emitted": len(items),
            "chunks_skipped_empty": skipped_empty,
            "chunks_skipped_rubric": skipped_rubric,
        },
    }
