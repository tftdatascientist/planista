"""PLANist CLI — punkt wejścia: planist run / validate / unpack."""

from __future__ import annotations

import sys
from pathlib import Path

import typer

from .planner import generate_plan
from .validator import validate_plan

app = typer.Typer(name="planist", help="PLANist — generator i walidator PLAN.md (PCC v2.0)")


@app.command()
def run(
    project_dir: Path = typer.Argument(
        ...,
        help="Katalog projektu zawierający PLAN.md i dokumenty kontekstu.",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    plan: Path = typer.Option(
        None,
        "--plan", "-p",
        help="Ścieżka do PLAN.md (domyślnie: <project_dir>/PLAN.md).",
        resolve_path=True,
    ),
) -> None:
    """Wygeneruj/zaktualizuj sekcje Next i Current w PLAN.md."""
    plan_path = plan or (project_dir / "PLAN.md")
    if not plan_path.exists():
        typer.echo(f"[błąd] Nie znaleziono PLAN.md: {plan_path}", err=True)
        raise typer.Exit(1)

    tasks = generate_plan(project_dir, plan_path)
    typer.echo(f"[PLANist] Wygenerowano {len(tasks)} kroków:")
    for i, task in enumerate(tasks, 1):
        typer.echo(f"  {i}. {task}")


@app.command()
def validate(
    plan_path: Path = typer.Argument(
        ...,
        help="Ścieżka do PLAN.md.",
        exists=True,
        file_okay=True,
        dir_okay=False,
        resolve_path=True,
    ),
) -> None:
    """Waliduj PLAN.md — exit 0 jeśli OK, exit 1 jeśli błędy."""
    errors = validate_plan(plan_path)
    if errors:
        typer.echo("[PLANist] Błędy walidacji:", err=True)
        for err in errors:
            typer.echo(f"  - {err}", err=True)
        raise typer.Exit(1)
    typer.echo("[PLANist] PLAN.md jest poprawny.")


@app.command()
def unpack(
    payload: Path = typer.Argument(
        ...,
        help="Plik JSON z payload Wizarda.",
        exists=True,
        file_okay=True,
        dir_okay=False,
        resolve_path=True,
    ),
    out: Path = typer.Option(
        Path("."),
        "--out", "-o",
        help="Katalog wyjściowy (musi istnieć).",
        resolve_path=True,
    ),
) -> None:
    """Rozpakuj JSON payload Wizarda do 4 plików MD projektu."""
    from .pcc_unpack import unpack_payload

    created = unpack_payload(payload, out)
    typer.echo(f"[PLANist] Utworzono {len(created)} plików:")
    for path in created:
        typer.echo(f"  {path}")


def main() -> None:
    app()


if __name__ == "__main__":
    main()
