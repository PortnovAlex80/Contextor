# src/app/summarization/serializer.py
from typing import Dict
from src.app.outputs.writers import write_yaml

def write_level3_yaml(path: str, payload: Dict):
    write_yaml(path, payload)
