"""PlanistRunner — async wrapper dla PLANista w CEM (QThread / QObject).

Wzorowany na WorkflowRunner z src/workflow.py — uruchamia generate_plan()
w tle i emituje wynik przez sygnały Qt, nigdy synchronicznie w UI thread.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, QThread, Signal

from .planner import generate_plan
from .validator import validate_plan


# ---------------------------------------------------------------------------
# Worker thread
# ---------------------------------------------------------------------------

class _PlanistWorker(QThread):
    """Wykonuje pojedynczą operację PLANista w osobnym wątku."""

    finished = Signal(bool, object)   # (ok, payload: list[str] | str)
    progress = Signal(str)            # komunikaty pośrednie

    def __init__(self, fn: Callable, *args) -> None:
        super().__init__()
        self._fn = fn
        self._args = args

    def run(self) -> None:
        try:
            result = self._fn(*self._args)
            self.finished.emit(True, result)
        except Exception as exc:
            self.finished.emit(False, str(exc))


# ---------------------------------------------------------------------------
# Public runner — API dla CEM
# ---------------------------------------------------------------------------

class PlanistRunner(QObject):
    """Uruchamia operacje PLANista w tle i emituje wyniki przez sygnały.

    Sygnały:
        plan_ready(list[str])   — generowanie zakończone; lista wygenerowanych kroków
        validate_done(list[str])— walidacja zakończona; lista błędów (pusta = OK)
        run_error(str)          — błąd krytyczny (wyjątek)
        operation_started(str)  — nazwa operacji, która właśnie ruszyła
    """

    plan_ready = Signal(list)        # list[str] — wygenerowane zadania
    validate_done = Signal(list)     # list[str] — błędy walidacji ([] = OK)
    run_error = Signal(str)          # komunikat błędu
    operation_started = Signal(str)  # "generate" | "validate"

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._workers: list[_PlanistWorker] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run_generate(self, project_dir: Path, plan_path: Path | None = None) -> None:
        """Uruchom generowanie planu w tle."""
        effective_plan = plan_path or (project_dir / "PLAN.md")
        self.operation_started.emit("generate")
        self._start(_generate_wrapper, project_dir, effective_plan, "generate")

    def run_validate(self, plan_path: Path) -> None:
        """Uruchom walidację PLAN.md w tle."""
        self.operation_started.emit("validate")
        self._start(_validate_wrapper, plan_path, "validate")

    def is_busy(self) -> bool:
        return any(w.isRunning() for w in self._workers)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _start(self, fn: Callable, *args) -> None:
        op_name = args[-1]          # ostatni arg to nazwa operacji
        fn_args = args[:-1]
        worker = _PlanistWorker(fn, *fn_args)
        worker.finished.connect(lambda ok, payload: self._on_finished(op_name, ok, payload))
        worker.finished.connect(lambda: self._cleanup(worker))
        self._workers.append(worker)
        worker.start()

    def _on_finished(self, op_name: str, ok: bool, payload: object) -> None:
        if not ok:
            self.run_error.emit(str(payload))
            return
        if op_name == "generate":
            self.plan_ready.emit(payload)
        elif op_name == "validate":
            self.validate_done.emit(payload)

    def _cleanup(self, worker: _PlanistWorker) -> None:
        if worker in self._workers:
            self._workers.remove(worker)


# ---------------------------------------------------------------------------
# Thin wrappers (plain functions — łatwe do testowania bez Qt)
# ---------------------------------------------------------------------------

def _generate_wrapper(project_dir: Path, plan_path: Path) -> list[str]:
    return generate_plan(project_dir, plan_path)


def _validate_wrapper(plan_path: Path) -> list[str]:
    return validate_plan(plan_path)
