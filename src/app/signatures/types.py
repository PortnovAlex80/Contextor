# src/app/signatures/types.py
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict

@dataclass
class ParamSig:
    name: str
    type: Optional[str] = None
    default: Optional[str] = None
    kind: Optional[str] = None  # posonly|pos|varargs|kwonly|varkw

@dataclass
class FunctionSig:
    name: str
    params: List[ParamSig] = field(default_factory=list)
    returns: Optional[str] = None
    decorators: List[str] = field(default_factory=list)
    async_fn: bool = False

@dataclass
class ClassSig:
    name: str
    bases: List[str] = field(default_factory=list)
    methods: List[FunctionSig] = field(default_factory=list)
    decorators: List[str] = field(default_factory=list)

@dataclass
class FileSig:
    path_rel: str
    classes: List[ClassSig] = field(default_factory=list)
    functions: List[FunctionSig] = field(default_factory=list)

def to_dict(obj) -> Dict:
    return asdict(obj)
