"""Testy walidatora PLAN.md."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from src.validator import validate_plan


VALID_PLAN = textwrap.dedent("""\
    <!-- PLAN v2.0 -->

    ## Meta
    <!-- SECTION:meta -->
    - status: active
    - goal: Zbudować coś
    - session: 1
    - updated: 2026-01-01 10:00
    <!-- /SECTION:meta -->

    ## Current
    <!-- SECTION:current -->
    - task: Implementacja modułu X
    - file: src/x.py
    - started: 2026-01-01 10:00
    <!-- /SECTION:current -->

    ## Next
    <!-- SECTION:next -->
    - [ ] Zadanie A
    <!-- /SECTION:next -->

    ## Done
    <!-- SECTION:done -->
    <!-- /SECTION:done -->

    ## Session Log
    <!-- SECTION:session_log -->
    - 2026-01-01 10:00 | Start
    <!-- /SECTION:session_log -->
""")


@pytest.fixture()
def valid_plan(tmp_path: Path) -> Path:
    p = tmp_path / "PLAN.md"
    p.write_text(VALID_PLAN, encoding="utf-8")
    return p


class TestValidator:
    def test_valid_plan_returns_no_errors(self, valid_plan: Path) -> None:
        assert validate_plan(valid_plan) == []

    def test_missing_file_returns_error(self, tmp_path: Path) -> None:
        errors = validate_plan(tmp_path / "PLAN.md")
        assert any("nie istnieje" in e for e in errors)

    def test_missing_version_header(self, tmp_path: Path) -> None:
        p = tmp_path / "PLAN.md"
        p.write_text(VALID_PLAN.replace("<!-- PLAN v2.0 -->", ""), encoding="utf-8")
        errors = validate_plan(p)
        assert any("nagłówka" in e for e in errors)

    def test_missing_section_detected(self, tmp_path: Path) -> None:
        text = VALID_PLAN.replace(
            "## Session Log\n<!-- SECTION:session_log -->\n- 2026-01-01 10:00 | Start\n<!-- /SECTION:session_log -->",
            "",
        )
        p = tmp_path / "PLAN.md"
        p.write_text(text, encoding="utf-8")
        errors = validate_plan(p)
        assert any("session_log" in e for e in errors)

    def test_invalid_status_detected(self, tmp_path: Path) -> None:
        p = tmp_path / "PLAN.md"
        p.write_text(VALID_PLAN.replace("- status: active", "- status: unknown"), encoding="utf-8")
        errors = validate_plan(p)
        assert any("status" in e for e in errors)

    def test_empty_goal_detected(self, tmp_path: Path) -> None:
        p = tmp_path / "PLAN.md"
        p.write_text(VALID_PLAN.replace("- goal: Zbudować coś", "- goal:"), encoding="utf-8")
        errors = validate_plan(p)
        assert any("goal" in e for e in errors)

    def test_empty_current_task_detected(self, tmp_path: Path) -> None:
        p = tmp_path / "PLAN.md"
        p.write_text(VALID_PLAN.replace("- task: Implementacja modułu X", "- task:"), encoding="utf-8")
        errors = validate_plan(p)
        assert any("task" in e for e in errors)

    def test_empty_session_log_detected(self, tmp_path: Path) -> None:
        p = tmp_path / "PLAN.md"
        p.write_text(
            VALID_PLAN.replace("- 2026-01-01 10:00 | Start\n", ""),
            encoding="utf-8",
        )
        errors = validate_plan(p)
        assert any("session_log" in e for e in errors)
