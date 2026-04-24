"""PlanistPanel — widget PySide6 do osadzenia w CEM (zakładka lub toolbar).

Użycie w ProjectantPanel lub main_window:
    from planist.src.planist_panel import PlanistPanel
    panel = PlanistPanel(parent=self)
    panel.set_project(Path("/ścieżka/projektu"))
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .planist_runner import PlanistRunner
from .validator import validate_plan

_BTN = (
    "QPushButton { background: #2d3a4a; color: #61afef; border: 1px solid #3a4a5c;"
    " border-radius: 3px; padding: 4px 12px; font-size: 11px; }"
    "QPushButton:hover { background: #3a4a5c; }"
    "QPushButton:disabled { color: #5c6370; background: #21252b; }"
)
_BTN_WARN = (
    "QPushButton { background: #4a2d2d; color: #e06c75; border: 1px solid #5c3a3a;"
    " border-radius: 3px; padding: 4px 12px; font-size: 11px; }"
    "QPushButton:hover { background: #5c3a3a; }"
    "QPushButton:disabled { color: #5c6370; background: #21252b; }"
)
_LABEL = "color: #abb2bf; font-size: 11px; padding: 2px 0;"
_LABEL_TITLE = "color: #e5c07b; font-size: 11px; font-weight: bold; padding: 2px 0;"
_LIST = (
    "QListWidget { background: #21252b; color: #abb2bf; border: 1px solid #3e4451; font-size: 11px; }"
    "QListWidget::item { padding: 3px 6px; }"
    "QListWidget::item:selected { background: #3e4451; color: #98c379; }"
)
_LOG = (
    "QPlainTextEdit { background: #1e2127; color: #5c6370; border: 1px solid #3e4451;"
    " font-size: 10px; }"
)


class PlanistPanel(QWidget):
    """Minimalny panel PLANist — przycisk 'Generuj plan' + lista zadań + log walidacji."""

    plan_generated = Signal(list)   # list[str] — dla innych paneli CEM

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._project_path: Path | None = None
        self._runner = PlanistRunner(self)
        self._runner.plan_ready.connect(self._on_plan_ready)
        self._runner.validate_done.connect(self._on_validate_done)
        self._runner.run_error.connect(self._on_error)
        self._runner.operation_started.connect(self._on_op_started)
        self._setup_ui()

    def set_project(self, path: Path) -> None:
        self._project_path = path
        self._path_label.setText(str(path))
        self._refresh_buttons()
        self._task_list.clear()
        self._log.clear()

    # ------------------------------------------------------------------
    # UI setup
    # ------------------------------------------------------------------

    def _setup_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        # Header
        title = QLabel("PLANist — generator planu projektu")
        title.setStyleSheet(_LABEL_TITLE)
        root.addWidget(title)

        self._path_label = QLabel("Brak projektu")
        self._path_label.setStyleSheet("color: #5c6370; font-size: 10px;")
        root.addWidget(self._path_label)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #3e4451;")
        root.addWidget(sep)

        # Buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        self._btn_generate = QPushButton("Generuj plan")
        self._btn_generate.setStyleSheet(_BTN)
        self._btn_generate.setToolTip("Odczytaj kontekst projektu i wygeneruj sekcję Next w PLAN.md")
        self._btn_generate.clicked.connect(self._on_generate)
        btn_row.addWidget(self._btn_generate)

        self._btn_validate = QPushButton("Waliduj PLAN.md")
        self._btn_validate.setStyleSheet(_BTN)
        self._btn_validate.setToolTip("Sprawdź poprawność PLAN.md (PCC v2.0)")
        self._btn_validate.clicked.connect(self._on_validate)
        btn_row.addWidget(self._btn_validate)

        btn_row.addStretch()

        self._status_label = QLabel()
        self._status_label.setStyleSheet(_LABEL)
        btn_row.addWidget(self._status_label)

        root.addLayout(btn_row)

        # Task list
        tasks_lbl = QLabel("Wygenerowane kroki (Next)")
        tasks_lbl.setStyleSheet(_LABEL_TITLE)
        root.addWidget(tasks_lbl)

        self._task_list = QListWidget()
        self._task_list.setStyleSheet(_LIST)
        self._task_list.setMaximumHeight(160)
        root.addWidget(self._task_list)

        # Log
        log_lbl = QLabel("Log / walidacja")
        log_lbl.setStyleSheet(_LABEL_TITLE)
        root.addWidget(log_lbl)

        self._log = QPlainTextEdit()
        self._log.setReadOnly(True)
        self._log.setFont(QFont("Consolas", 9))
        self._log.setStyleSheet(_LOG)
        self._log.setMaximumHeight(100)
        root.addWidget(self._log)

        root.addStretch()
        self._refresh_buttons()

    # ------------------------------------------------------------------
    # Button handlers
    # ------------------------------------------------------------------

    def _on_generate(self) -> None:
        if self._project_path is None or self._runner.is_busy():
            return
        self._task_list.clear()
        self._log.clear()
        self._runner.run_generate(self._project_path)

    def _on_validate(self) -> None:
        if self._project_path is None or self._runner.is_busy():
            return
        plan = self._project_path / "PLAN.md"
        if not plan.exists():
            self._log.setPlainText("Brak PLAN.md w katalogu projektu.")
            return
        self._log.clear()
        self._runner.run_validate(plan)

    def _refresh_buttons(self) -> None:
        has_project = self._project_path is not None
        busy = self._runner.is_busy()
        self._btn_generate.setEnabled(has_project and not busy)
        self._btn_validate.setEnabled(has_project and not busy)

    # ------------------------------------------------------------------
    # Signal handlers
    # ------------------------------------------------------------------

    def _on_op_started(self, op: str) -> None:
        labels = {"generate": "Generuję plan...", "validate": "Walidacja..."}
        self._status_label.setText(labels.get(op, "Praca..."))
        self._refresh_buttons()

    def _on_plan_ready(self, tasks: list) -> None:
        self._status_label.setText(f"Gotowe — {len(tasks)} kroków")
        self._task_list.clear()
        for i, task in enumerate(tasks, 1):
            item = QListWidgetItem(f"{i}. {task}")
            item.setForeground(Qt.GlobalColor.white)
            self._task_list.addItem(item)
        self._log.appendPlainText(f"[OK] Wygenerowano {len(tasks)} kroków w PLAN.md")
        self.plan_generated.emit(tasks)
        self._refresh_buttons()

    def _on_validate_done(self, errors: list) -> None:
        if errors:
            self._status_label.setText(f"Błędy: {len(errors)}")
            self._log.appendPlainText(f"[BŁĄD] {len(errors)} problem(ów):")
            for err in errors:
                self._log.appendPlainText(f"  • {err}")
        else:
            self._status_label.setText("PLAN.md — OK")
            self._log.appendPlainText("[OK] PLAN.md jest poprawny (PCC v2.0)")
        self._refresh_buttons()

    def _on_error(self, message: str) -> None:
        self._status_label.setText("Błąd!")
        self._log.appendPlainText(f"[ERR] {message}")
        self._refresh_buttons()
