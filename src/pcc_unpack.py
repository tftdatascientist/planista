"""pcc_unpack — JSON payload Wizarda → 4 pliki MD projektu."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


TEMPLATE_PLAN = """\
<!-- PLAN v2.0 -->

## Meta
<!-- SECTION:meta -->
- status: draft
- goal: {goal}
- session: 1
- updated: {date}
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

## Blockers
<!-- SECTION:blockers -->
<!-- /SECTION:blockers -->

## Session Log
<!-- SECTION:session_log -->
- {date} | Projekt zainicjalizowany przez AI Wizard
<!-- /SECTION:session_log -->
"""

TEMPLATE_CLAUDE = """\
# {name}

<!-- SECTION:project -->
- name: {name}
- type: {type}
- client: {client}
<!-- /SECTION:project -->

<!-- SECTION:stack -->
{stack}
<!-- /SECTION:stack -->
"""

TEMPLATE_ARCHITECTURE = """\
## Overview
<!-- SECTION:overview -->
{overview}
<!-- /SECTION:overview -->

## Components
<!-- SECTION:components -->
<!-- /SECTION:components -->

## External Dependencies
<!-- SECTION:external_deps -->
<!-- /SECTION:external_deps -->

## Data Flow
<!-- SECTION:data_flow -->
<!-- /SECTION:data_flow -->

## Decisions
<!-- SECTION:decisions -->
<!-- /SECTION:decisions -->
"""

TEMPLATE_CONVENTIONS = """\
## Naming
<!-- SECTION:naming -->
<!-- /SECTION:naming -->

## Code Style
<!-- SECTION:code_style -->
<!-- /SECTION:code_style -->

## Testing
<!-- SECTION:testing -->
<!-- /SECTION:testing -->
"""


def unpack_payload(payload_path: Path, out_dir: Path) -> list[Path]:
    data = json.loads(payload_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    name = data.get("name", "Projekt")
    goal = data.get("goal", "")
    project_type = data.get("type", "")
    client = data.get("client", "")
    stack = data.get("stack", "")
    overview = data.get("overview", goal)

    files: dict[str, str] = {
        "PLAN.md": TEMPLATE_PLAN.format(goal=goal, date=now),
        "CLAUDE.md": TEMPLATE_CLAUDE.format(
            name=name, type=project_type, client=client, stack=stack
        ),
        "ARCHITECTURE.md": TEMPLATE_ARCHITECTURE.format(overview=overview),
        "CONVENTIONS.md": TEMPLATE_CONVENTIONS,
    }

    created: list[Path] = []
    for filename, content in files.items():
        path = out_dir / filename
        path.write_text(content, encoding="utf-8")
        created.append(path)

    return created
