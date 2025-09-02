# src/app/summarization/density_profile.py
from dataclasses import dataclass

@dataclass(frozen=True)
class Density:
    name: str
    max_chunk_chars: int         # сколько символов кода давать на один чанк
    max_summary_tokens: int      # сколько токенов просить в ответе
    keep_constructs: tuple       # какие конструкции сохранять в приоритете

PROFILES = {
    "compact":  Density("compact",  2000, 256,  ("public_api", "exceptions")),
    "balanced": Density("balanced", 4000, 512,  ("public_api", "exceptions", "db_io", "ext_calls")),
    "detailed": Density("detailed", 8000, 1024, ("public_api", "exceptions", "db_io", "ext_calls", "branches")),
}

DEFAULT_PROFILE = PROFILES["balanced"]

def get_density(name: str | None) -> Density:
    if not name:
        return DEFAULT_PROFILE
    return PROFILES.get(name.lower(), DEFAULT_PROFILE)
