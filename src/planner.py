"""Planner — główna logika generowania planu na podstawie celu i kontekstu."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from .context_reader import ProjectContext, read_context
from .importance_scorer import ImportanceScore, score
from .plan_writer import (
    append_session_log,
    set_current_task,
    set_next_tasks,
    update_meta,
)


def _build_prompt(ctx: ProjectContext, importance: ImportanceScore) -> str:
    return f"""Jesteś asystentem planowania projektów CC Dev System.

## Cel projektu
{ctx.goal}

## Stack
{ctx.stack}

## Ważność projektu
Wartość: {importance.value} — {importance.rationale}
Sugerowana liczba kroków: {importance.granularity}

## Kontekst (sekcje z dokumentów)
{json.dumps({k: v[:400] for k, v in ctx.sections.items()}, ensure_ascii=False, indent=2)}

## Zadanie
Wygeneruj dokładnie {importance.granularity} kolejnych kroków implementacji dla tego projektu.
Każdy krok powinien być konkretny, weryfikowalny i zaczynać się od bezokolicznika.
Odpowiedz wyłącznie listą JSON, np.:
["Zaimplementować X", "Dodać testy dla Y", "Zaktualizować PLAN.md po kroku Z"]
"""


def _call_cc(prompt: str) -> list[str]:
    result = subprocess.run(
        ["cc", "--print", prompt],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output = result.stdout.strip()
    try:
        start = output.index("[")
        end = output.rindex("]") + 1
        return json.loads(output[start:end])
    except (ValueError, json.JSONDecodeError):
        lines = [line.strip("- []").strip() for line in output.splitlines() if line.strip()]
        return [line for line in lines if len(line) > 5][:10]


def generate_plan(project_dir: Path, plan_path: Path | None = None) -> list[str]:
    if plan_path is None:
        plan_path = project_dir / "PLAN.md"

    ctx = read_context(project_dir)
    importance = score(ctx)

    print(f"[PLANist] Ważność projektu: {importance.value} — {importance.rationale}", file=sys.stderr)
    print(f"[PLANist] Generuję {importance.granularity} kroków...", file=sys.stderr)

    tasks = _call_cc(_build_prompt(ctx, importance))

    if not tasks:
        tasks = ["Zdefiniować cel i zakres w PLAN.md", "Zaimplementować pierwszy moduł", "Napisać testy podstawowe"]

    set_next_tasks(plan_path, tasks)
    set_current_task(plan_path, tasks[0])
    update_meta(plan_path, status="active")
    append_session_log(plan_path, f"PLANist wygenerował {len(tasks)} kroków (ważność={importance.value})")

    return tasks
