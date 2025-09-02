from pathlib import Path
from datetime import datetime
from typing import List
from src.app.discovery.project_scanner import build_level1_index
from src.app.common.constants import Language

def make_level1_payload(project_root: Path, language: Language) -> dict:
    # получаем полный список, но возьмём только относительные пути
    items = build_level1_index(project_root, language)
    rel_paths: List[str] = [it["path_rel"] for it in items]

    return {
        "project_root": str(project_root.resolve()),  # если хочешь, можно сделать относительным к cwd
        "language": language.value,
        "count": len(rel_paths),
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "files": rel_paths,
    }
