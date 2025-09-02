# src/app/common/constants.py
from enum import Enum

class Language(str, Enum):
    PYTHON = "python"
    JAVA = "java"
    KOTLIN = "kotlin"
    CSHARP = "csharp"

LANG_ALIASES = {
    "p": Language.PYTHON, "py": Language.PYTHON, "python": Language.PYTHON,
    "j": Language.JAVA, "java": Language.JAVA,
    "k": Language.KOTLIN, "kt": Language.KOTLIN, "kotlin": Language.KOTLIN,
    "c": Language.CSHARP, "cs": Language.CSHARP, "csharp": Language.CSHARP, "c#": Language.CSHARP,
}

# какие расширения считаем кодовыми для каждого языка (можно расширять)
LANG_EXTENSIONS = {
    Language.PYTHON: {".py"},
    Language.JAVA: {".java"},
    Language.KOTLIN: {".kt", ".kts"},
    Language.CSHARP: {".cs"},
}

# каталоги, которые пропускаем при обходе
IGNORE_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", ".venv", "venv", "env", "__pycache__",
    "node_modules", "dist", "build", "out", "target", ".gradle", ".mvn", "bin", "obj"
}
