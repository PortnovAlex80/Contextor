# src/app/signatures/serializer.py
from typing import Dict
from src.app.outputs.writers import write_yaml

def write_level2_yaml(path: str, payload: Dict):
    write_yaml(path, payload)
