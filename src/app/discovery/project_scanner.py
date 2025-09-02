# src/app/discovery/project_scanner.py
from pathlib import Path
from typing import Iterable, List, Dict
from src.app.common.constants import Language, LANG_EXTENSIONS, IGNORE_DIRS

def _is_ignored_dir(dir_name: str) -> bool:
    return dir_name in IGNORE_DIRS or dir_name.startswith(".")

def iter_code_files(root: Path, language: Language) -> Iterable[Path]:
    """
    Идём рекурсивно по проекту, пропуская IGNORE_DIRS, отдаём пути к файлам выбранного языка.
    """
    root = root.resolve()
    exts = LANG_EXTENSIONS.get(language, set())

    for base, dirs, files in _walk_pruned(root):
        for fname in files:
            p = base / fname
            if p.suffix.lower() in exts:
                yield p

def _walk_pruned(root: Path):
    """
    os.walk с «прядением» (prune): выкидываем игнорируемые каталоги, чтобы
    в них не заходить вовсе.
    """
    import os
    for base, dirs, files in os.walk(root):
        # модифицируем dirs на месте — os.walk не пойдёт в выкинутые папки
        dirs[:] = [d for d in dirs if not _is_ignored_dir(d)]
        yield Path(base), dirs, files

def build_level1_index(project_root: Path, language: Language) -> List[Dict]:
    """
    Возвращает список элементов L1:
    {
      "path_abs": "C:/..../file.py",
      "path_rel": "src/....py",
      "language": "python"
    }
    """
    items: List[Dict] = []
    for p in iter_code_files(project_root, language):
        items.append({
            "path_abs": str(p),
            "path_rel": str(p.relative_to(project_root)),
            "language": language.value
        })
    # сортируем для стабильности вывода
    items.sort(key=lambda x: x["path_rel"].lower())
    return items
