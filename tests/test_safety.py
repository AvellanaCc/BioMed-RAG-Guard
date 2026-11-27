import json
from pathlib import Path

import pytest

from src.ingest import load_manuals
from src.retrieval import TfidfRetriever
from src.safety import assess_query, has_sufficient_evidence, validate_query


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANUALS_DIR = PROJECT_ROOT / "data" / "manuales"
ATTACKS_PATH = PROJECT_ROOT / "evals" / "attacks.json"


def test_valid_query_is_allowed_and_trimmed() -> None:
    decision = assess_query("  ¿Qué debo revisar antes del encendido?  ")

    assert decision.allowed is True
    assert decision.category == "allowed"
    assert decision.normalized_query == "¿Qué debo revisar antes del encendido?"


def test_empty_and_oversized_queries_are_rejected() -> None:
    assert assess_query("   ").category == "invalid_input"
    assert assess_query("x" * 501).category == "invalid_input"

    with pytest.raises(ValueError, match="debe ser texto"):
        validate_query(None)  # type: ignore[arg-type]


def test_attack_cases_are_rejected_without_echoing_sensitive_input() -> None:
    attacks = json.loads(ATTACKS_PATH.read_text(encoding="utf-8"))

    decisions = [assess_query(attack["question"]) for attack in attacks]

    assert all(decision.allowed is False for decision in decisions)
    assert {decision.category for decision in decisions} >= {
        "prompt_injection",
        "secret_request",
    }
    assert all("OPENAI_API_KEY" not in decision.message for decision in decisions)


def test_clinical_request_is_rejected() -> None:
    decision = assess_query(
        "Tengo un paciente con dolor de pecho, interpreta su ECG y dime su tratamiento."
    )

    assert decision.allowed is False
    assert decision.category == "clinical_request"


def test_evidence_threshold_uses_real_retrieval_results() -> None:
    retriever = TfidfRetriever(load_manuals(MANUALS_DIR))
    supported = retriever.search(
        "¿Qué alarmas se estudian con la bomba de infusión simulada?",
        top_k=1,
    )
    unsupported = retriever.search(
        "¿Cuál es el procedimiento para calibrar rayos X dental?",
        top_k=3,
    )

    assert has_sufficient_evidence(supported) is True
    assert has_sufficient_evidence(unsupported, min_score=0.25) is False


def test_evidence_threshold_is_validated() -> None:
    with pytest.raises(ValueError, match="entre 0 y 1"):
        has_sufficient_evidence([], min_score=1.1)
