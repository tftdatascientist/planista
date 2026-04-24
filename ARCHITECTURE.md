## Overview
<!-- SECTION:overview -->
PLANist to moduł CC Dev System generujący i walidujący PLAN.md w formacie PCC v2.0. Czyta kontekst projektu (CLAUDE.md, ARCHITECTURE.md, CONVENTIONS.md), ocenia wagę projektu przez ImportanceScorer, generuje kroki przez `cc --print`, zapisuje do PLAN.md przez PlanWriter. Integruje się z CEM przez PlanistRunner (QThread) i PlanistPanel (PySide6). ProjectantPanel w CEM wyświetla PLAN.md z widokiem diff i semantycznymi sekcjami PCC.
<!-- /SECTION:overview -->

## Directory Structure

```
planist/
├── src/
│   ├── __init__.py
│   ├── context_reader.py      # ProjectContext, read_context()
│   ├── importance_scorer.py   # ImportanceScore, score()
│   ├── plan_writer.py         # PlanWriter API (write_section, set_next/current, append_done/log)
│   ├── planner.py             # generate_plan() — główna orchestracja
│   ├── validator.py           # validate_plan() — walidacja PCC v2.0
│   ├── pcc_unpack.py          # unpack_payload() — JSON payload → 4 pliki MD
│   ├── cli.py                 # Typer CLI: planist run / validate / unpack
│   ├── planist_runner.py      # PlanistRunner (QObject) + _PlanistWorker (QThread)
│   └── planist_panel.py       # PlanistPanel — widget PySide6 do osadzenia w CEM
├── templates/
│   └── plan_template.md       # Szablon PLAN.md PCC v2.0
├── tests/
│   ├── __init__.py
│   ├── test_planner.py        # ContextReader, ImportanceScorer, PlanWriter (15 testów)
│   ├── test_validator.py      # validator.py (8 testów)
│   ├── test_pcc_unpack.py     # pcc_unpack.py (7 testów)
│   └── test_runner_logic.py   # _generate_wrapper, _validate_wrapper (8 testów)
├── logs/
│   ├── changelog.jsonl
│   └── snapshots/             # Snapshoty plików MD przy inicjalizacji projektu
├── PLAN.md
├── CLAUDE.md
├── ARCHITECTURE.md
├── CONVENTIONS.md
└── pyproject.toml
```

## Components
<!-- SECTION:components -->
- Moduł | Plik(i) | Odpowiedzialność
--- | --- | ---
- ContextReader | src/context_reader.py | Odczyt CLAUDE/ARCH/CONV/PLAN przez markery SECTION; ProjectContext z właściwościami goal, stack, has_client, component_count
- ImportanceScorer | src/importance_scorer.py | Ocena wagi projektu (0.0–1.0): klient (+0.35), złożoność (+0.30/0.15), sygnały ryzyka (+0.20), stack (+0.15); granularność 3/5/8 kroków
- PlanWriter | src/plan_writer.py | API PLAN.md PCC v2.0: write_section, set_next_tasks, set_current_task, append_done, append_session_log, update_meta
- Planner | src/planner.py | Orchestracja: read_context → score → _build_prompt → _call_cc → set_next/current/log
- Validator | src/validator.py | Walidacja PCC v2.0: nagłówek, 5 sekcji, pola meta ([ \t]* nie \s*), status enum, current.task, session_log
- PccUnpack | src/pcc_unpack.py | JSON payload Wizarda → 4 pliki MD (PLAN/CLAUDE/ARCH/CONV) z szablonów stringowych
- CLI | src/cli.py | Typer: `planist run <dir>` / `planist validate <plan>` / `planist unpack <json>`
- PlanistRunner | src/planist_runner.py | QObject z _PlanistWorker(QThread); sygnały: plan_ready(list), validate_done(list), run_error(str), operation_started(str)
- PlanistPanel | src/planist_panel.py | Widget PySide6: [Generuj plan] [Waliduj] + QListWidget kroków + log; set_project(Path)
<!-- /SECTION:components -->

