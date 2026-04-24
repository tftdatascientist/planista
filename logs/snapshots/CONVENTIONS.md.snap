## Naming
<!-- SECTION:naming -->
- Pliki: snake_case (np. plan_parser.py, notion_sync.py); klasy: PascalCase (np. WorkflowRunner, PlanValidator); funkcje i metody: snake_case z czasownikiem (np. plan_flush, read_section, append_session_log); zmienne: snake_case, bez skrótów jednoliterowych poza pętlami (i, j OK).
<!-- /SECTION:naming -->

## File Layout
<!-- SECTION:file_layout -->
- planista/
- ├── src/
- │   ├── planner.py
- │   ├── context_reader.py
- │   ├── plan_writer.py
- │   └── importance_scorer.py
- ├── templates/
- │   └── plan_template.md
- ├── tests/
- │   └── test_planner.py
- ├── PLAN.md
- └── pyproject.toml
<!-- /SECTION:file_layout -->

## Code Style
<!-- SECTION:code_style -->
- Każdy moduł eksponuje publiczne API na górze pliku, implementacja poniżej; funkcje pomocnicze prywatne oznaczane podkreśleniem (_parse_meta, _build_payload); importy w kolejności: stdlib → third-party → local, oddzielone pustą linią.
- PEP8 obowiązkowo; max długość linii 100 znaków (wyjątek: długie URL w komentarzach); wcięcia 4 spacje, brak tabulatorów; bloki logiczne oddzielone jedną pustą linią, klasy i funkcje top-level — dwiema.
<!-- /SECTION:code_style -->

## Commit Style
<!-- SECTION:commit_style -->
- Prefiks commit message: feat / fix / docs / test / refactor / chore, np. 'feat: dodaj plan_validate z listą błędów'; opis w trybie rozkazującym, po polsku lub angielsku konsekwentnie w projekcie; branch nazwy: feature/<nazwa>, fix/<nazwa>; squash przed merge do main.
<!-- /SECTION:commit_style -->

## Testing
<!-- SECTION:testing -->
- Wszystkie testy w katalogu tests/, nazwy plików test_<modul>.py; każdy test testuje jeden przypadek, nazwa opisuje scenariusz (test_plan_flush_clears_current_and_next); fixtures współdzielone w conftest.py; cel pokrycia: min 80% dla modułów core (controller, validator, skill).
<!-- /SECTION:testing -->

## Anti-patterns
<!-- SECTION:anti_patterns -->
<!-- /SECTION:anti_patterns -->
