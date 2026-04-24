"""PlanValidator — walidacja PLAN.md bez modyfikacji (exit 0/1)."""

from __future__ import annotations

import re
from pathlib import Path

REQUIRED_SECTIONS = ["meta", "current", "next", "done", "session_log"]
REQUIRED_META_FIELDS = ["status", "goal", "session", "updated"]
VALID_STATUSES = {"draft", "active", "paused", "done"}

SECTION_RE = re.compile(
    r"<!--\s*SECTION:(?P<name>\w+)\s*-->(?P<body>.*?)<!--\s*/SECTION:\w+\s*-->",
    re.DOTALL,
)


def _parse_sections(text: str) -> dict[str, str]:
    return {m.group("name"): m.group("body").strip() for m in SECTION_RE.finditer(text)}


def validate_plan(plan_path: Path) -> list[str]:
    errors: list[str] = []

    if not plan_path.exists():
        return [f"Plik nie istnieje: {plan_path}"]

    text = plan_path.read_text(encoding="utf-8")

    if "<!-- PLAN v2.0 -->" not in text:
        errors.append("Brak nagłówka <!-- PLAN v2.0 -->")

    sections = _parse_sections(text)

    for name in REQUIRED_SECTIONS:
        if name not in sections:
            errors.append(f"Brak sekcji: {name}")

    meta = sections.get("meta", "")
    for field in REQUIRED_META_FIELDS:
        if not re.search(rf"^-\s*{field}:[ \t]*\S", meta, re.MULTILINE):
            errors.append(f"Sekcja meta: brak lub puste pole '{field}'")

    status_match = re.search(r"-\s*status:\s*(\S+)", meta)
    if status_match and status_match.group(1) not in VALID_STATUSES:
        errors.append(
            f"Pole 'status' ma niedozwoloną wartość '{status_match.group(1)}'. "
            f"Dozwolone: {', '.join(sorted(VALID_STATUSES))}"
        )

    current = sections.get("current", "")
    if not re.search(r"^-\s*task:[ \t]*\S", current, re.MULTILINE):
        errors.append("Sekcja current: brak lub puste pole 'task'")

    session_log = sections.get("session_log", "")
    if not session_log.strip():
        errors.append("Sekcja session_log jest pusta — wymagany co najmniej jeden wpis")

    return errors
