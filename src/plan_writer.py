"""PlanWriter — zapis i aktualizacja sekcji PLAN.md (PCC v2.0)."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path


SECTION_PATTERN = (
    r"(<!--\s*SECTION:{name}\s*-->)"
    r".*?"
    r"(<!--\s*/SECTION:{name}\s*-->)"
)


def _section_re(name: str) -> re.Pattern[str]:
    return re.compile(SECTION_PATTERN.format(name=name), re.DOTALL)


def read_plan(plan_path: Path) -> str:
    return plan_path.read_text(encoding="utf-8")


def write_section(plan_path: Path, section: str, content: str) -> None:
    text = read_plan(plan_path)
    pat = _section_re(section)
    replacement = f"<!-- SECTION:{section} -->\n{content}\n<!-- /SECTION:{section} -->"
    if pat.search(text):
        text = pat.sub(replacement, text)
    else:
        text += f"\n## {section.capitalize()}\n{replacement}\n"
    plan_path.write_text(text, encoding="utf-8")


def update_meta(plan_path: Path, *, status: str | None = None, session_increment: bool = False) -> None:
    text = read_plan(plan_path)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    def _replace(key: str, value: str, body: str) -> str:
        return re.sub(rf"(- {key}:).*", rf"\1 {value}", body)

    pat = _section_re("meta")
    match = pat.search(text)
    if not match:
        return

    meta_body = match.group(0)
    if status:
        meta_body = _replace("status", status, meta_body)
    meta_body = _replace("updated", now, meta_body)

    if session_increment:
        def _inc_session(m: re.Match[str]) -> str:
            return f"- session: {int(m.group(1)) + 1}"
        meta_body = re.sub(r"- session:\s*(\d+)", _inc_session, meta_body)

    text = text[: match.start()] + meta_body + text[match.end() :]
    plan_path.write_text(text, encoding="utf-8")


def set_current_task(plan_path: Path, task: str, file: str = "") -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    content = f"- task: {task}\n- file: {file}\n- started: {now}"
    write_section(plan_path, "current", content)


def set_next_tasks(plan_path: Path, tasks: list[str]) -> None:
    lines = "\n".join(f"- [ ] {t}" for t in tasks)
    write_section(plan_path, "next", lines)


def append_done(plan_path: Path, task: str) -> None:
    text = read_plan(plan_path)
    pat = _section_re("done")
    match = pat.search(text)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = f"- [x] {task} | {now}"
    if match:
        inner = match.group(0)
        close_tag = f"<!-- /SECTION:done -->"
        inner = inner.replace(close_tag, f"{entry}\n{close_tag}")
        text = text[: match.start()] + inner + text[match.end() :]
    plan_path.write_text(text, encoding="utf-8")


def append_session_log(plan_path: Path, message: str) -> None:
    text = read_plan(plan_path)
    pat = _section_re("session_log")
    match = pat.search(text)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = f"- {now} | {message}"
    if match:
        inner = match.group(0)
        close_tag = f"<!-- /SECTION:session_log -->"
        inner = inner.replace(close_tag, f"{entry}\n{close_tag}")
        text = text[: match.start()] + inner + text[match.end() :]
    plan_path.write_text(text, encoding="utf-8")
