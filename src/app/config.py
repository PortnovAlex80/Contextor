# src/app/config.py
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from src.app.common.constants import Language


@dataclass
class RunConfig:
    language: Language
    project_root: Path
    levels: list[int]             # какие уровни запускать: [1], [1,2], [1,2,3] и т.д.
    density: Optional[str] = None # профиль плотности для L3 (например: compact|balanced|detailed)
