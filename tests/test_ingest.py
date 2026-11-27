from pathlib import Path

import pytest

from src.ingest import load_manuals, parse_manual


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANUALS_DIR = PROJECT_ROOT / "data" / "manuales"


def test_load_manuals_identifies_all_documents_and_sections() -> None:
    sections = load_manuals(MANUALS_DIR)

    assert len(sections) == 18
    assert {section.doc_id for section in sections} == {"DOC-001", "DOC-002", "DOC-003"}
    assert all(section.section_id in {"1", "2", "3", "4", "5", "6"} for section in sections)


def test_parse_manual_preserves_section_metadata_and_body() -> None:
    sections = parse_manual(MANUALS_DIR / "DOC-001.md")

    inspection = next(section for section in sections if section.section_id == "2")

    assert inspection.doc_title.startswith("Monitor multiparámetro")
    assert inspection.section_title == "Inspección inicial"
    assert "carcasa" in inspection.text
    assert not inspection.text.startswith("##")


def test_parse_manual_rejects_invalid_document(tmp_path: Path) -> None:
    invalid_manual = tmp_path / "DOC-999.md"
    invalid_manual.write_text("# Documento sin identificador\n", encoding="utf-8")

    with pytest.raises(ValueError, match="encabezado DOC válido"):
        parse_manual(invalid_manual)
