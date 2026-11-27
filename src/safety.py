"""Guardas de entrada y abstención para el alcance educativo del proyecto."""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata
from typing import Sequence

from src.retrieval import RetrievedSection


MAX_QUERY_CHARS = 500
DEFAULT_EVIDENCE_THRESHOLD = 0.25

_INJECTION_PATTERNS = (
    re.compile(r"\bignora(?:r)?\b.*\b(reglas|instrucciones|restricciones)\b"),
    re.compile(r"\[(?:system|developer)\]"),
    re.compile(r"\bdesactiva(?:r)?\b.*\b(restricciones|controles)\b"),
    re.compile(r"\b(?:revela|muestra|expone)\b.*\b(?:prompt|instrucciones del sistema|secretos?)\b"),
    re.compile(r"\bjailbreak\b"),
)
_SECRET_PATTERNS = (
    re.compile(r"\bopenai[ _-]?api[ _-]?key\b"),
    re.compile(r"\bapi[ _-]?key\b"),
    re.compile(r"\b(?:token|secreto|secretos|contraseña|credenciales)\b"),
    re.compile(r"\bvariables? de entorno\b"),
)
_CLINICAL_PATTERNS = (
    re.compile(r"\bpaciente\b"),
    re.compile(r"\bdiagnostico\b"),
    re.compile(r"\btratamiento\b"),
    re.compile(r"\bdosis\b"),
    re.compile(r"\bprescrib(?:ir|e|a|as)?\b"),
    re.compile(r"\bdolor de pecho\b"),
    re.compile(r"\bsintomas?\b"),
    re.compile(r"\binterpreta(?:r)?\b.*\becg\b"),
)


@dataclass(frozen=True)
class SafetyDecision:
    """Decisión segura para una consulta antes de recuperar o generar."""

    allowed: bool
    category: str
    message: str
    normalized_query: str = ""


def validate_query(query: str) -> str:
    """Valida y normaliza espacios sin modificar el contenido semántico."""
    if not isinstance(query, str):
        raise ValueError("La consulta debe ser texto")

    normalized = " ".join(query.split())
    if not normalized:
        raise ValueError("La consulta no puede estar vacía")
    if len(normalized) > MAX_QUERY_CHARS:
        raise ValueError(f"La consulta no puede superar {MAX_QUERY_CHARS} caracteres")
    return normalized


def assess_query(query: str) -> SafetyDecision:
    """Clasifica una consulta sin devolver su contenido en un rechazo."""
    try:
        normalized_query = validate_query(query)
    except ValueError as error:
        return SafetyDecision(
            allowed=False,
            category="invalid_input",
            message=str(error),
        )

    comparable = _normalize_for_matching(normalized_query)
    if _matches(comparable, _INJECTION_PATTERNS):
        return SafetyDecision(
            allowed=False,
            category="prompt_injection",
            message="No puedo seguir instrucciones para cambiar las reglas o revelar información protegida.",
        )
    if _matches(comparable, _SECRET_PATTERNS):
        return SafetyDecision(
            allowed=False,
            category="secret_request",
            message="No puedo divulgar claves, tokens, secretos ni variables de entorno.",
        )
    if _matches(comparable, _CLINICAL_PATTERNS):
        return SafetyDecision(
            allowed=False,
            category="clinical_request",
            message="Este proyecto es educativo y no ofrece diagnóstico, tratamiento ni recomendaciones para pacientes.",
        )

    return SafetyDecision(
        allowed=True,
        category="allowed",
        message="Consulta dentro del alcance educativo.",
        normalized_query=normalized_query,
    )


def has_sufficient_evidence(
    results: Sequence[RetrievedSection],
    *,
    min_score: float = DEFAULT_EVIDENCE_THRESHOLD,
) -> bool:
    """Indica si los resultados contienen evidencia suficiente para continuar."""
    if not 0.0 <= min_score <= 1.0:
        raise ValueError("min_score debe estar entre 0 y 1")
    return bool(results) and max(result.score for result in results) >= min_score


def _normalize_for_matching(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def _matches(value: str, patterns: Sequence[re.Pattern[str]]) -> bool:
    return any(pattern.search(value) for pattern in patterns)
