"""Carga y segmentación de los manuales sintéticos del proyecto."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


DOCUMENT_HEADING = re.compile(r"^#\s+(?P<doc_id>DOC-\d+)\s+—\s+(?P<title>.+?)\s*$")
SECTION_HEADING = re.compile(r"^##\s+(?P<section_id>\d+)\.\s+(?P<title>.+?)\s*$")


@dataclass(frozen=True)
class DocumentSection:
    """Fragmento de un manual con metadatos trazables."""

    doc_id: str
    doc_title: str
    section_id: str
    section_title: str
    text: str


def parse_manual(path: Path) -> list[DocumentSection]:
    """Parsea un manual Markdown y devuelve sus secciones numeradas."""
    if not path.is_file():
        raise FileNotFoundError(f"No existe el manual: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()
    doc_id, doc_title = _parse_document_heading(lines, path)
    sections: list[DocumentSection] = []
    current_section_id: str | None = None
    current_section_title: str | None = None
    current_body: list[str] = []

    for line in lines:
        section_match = SECTION_HEADING.match(line)
        if section_match:
            if current_section_id is not None and current_section_title is not None:
                sections.append(
                    _build_section(
                        doc_id,
                        doc_title,
                        current_section_id,
                        current_section_title,
                        current_body,
                    )
                )
            current_section_id = section_match.group("section_id")
            current_section_title = section_match.group("title")
            current_body = []
            continue

        if current_section_id is not None:
            current_body.append(line)

    if current_section_id is not None and current_section_title is not None:
        sections.append(
            _build_section(
                doc_id,
                doc_title,
                current_section_id,
                current_section_title,
                current_body,
            )
        )

    if not sections:
        raise ValueError(f"El manual no contiene secciones numeradas: {path}")

    return sections


def load_manuals(manuals_dir: Path) -> list[DocumentSection]:
    """Carga todos los manuales DOC-*.md de un directorio, en orden estable."""
    if not manuals_dir.is_dir():
        raise NotADirectoryError(f"No existe el directorio de manuales: {manuals_dir}")

    manual_paths = sorted(manuals_dir.glob("DOC-*.md"))
    if not manual_paths:
        raise FileNotFoundError(f"No se encontraron manuales DOC-*.md en: {manuals_dir}")

    sections: list[DocumentSection] = []
    for manual_path in manual_paths:
        sections.extend(parse_manual(manual_path))
    return sections


def _parse_document_heading(lines: list[str], path: Path) -> tuple[str, str]:
    for line in lines:
        match = DOCUMENT_HEADING.match(line)
        if match:
            return match.group("doc_id"), match.group("title")
    raise ValueError(f"El manual no contiene un encabezado DOC válido: {path}")


def _build_section(
    doc_id: str,
    doc_title: str,
    section_id: str,
    section_title: str,
    body: list[str],
) -> DocumentSection:
    """Construye una sección y valida que tenga contenido."""
    text = "\n".join(body).strip()
    if not text:
        raise ValueError(f"La sección {doc_id}/{section_id} está vacía")

    return DocumentSection(
        doc_id=doc_id,
        doc_title=doc_title,
        section_id=section_id,
        section_title=section_title,
        text=text,
    )
