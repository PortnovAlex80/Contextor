# src/app/signatures/adapters/python_ast.py
from __future__ import annotations
from pathlib import Path
import ast
from typing import List
from src.app.signatures.types import ParamSig, FunctionSig, ClassSig, FileSig

def _unparse(node) -> str | None:
    if node is None:
        return None
    try:
        return ast.unparse(node)  # py>=3.9
    except Exception:
        return None

def _arg_kind(idx: int, total_posonly: int, vararg: bool, kwonly: bool, varkw: bool) -> str:
    # Упрощённо классифицируем параметры (для экономии места)
    if vararg: return "varargs"
    if varkw:  return "varkw"
    if kwonly: return "kwonly"
    if total_posonly and idx < total_posonly: return "posonly"
    return "pos"

def _params_from_args(args: ast.arguments) -> List[ParamSig]:
    params: List[ParamSig] = []

    # posonly + pos
    posonly = getattr(args, 'posonlyargs', []) or []
    pos = args.args or []
    total_posonly = len(posonly)

    def collect(lst, start_index: int, is_posonly: bool):
        out = []
        for i, a in enumerate(lst):
            ann = _unparse(a.annotation)
            out.append(ParamSig(
                name=a.arg,
                type=ann,
                kind="posonly" if is_posonly else "pos"
            ))
        return out

    params.extend(collect(posonly, 0, True))
    params.extend(collect(pos, total_posonly, False))

    # vararg
    if args.vararg:
        params.append(ParamSig(name="*" + args.vararg.arg, type=_unparse(args.vararg.annotation), kind="varargs"))

    # kwonly
    for a in args.kwonlyargs or []:
        params.append(ParamSig(name=a.arg, type=_unparse(a.annotation), kind="kwonly"))

    # varkw
    if args.kwarg:
        params.append(ParamSig(name="**" + args.kwarg.arg, type=_unparse(args.kwarg.annotation), kind="varkw"))

    # дефолты (коротко, только наличие/короткая форма)
    # сопоставляем справа налево для pos+posonly
    pos_list = posonly + pos
    if args.defaults:
        for arg, default in zip(pos_list[-len(args.defaults):], args.defaults):
            for p in params:
                if p.name == getattr(arg, "arg", None):
                    p.default = _unparse(default)
                    break
    # kwonly defaults
    if args.kw_defaults:
        for a, d in zip(args.kwonlyargs, args.kw_defaults):
            if d is not None:
                for p in params:
                    if p.name == getattr(a, "arg", None):
                        p.default = _unparse(d)
                        break

    return params

def _decorators(node) -> List[str]:
    decs = []
    for d in getattr(node, "decorator_list", []) or []:
        s = _unparse(d)
        if s:
            decs.append(s)
    return decs

def _class_sig(node: ast.ClassDef) -> ClassSig:
    bases = [_unparse(b) for b in node.bases or []]
    methods: List[FunctionSig] = []
    for body in node.body:
        if isinstance(body, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.append(_function_sig(body))
    return ClassSig(
        name=node.name,
        bases=[b for b in bases if b],
        methods=methods,
        decorators=_decorators(node)
    )

def _function_sig(node: ast.FunctionDef | ast.AsyncFunctionDef) -> FunctionSig:
    returns = _unparse(node.returns)
    params = _params_from_args(node.args)
    return FunctionSig(
        name=node.name,
        params=params,
        returns=returns,
        decorators=_decorators(node),
        async_fn=isinstance(node, ast.AsyncFunctionDef)
    )

def extract_python_file_signatures(path: Path, project_root: Path) -> FileSig:
    text = path.read_text(encoding="utf-8", errors="ignore")
    tree = ast.parse(text, filename=str(path))
    classes: List[ClassSig] = []
    functions: List[FunctionSig] = []

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            classes.append(_class_sig(node))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(_function_sig(node))

    rel = path.relative_to(project_root).as_posix()
    return FileSig(path_rel=rel, classes=classes, functions=functions)
