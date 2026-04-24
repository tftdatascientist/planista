"""Testy pcc_unpack — JSON payload → 4 pliki MD."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.pcc_unpack import unpack_payload


SAMPLE_PAYLOAD = {
    "name": "TestowyProjekt",
    "goal": "Zbudować API REST",
    "type": "tool",
    "client": "Acme Corp",
    "stack": "Python · FastAPI",
    "overview": "System wystawiający REST API dla klientów.",
}


@pytest.fixture()
def payload_file(tmp_path: Path) -> Path:
    p = tmp_path / "payload.json"
    p.write_text(json.dumps(SAMPLE_PAYLOAD), encoding="utf-8")
    return p


class TestPccUnpack:
    def test_creates_four_files(self, payload_file: Path, tmp_path: Path) -> None:
        out = tmp_path / "out"
        out.mkdir()
        created = unpack_payload(payload_file, out)
        assert len(created) == 4

    def test_all_expected_filenames_present(self, payload_file: Path, tmp_path: Path) -> None:
        out = tmp_path / "out"
        out.mkdir()
        created = unpack_payload(payload_file, out)
        names = {p.name for p in created}
        assert names == {"PLAN.md", "CLAUDE.md", "ARCHITECTURE.md", "CONVENTIONS.md"}

    def test_plan_contains_goal(self, payload_file: Path, tmp_path: Path) -> None:
        out = tmp_path / "out"
        out.mkdir()
        unpack_payload(payload_file, out)
        text = (out / "PLAN.md").read_text(encoding="utf-8")
        assert "Zbudować API REST" in text

    def test_claude_contains_name_and_client(self, payload_file: Path, tmp_path: Path) -> None:
        out = tmp_path / "out"
        out.mkdir()
        unpack_payload(payload_file, out)
        text = (out / "CLAUDE.md").read_text(encoding="utf-8")
        assert "TestowyProjekt" in text
        assert "Acme Corp" in text

    def test_plan_has_pcc_header(self, payload_file: Path, tmp_path: Path) -> None:
        out = tmp_path / "out"
        out.mkdir()
        unpack_payload(payload_file, out)
        text = (out / "PLAN.md").read_text(encoding="utf-8")
        assert "<!-- PLAN v2.0 -->" in text

    def test_creates_out_dir_if_missing(self, payload_file: Path, tmp_path: Path) -> None:
        out = tmp_path / "nonexistent" / "deep"
        unpack_payload(payload_file, out)
        assert out.is_dir()

    def test_minimal_payload_no_crash(self, tmp_path: Path) -> None:
        p = tmp_path / "min.json"
        p.write_text(json.dumps({"name": "X"}), encoding="utf-8")
        out = tmp_path / "out"
        created = unpack_payload(p, out)
        assert len(created) == 4
