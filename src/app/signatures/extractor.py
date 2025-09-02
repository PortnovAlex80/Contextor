# src/app/signatures/extractor.py
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from src.app.common.constants import Language
from src.app.discovery.project_scanner import iter_code_files
from src.app.signatures.types import FileSig, to_dict
from src.app.signatures.adapters.python_ast import extract_python_file_signatures

def build_level2_payload(project_root: Path, language: Language) -> Dict:
    """
    Возвращает YAML-готовый словарь:
    {
      project_root: ".",
      language: "python",
      count: N,
      generated_at: "...Z",
      files: [ {path_rel, classes:[...], functions:[...]} ]
    }
    """
    files: List[FileSig] = []

    if language == Language.PYTHON:
        for p in iter_code_files(project_root, language):
            try:
                files.append(extract_python_file_signatures(p, project_root))
            except Exception:
                # парсинг может падать на экзотике — просто пропустим файл
                pass
    else:
        # для других языков пока оставим заглушку на уровне файла
        for p in iter_code_files(project_root, language):
            rel = p.relative_to(project_root).as_posix()
            files.append(FileSig(path_rel=rel, classes=[], functions=[]))

    # сортировка для стабильности
    files.sort(key=lambda f: f.path_rel.lower())

    return {
        "project_root": ".",
        "language": language.value,
        "count": len(files),
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "files": [to_dict(f) for f in files],
    }
