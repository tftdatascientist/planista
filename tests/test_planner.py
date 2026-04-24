"""Testy jednostkowe: ContextReader, ImportanceScorer, PlanWriter."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from src.context_reader import ProjectContext, read_context
from src.importance_scorer import score
from src.plan_writer import (
    append_done,
    append_session_log,
    read_plan,
    set_current_task,
    set_next_tasks,
    update_meta,
    write_section,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

MINIMAL_PLAN = textwrap.dedent("""\
    <!-- PLAN v2.0 -->

    ## Meta
    <!-- SECTION:meta -->
    - status: active
    - goal: Testowy projekt
    - session: 1
    - updated: 2026-01-01 00:00
    <!-- /SECTION:meta -->

    ## Current
    <!-- SECTION:current -->
    - task:
    - file:
    - started:
    <!-- /SECTION:current -->

    ## Next
    <!-- SECTION:next -->
    <!-- /SECTION:next -->

    ## Done
    <!-- SECTION:done -->
    <!-- /SECTION:done -->

    ## Session Log
    <!-- SECTION:session_log -->
    <!-- /SECTION:session_log -->
""")

MINIMAL_CLAUDE = textwrap.dedent("""\
    # MyProject

    <!-- SECTION:project -->
    - name: MyProject
    - type: tool
    - client: Acme Corp
    <!-- /SECTION:project -->

    <!-- SECTION:stack -->
    Python 3.12 · FastAPI · pytest
    <!-- /SECTION:stack -->
""")


@pytest.fixture()
def project_dir(tmp_path: Path) -> Path:
    (tmp_path / "CLAUDE.md").write_text(MINIMAL_CLAUDE, encoding="utf-8")
    return tmp_path


@pytest.fixture()
def plan_file(tmp_path: Path) -> Path:
    p = tmp_path / "PLAN.md"
    p.write_text(MINIMAL_PLAN, encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# ContextReader
# ---------------------------------------------------------------------------

class TestContextReader:
    def test_read_context_loads_sections(self, project_dir: Path) -> None:
        ctx = read_context(project_dir)
        assert "project" in ctx.sections
        assert "stack" in ctx.sections

    def test_has_client_true_when_client_set(self, project_dir: Path) -> None:
        ctx = read_context(project_dir)
        assert ctx.has_client is True

    def test_has_client_false_when_empty(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text(
            "<!-- SECTION:project -->\n- name: X\n- client:\n<!-- /SECTION:project -->",
            encoding="utf-8",
        )
        ctx = read_context(tmp_path)
        assert ctx.has_client is False

    def test_missing_docs_do_not_raise(self, tmp_path: Path) -> None:
        ctx = read_context(tmp_path)
        assert ctx.sections == {}

    def test_goal_extracted_from_plan(self, tmp_path: Path) -> None:
        (tmp_path / "PLAN.md").write_text(
            "<!-- SECTION:meta -->\n- goal: Zbudować API\n<!-- /SECTION:meta -->",
            encoding="utf-8",
        )
        ctx = read_context(tmp_path)
        assert "Zbudować API" in ctx.goal


# ---------------------------------------------------------------------------
# ImportanceScorer
# ---------------------------------------------------------------------------

class TestImportanceScorer:
    def _ctx(self, **kwargs: object) -> ProjectContext:
        ctx = ProjectContext(root=Path("."))
        for k, v in kwargs.items():
            ctx.sections[k] = str(v)
        return ctx

    def test_client_project_scores_higher(self) -> None:
        with_client = ProjectContext(root=Path("."))
        with_client.sections["project"] = "- client: Acme"
        no_client = ProjectContext(root=Path("."))
        assert score(with_client).value > score(no_client).value

    def test_granularity_increases_with_importance(self) -> None:
        high = ProjectContext(root=Path("."))
        high.sections["project"] = "- client: Corp"
        high.sections["components"] = "\n-\n-\n-\n-\n-\n-\n-"
        high.sections["meta"] = "- goal: migracja do kubernetes"
        low = ProjectContext(root=Path("."))
        assert score(high).granularity >= score(low).granularity

    def test_score_capped_at_one(self) -> None:
        ctx = ProjectContext(root=Path("."))
        ctx.sections["project"] = "- client: BigCorp"
        ctx.sections["components"] = "\n-" * 10
        ctx.sections["meta"] = "- goal: auth security kubernetes kafka"
        assert score(ctx).value <= 1.0


# ---------------------------------------------------------------------------
# PlanWriter
# ---------------------------------------------------------------------------

class TestPlanWriter:
    def test_write_section_updates_existing(self, plan_file: Path) -> None:
        write_section(plan_file, "next", "- [ ] Nowe zadanie")
        text = read_plan(plan_file)
        assert "Nowe zadanie" in text

    def test_set_next_tasks_writes_checkbox_list(self, plan_file: Path) -> None:
        set_next_tasks(plan_file, ["Zadanie A", "Zadanie B"])
        text = read_plan(plan_file)
        assert "- [ ] Zadanie A" in text
        assert "- [ ] Zadanie B" in text

    def test_set_current_task_updates_task_field(self, plan_file: Path) -> None:
        set_current_task(plan_file, "Implementacja modułu X")
        text = read_plan(plan_file)
        assert "Implementacja modułu X" in text

    def test_append_done_adds_checkbox(self, plan_file: Path) -> None:
        append_done(plan_file, "Skonfigurować środowisko")
        text = read_plan(plan_file)
        assert "- [x] Skonfigurować środowisko" in text

    def test_append_session_log_adds_entry(self, plan_file: Path) -> None:
        append_session_log(plan_file, "Sesja 2 zakończona")
        text = read_plan(plan_file)
        assert "Sesja 2 zakończona" in text

    def test_update_meta_changes_status(self, plan_file: Path) -> None:
        update_meta(plan_file, status="done")
        text = read_plan(plan_file)
        assert "- status: done" in text

    def test_update_meta_increments_session(self, plan_file: Path) -> None:
        update_meta(plan_file, session_increment=True)
        text = read_plan(plan_file)
        assert "- session: 2" in text
