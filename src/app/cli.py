# src/app/cli.py
from pathlib import Path
import typer
from rich import print
from rich.prompt import Prompt, Confirm
from src.app.common.constants import LANG_ALIASES, Language
from src.app.config import RunConfig


app = typer.Typer(help="Contextor: консольный интерфейс")

def _normalize_language(value: str) -> Language:
    key = value.strip().lower()
    if key not in LANG_ALIASES:
        raise typer.BadParameter(
            f"Неизвестный язык: '{value}'. Допустимо: " +
            ", ".join(sorted(set(LANG_ALIASES.keys())))
        )
    return LANG_ALIASES[key]

def _pick_levels() -> list[int]:
    print("[bold]Выберите уровни для запуска:[/bold]")
    print("1 — пути; 2 — сигнатуры; 3 — сжатая внутрянка; 4 — 1+2; 5 — 1+2+3")
    raw = Prompt.ask("Уровни (через запятую)", default="5")
    selected = []
    for tok in raw.replace(" ", "").split(","):
        if tok.isdigit():
            n = int(tok)
            if n in (1,2,3,4,5):
                selected.append(n)
    return sorted(set(selected)) or [5]

@app.command("run")
def run(
    lang: str = typer.Option(..., "--lang", "-l", help="Язык (первая буква или полное имя)"),
    project: Path = typer.Option(..., "--project", "-p", exists=True, file_okay=False, dir_okay=True, readable=True, help="Путь к корню проекта"),
    levels: str = typer.Option(None, "--levels", "-L", help="Напр.: 1,2,3 или 5 (=1+2+3). Если не указано, будет задан вопрос интерактивно."),
    density: str = typer.Option(None, "--density", "-d", help="Профиль L3: compact|balanced|detailed (опц.)"),
    yes: bool = typer.Option(False, "--yes", "-y", help="Не задавать вопросы, использовать значения по умолчанию"),
):
    """
    Одноразовый запуск нужных уровней.
    """
    language = _normalize_language(lang)

    if not project.exists() or not project.is_dir():
        raise typer.BadParameter(f"Путь '{project}' не существует или не папка")

    if levels:
        lvls = []
        for tok in levels.replace(" ", "").split(","):
            if tok.isdigit() and int(tok) in (1,2,3,4,5):
                lvls.append(int(tok))
        lvls = sorted(set(lvls)) or [5]
    else:
        lvls = [5] if yes else _pick_levels()

    cfg = RunConfig(language=language, project_root=project, levels=lvls, density=density)

    print(f"[bold green]Contextor[/bold green] запускается:")
    print(f"  Язык: [cyan]{cfg.language}[/cyan]")
    print(f"  Проект: [cyan]{cfg.project_root}[/cyan]")
    print(f"  Уровни: [cyan]{cfg.levels}[/cyan]" + (f"  | density: [cyan]{cfg.density}[/cyan]" if cfg.density else ""))

    # Вызовы стадии (заглушки). Реальную логику подставим в следующих шагах.
    _execute(cfg)

def _execute(cfg: RunConfig):
    """
    Оркестрация стадий согласно выбранным уровням.
    Пока это заглушки: создаём пустые файлы-артефакты.
    """
    from src.app.outputs.writers import write_dummy
    from src.app.outputs.combinator import combine_dummy


    need_l1 = 1 in cfg.levels or 4 in cfg.levels or 5 in cfg.levels
    need_l2 = 2 in cfg.levels or 4 in cfg.levels or 5 in cfg.levels
    need_l3 = 3 in cfg.levels or 5 in cfg.levels

    if need_l1:
        write_dummy("outputs/level1_paths.json", note="L1: пути (заглушка)")
    if need_l2:
        write_dummy("outputs/level2_signatures.json", note="L2: сигнатуры (заглушка)")
    if need_l3:
        write_dummy("outputs/level3_summaries.json", note=f"L3: сжатие (density={cfg.density}) (заглушка)")

    if 4 in cfg.levels:
        combine_dummy(
            ["outputs/level1_paths.json", "outputs/level2_signatures.json"],
            "outputs/combo_1_2.json"
        )
    if 5 in cfg.levels:
        combine_dummy(
            ["outputs/level1_paths.json", "outputs/level2_signatures.json", "outputs/level3_summaries.json"],
            "outputs/combo_1_2_3.json"
        )

@app.command("wizard")
def wizard():
    """
    Интерактивный мастер запуска (если не хочешь указывать флаги).
    """
    print("[bold]Contextor — мастер настройки[/bold]")
    lang = Prompt.ask("Язык (например: p/python, j/java, k/kotlin, c/csharp)", default="python")
    language = _normalize_language(lang)

    default_path = Path.cwd()
    path_str = Prompt.ask(f"Путь к проекту", default=str(default_path))
    project = Path(path_str).expanduser().resolve()
    if not project.exists() or not project.is_dir():
        typer.secho(f"Путь '{project}' не существует или не папка", fg=typer.colors.RED)
        raise typer.Exit(1)

    lvls = _pick_levels()

    density = Prompt.ask(
        "Профиль L3 (compact|balanced|detailed, Enter — пропустить)",
        default="balanced"
    ).strip() or None

    print("\n[bold]Подтверждение[/bold]")
    print(f"  Язык: [cyan]{language}[/cyan]")
    print(f"  Проект: [cyan]{project}[/cyan]")
    print(f"  Уровни: [cyan]{lvls}[/cyan]" + (f"  | density: [cyan]{density}[/cyan]" if density else ""))

    if not Confirm.ask("Запускаем?"):
        raise typer.Exit(0)

    cfg = RunConfig(language=language, project_root=project, levels=lvls, density=density)
    _execute(cfg)
