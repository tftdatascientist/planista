# PLANist

<!-- SECTION:project -->
- name: PLANist
- type:
- client:
- stack: Python 3.11+ · Typer ·  pytest · PCC v2.0 (własny format MD)
<!-- /SECTION:project -->

Moduł CC Dev System uzupełniający PLAN.md w oparciu o cel projektu, kontekst i preferencje użytkownika.

## Instrukcje dla agenta

Agent edytuje wyłącznie `PLAN.md` w trakcie rundy.
Pozostałe pliki (`ARCHITECTURE.md`, `CONVENTIONS.md`) są chronione.

## Stack
<!-- SECTION:stack -->
- Python 3.11+ · Typer ·  pytest · PCC v2.0 (własny format MD)
<!-- /SECTION:stack -->

## Key Files
<!-- SECTION:key_files -->
- Plik | Rola
--- | ---
- `src/context_reader.py` | ProjectContext, read_context() — odczyt CLAUDE/ARCH/CONV/PLAN przez SECTION
- `src/importance_scorer.py` | ImportanceScore, score() — ocena wagi projektu (0–1.0, granularność 3/5/8)
- `src/plan_writer.py` | PlanWriter API PCC v2.0: write_section, set_next/current, append_done/log
- `src/planner.py` | generate_plan() — orchestracja: kontekst → prompt → cc --print → zapis
- `src/validator.py` | validate_plan() — walidacja PCC v2.0, zwraca list[str] błędów
- `src/pcc_unpack.py` | unpack_payload() — JSON payload Wizarda → 4 pliki MD projektu
- `src/cli.py` | Typer CLI: planist run / validate / unpack
- `src/planist_runner.py` | PlanistRunner (QObject) + _PlanistWorker (QThread) — integracja CEM
- `src/planist_panel.py` | PlanistPanel — widget PySide6 do osadzenia w CEM (set_project, plan_generated)
<!-- /SECTION:key_files -->

## Zasady kodowania

- Parsowanie PLAN.md wyłącznie przez `template_parser` (markery `SECTION`) z fallback regex dla legacy
- Żadna funkcja nie modyfikuje plików poza PLAN.md w trakcie sesji CC
- WorkflowRunner zawsze w QThread — nigdy synchronicznie w UI thread
- Szczegółowość planowania proporcjonalna do wagi projektu: więcej kroków = projekt ważniejszy/trudniejszy

## Uruchomienie

# Uruchomienie walidatora planu
python src/validator.py ./MojProjekt/PLAN.md

# Rozpakowanie payload JSON do plików MD
python src/pcc_unpack.py payload.json --out ./MojProjekt

# Testy
pytest tests/ -v

## Off-limits w trakcie rundy

- Nie edytuj `CLAUDE.md`, `ARCHITECTURE.md`, `CONVENTIONS.md` bezpośrednio
- Nie commituj bez walidacji
