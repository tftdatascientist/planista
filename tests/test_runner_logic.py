"""Testy logiki PlanistRunner — bez Qt (testujemy plain-function wrappery)."""

from __future__ import annotations

import json
import textwrap
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.planist_runner import _generate_wrapper, _validate_wrapper


VALID_PLAN = textwrap.dedent("""\
    <!-- PLAN v2.0 -->

    ## Meta
    <!-- SECTION:meta -->
    - status: active
    - goal: Testowy projekt
    - session: 1
    - updated: 2026-01-01 10:00
    <!-- /SECTION:meta -->

    ## Current
    <!-- SECTION:current -->
    - task: Implementacja X
    - file: src/x.py
    - started: 2026-01-01 10:00
    <!-- /SECTION:current -->

    ## Next
    <!-- SECTION:next -->
    <!-- /SECTION:next -->

    ## Done
    <!-- SECTION:done -->
    <!-- /SECTION:done -->

    ## Session Log
    <!-- SECTION:session_log -->
    - 2026-01-01 10:00 | Start
    <!-- /SECTION:session_log -->
""")

CLAUDE_MD = textwrap.dedent("""\
    <!-- SECTION:project -->
    - name: TestProject
    - type: tool
    - client:
    <!-- /SECTION:project -->

    <!-- SECTION:stack -->
    Python 3.12 · pytest
    <!-- /SECTION:stack -->
""")


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    (tmp_path / "PLAN.md").write_text(VALID_PLAN, encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text(CLAUDE_MD, encoding="utf-8")
    return tmp_path


# ---------------------------------------------------------------------------
# _validate_wrapper
# ---------------------------------------------------------------------------

class TestValidateWrapper:
    def test_valid_plan_returns_empty_list(self, project: Path) -> None:
        errors = _validate_wrapper(project / "PLAN.md")
        assert errors == []

    def test_invalid_plan_returns_errors(self, tmp_path: Path) -> None:
        p = tmp_path / "PLAN.md"
        p.write_text("# Bez nagłówka PCC", encoding="utf-8")
        errors = _validate_wrapper(p)
        assert len(errors) > 0

    def test_missing_file_returns_error(self, tmp_path: Path) -> None:
        errors = _validate_wrapper(tmp_path / "PLAN.md")
        assert any("istnieje" in e for e in errors)


# ---------------------------------------------------------------------------
# _generate_wrapper (mockujemy subprocess cc --print)
# ---------------------------------------------------------------------------

class TestGenerateWrapper:
    def _mock_tasks(self) -> list[str]:
        return ["Zadanie A", "Zadanie B", "Zadanie C"]

    def test_generate_updates_plan_next_section(self, project: Path) -> None:
        tasks = self._mock_tasks()
        with patch("src.planner._call_cc", return_value=tasks):
            result = _generate_wrapper(project, project / "PLAN.md")
        assert result == tasks
        text = (project / "PLAN.md").read_text(encoding="utf-8")
        assert "Zadanie A" in text
        assert "Zadanie B" in text

    def test_generate_returns_list_of_strings(self, project: Path) -> None:
        with patch("src.planner._call_cc", return_value=["X", "Y"]):
            result = _generate_wrapper(project, project / "PLAN.md")
        assert isinstance(result, list)
        assert all(isinstance(t, str) for t in result)

    def test_generate_falls_back_when_cc_returns_empty(self, project: Path) -> None:
        with patch("src.planner._call_cc", return_value=[]):
            result = _generate_wrapper(project, project / "PLAN.md")
        assert len(result) >= 1

    def test_generate_updates_session_log(self, project: Path) -> None:
        with patch("src.planner._call_cc", return_value=["Krok 1"]):
            _generate_wrapper(project, project / "PLAN.md")
        text = (project / "PLAN.md").read_text(encoding="utf-8")
        assert "PLANist" in text

    def test_generate_sets_current_task(self, project: Path) -> None:
        tasks = ["Pierwszy krok implementacji"]
        with patch("src.planner._call_cc", return_value=tasks):
            _generate_wrapper(project, project / "PLAN.md")
        text = (project / "PLAN.md").read_text(encoding="utf-8")
        assert "Pierwszy krok implementacji" in text
