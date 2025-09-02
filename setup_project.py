# setup_project.py
import os

# описание структуры проекта: папки -> список файлов
structure = {
    "src/app": [
        "main.py", "cli.py", "config.py", "logging_setup.py"
    ],
    "src/app/watcher": [
        "__init__.py", "fs_watcher.py", "change_router.py", "git_diff.py"
    ],
    "src/app/discovery": [
        "__init__.py", "language_selector.py", "project_scanner.py", "path_indexer.py"
    ],
    "src/app/signatures": [
        "__init__.py", "extractor.py", "types.py", "serializer.py"
    ],
    "src/app/signatures/adapters": [
        "__init__.py", "python_ast.py", "java_javaparser.py", "kotlin_kotlinpsi.py", "csharp_roslyn.py"
    ],
    "src/app/summarization": [
        "__init__.py", "chunking.py", "density_profile.py", "lmstudio_client.py", "summarizer.py", "serializer.py"
    ],
    "src/app/outputs": [
        "__init__.py", "writers.py", "combinator.py", "manifest.py"
    ],
    "src/app/cache": [
        "__init__.py", "fingerprint.py", "store.py", "invalidation.py"
    ],
    "src/app/scheduler": [
        "__init__.py", "task_queue.py", "workers.py"
    ],
    "src/app/common": [
        "__init__.py", "fs.py", "errors.py", "typing_ext.py", "constants.py"
    ],
    "data/profiles": [],
    "data/prompts": [],
    "outputs": [],
    "docker": ["Dockerfile", "docker-compose.yml"],
}

# корневые файлы
root_files = ["pyproject.toml", "README.md", ".env.example"]

def create_structure():
    for folder, files in structure.items():
        os.makedirs(folder, exist_ok=True)
        for f in files:
            path = os.path.join(folder, f)
            if not os.path.exists(path):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write("")  # пустой файл

    for f in root_files:
        if not os.path.exists(f):
            with open(f, "w", encoding="utf-8") as fh:
                fh.write("")

    print("✅ Проектная структура создана!")

if __name__ == "__main__":
    create_structure()
