"""ContextReader — odczyt i parsowanie dokumentów projektu."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


SECTION_RE = re.compile(
    r"<!--\s*SECTION:(?P<name>\w+)\s*-->(?P<body>.*?)<!--\s*/SECTION:\w+\s*-->",
    re.DOTALL,
)

DOCS = ("CLAUDE.md", "ARCHITECTURE.md", "CONVENTIONS.md", "PLAN.md")


@dataclass
class ProjectContext:
    root: Path
    sections: dict[str, str] = field(default_factory=dict)
    raw: dict[str, str] = field(default_factory=dict)

    @property
    def goal(self) -> str:
        meta = self._find("meta") or ""
        match = re.search(r"-\s*goal:\s*(.+)", meta)
        return match.group(1).strip() if match else ""

    @property
    def stack(self) -> str:
        return self._find("stack") or ""

    @property
    def has_client(self) -> bool:
        client_line = self._find("project") or ""
        return bool(re.search(r"-\s*client:\s*\S+", client_line))

    @property
    def component_count(self) -> int:
        components = self._find("components") or ""
        return max(1, components.count("\n-"))

    def _find(self, key: str) -> str | None:
        return self.sections.get(key)


def read_context(project_dir: Path) -> ProjectContext:
    ctx = ProjectContext(root=project_dir)
    for doc in DOCS:
        path = project_dir / doc
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        ctx.raw[doc] = text
        for match in SECTION_RE.finditer(text):
            name = match.group("name")
            body = match.group("body").strip()
            ctx.sections.setdefault(name, body)
    return ctx
