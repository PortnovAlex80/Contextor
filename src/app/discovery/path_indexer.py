from pathlib import Path
from datetime import datetime
from typing import List
from src.app.discovery.project_scanner import build_level1_index
from src.app.common.constants import Language

def make_level1_payload(project_root: Path, language: Language) -> dict:
    items = build_level1_index(project_root, language)

    # только относительные пути + POSIX ("/")
    rel_paths: List[str] = [
        Path(it["path_rel"]).as_posix()
        for it in items
    ]

    return {
        "project_root": ".",                   # относительный корень
        "language": language.value,            # язык в заголовке (без повторов в списке)
        "count": len(rel_paths),
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "files": rel_paths,
    }
