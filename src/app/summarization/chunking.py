# src/app/summarization/chunking.py
from __future__ import annotations
from pathlib import Path
import ast
from typing import Iterable, List, Dict, Tuple

def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def _node_span(text: str, node: ast.AST) -> Tuple[int, int]:
    # рассчитываем примерный срез по линейным позициям
    # для py>=3.8 есть end_lineno / end_col_offset; fallback — весь блок
    try:
        import textwrap
        lines = text.splitlines(keepends=True)
        start = (node.lineno - 1, getattr(node, "col_offset", 0))
        end_ln = getattr(node, "end_lineno", None)
        end_col = getattr(node, "end_col_offset", 0)
        if end_ln is None:
            # грубее: до конца файла
            return 0, len(text)
        # высчитаем byte/char позицию
        start_pos = sum(len(l) for l in lines[:start[0]]) + start[1]
        end_pos   = sum(len(l) for l in lines[:end_ln - 1]) + end_col
        return start_pos, end_pos
    except Exception:
        return 0, len(text)

def _slice(text: str, start: int, end: int) -> str:
    start = max(0, min(len(text), start))
    end   = max(0, min(len(text), end))
    return text[start:end]

def chunk_python_file(source_path: Path, project_root: Path) -> List[Dict]:
    """
    Возвращает чанки вида:
    {
       "path_rel": "src/app/cli.py",
       "kind": "class"|"function"|"module",
       "name": "ClassName|func_name|<module>",
       "code": "..."
    }
    """
    rel = source_path.relative_to(project_root).as_posix()
    text = read_text(source_path)

    try:
        tree = ast.parse(text, filename=str(source_path))
    except Exception:
        # если код не парсится — один модульный чанк
        return [{"path_rel": rel, "kind": "module", "name": "<module>", "code": text}]

    chunks: List[Dict] = []
    has_top_level = False

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            s, e = _node_span(text, node)
            chunks.append({"path_rel": rel, "kind": "class", "name": node.name, "code": _slice(text, s, e)})
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            has_top_level = True
            s, e = _node_span(text, node)
            chunks.append({"path_rel": rel, "kind": "function", "name": node.name, "code": _slice(text, s, e)})

    # если вообще ничего не выделили — модуль целиком
    if not chunks and not has_top_level:
        chunks.append({"path_rel": rel, "kind": "module", "name": "<module>", "code": text})

    return chunks