## External Dependencies
<!-- SECTION:external_deps -->
- Lib/API | Cel | Wersja
--- | --- | ---
- Typer | CLI do uruchamiania PLANista z linii poleceń | latest
- PySide6 | Widget PlanistPanel + PlanistRunner (QThread) | Qt6
- pytest | Testy jednostkowe — 38 testów, 100% pass | latest
- pathlib (stdlib) | Obsługa ścieżek plików MD | Python 3.11+
- difflib (stdlib) | Obliczanie diff w DiffView (CEM) | Python 3.11+
<!-- /SECTION:external_deps -->

## Constraints
<!-- SECTION:constraints -->
- Agent edytuje wyłącznie PLAN.md w trakcie rundy — pozostałe pliki (ARCH, CONV, CLAUDE) są chronione
- Parsowanie PLAN.md wyłącznie przez markery SECTION (nie nagłówki ##)
- WorkflowRunner / PlanistRunner zawsze w QThread — nigdy synchronicznie w UI thread
- _call_cc() używa subprocess ["cc", "--print", prompt] — wymaga CC w PATH
<!-- /SECTION:constraints -->

## Data Flow
<!-- SECTION:data_flow -->
```
[CLI: planist run <project_dir>]
  → generate_plan(project_dir, plan_path)
      → read_context(project_dir)          # czyta CLAUDE/ARCH/CONV/PLAN
          → ProjectContext{sections, goal, stack, has_client, component_count}
      → score(ctx)                         # ImportanceScore{value, granularity, rationale}
      → _build_prompt(ctx, importance)     # buduje prompt z kontekstem i graluarnością
      → _call_cc(prompt)                   # subprocess cc --print → list[str]
      → set_next_tasks(plan_path, tasks)   # zapisuje sekcję next
      → set_current_task(plan_path, tasks[0])
      → update_meta(plan_path, status="active")
      → append_session_log(plan_path, ...)
      → return tasks

[CEM: PlanistRunner.run_generate(project_dir)]
  → _PlanistWorker.run()                   # QThread
      → _generate_wrapper(project_dir, plan_path)
          → generate_plan(...)
      → finished.emit(True, tasks)
  → PlanistRunner._on_finished("generate", True, tasks)
      → plan_ready.emit(tasks)
  → PlanistPanel._on_plan_ready(tasks)     # aktualizuje UI

[CEM: ProjectantPanel — PLAN.md selected]
  → PlanView.load(path)
      → _snapshot = text                   # punkt odniesienia dla diff
      → DiffView.set_baseline(text)
      → PlanSectionsPanel.load(text, path)
          → _detect_section_role(name, body)  # mapowanie semantyczne po zawartości
  → edytor zmieniony → DiffView.update(current)  # debounce 400ms
  → "Zapisz zadanie" → PlanSectionsPanel._save_current_task()
      → write_section(text, "current", build_dict({task: ..., started: ...}))
      → plan_path.write_text(...)
      → task_saved.emit() → PlanView._on_task_saved() → reload edytora
```
<!-- /SECTION:data_flow -->

## Decisions
<!-- SECTION:decisions -->
- [x] 1. PLAN.md jako jedyny plik edytowalny w sesji — upraszcza synchronizację i eliminuje konflikty zapisu między modułami. | 2026-04-24 | AI Wizard
- [x] 2. Granularność kroków zależna od ważności projektu — im ważniejszy i mniej znany użytkownikowi, tym mniejsze i bardziej weryfikowalne kroki. | 2026-04-24 | AI Wizard
- [x] 3. Brak importu runtime z repo PCC — integracja wyłącznie przez pliki MD na dysku, co zapewnia niezależność modułów. | 2026-04-24 | AI Wizard
- [x] 4. Wejście wyłącznie przez istniejące dokumenty projektu — Planista nie pyta użytkownika interaktywnie, lecz czyta kontekst z plików. | 2026-04-24 | AI Wizard
- [x] 5. DiffView używa snapshot przy otwarciu pliku jako baseline — pokazuje zmiany bieżącej sesji edycji, a nie historyczne delty. | 2026-04-24 | tftdatascientist
- [x] 6. _detect_section_role() mapuje po zawartości nie po nazwie markera — `[decisions]` z numerowanymi checkboxami → "Decyzje", `[current]` z task+started → "Stan rundy". | 2026-04-24 | tftdatascientist
- [x] 7. Regex [ \t]* zamiast \s* przy walidacji pustych pól — zapobiega false-negative gdy wartość jest na kolejnej linii. | 2026-04-24 | tftdatascientist
<!-- /SECTION:decisions -->
