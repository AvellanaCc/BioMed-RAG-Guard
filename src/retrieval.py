"""Recuperación determinista de secciones mediante TF-IDF y coseno."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.ingest import DocumentSection


@dataclass(frozen=True)
class RetrievedSection:
    """Sección recuperada con una puntuación comparable de similitud."""

    doc_id: str
    doc_title: str
    section_id: str
    section_title: str
    text: str
    score: float


class TfidfRetriever:
    """Índice local TF-IDF para un conjunto estable de secciones."""

    def __init__(self, sections: Sequence[DocumentSection]) -> None:
        if not sections:
            raise ValueError("El recuperador requiere al menos una sección")

        self._sections = tuple(sections)
        self._vectorizer = TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            token_pattern=r"(?u)\b\w[\w-]*\b",
        )
        searchable_texts = [_searchable_text(section) for section in self._sections]
        self._matrix = self._vectorizer.fit_transform(searchable_texts)

    @property
    def section_count(self) -> int:
        """Devuelve el número de secciones indexadas."""
        return len(self._sections)

    def search(
        self,
        query: str,
        *,
        top_k: int = 3,
        min_score: float = 0.0,
    ) -> list[RetrievedSection]:
        """Recupera hasta ``top_k`` secciones ordenadas por similitud descendente.

        ``min_score`` permite que las capas posteriores descarten resultados sin
        evidencia suficiente. El valor predeterminado conserva el top-k completo,
        incluso cuando la similitud es cero, para que esa decisión sea explícita.
        """
        if not query.strip():
            raise ValueError("La consulta no puede estar vacía")
        if top_k < 1:
            raise ValueError("top_k debe ser al menos 1")
        if not 0.0 <= min_score <= 1.0:
            raise ValueError("min_score debe estar entre 0 y 1")

        query_vector = self._vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self._matrix)[0]
        ranked = [
            (index, float(score))
            for index, score in enumerate(similarities)
            if float(score) >= min_score
        ]
        ranked.sort(key=lambda item: (-item[1], item[0]))

        return [
            _with_score(self._sections[index], score)
            for index, score in ranked[:top_k]
        ]


def _searchable_text(section: DocumentSection) -> str:
    return "\n".join(
        (
            section.doc_id,
            section.doc_title,
            section.section_title,
            section.section_title,
            section.section_title,
            section.text,
        )
    )


def _with_score(section: DocumentSection, score: float) -> RetrievedSection:
    return RetrievedSection(
        doc_id=section.doc_id,
        doc_title=section.doc_title,
        section_id=section.section_id,
        section_title=section.section_title,
        text=section.text,
        score=score,
    )
