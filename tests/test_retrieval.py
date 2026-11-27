from pathlib import Path

import pytest

from src.ingest import load_manuals
from src.retrieval import TfidfRetriever


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANUALS_DIR = PROJECT_ROOT / "data" / "manuales"


@pytest.fixture
def retriever() -> TfidfRetriever:
    return TfidfRetriever(load_manuals(MANUALS_DIR))


def test_retriever_indexes_all_sections(retriever: TfidfRetriever) -> None:
    assert retriever.section_count == 18


def test_retriever_finds_infusion_alarm_section(retriever: TfidfRetriever) -> None:
    results = retriever.search(
        "¿Qué alarmas se estudian con la bomba de infusión simulada?",
        top_k=1,
    )

    assert len(results) == 1
    assert results[0].doc_id == "DOC-002"
    assert results[0].section_id == "4"
    assert results[0].score > 0


def test_retriever_finds_ecg_artifact_section(retriever: TfidfRetriever) -> None:
    results = retriever.search(
        "¿Por qué puede haber ruido periódico o señal intermitente en el electrocardiógrafo?",
        top_k=1,
    )

    assert results[0].doc_id == "DOC-003"
    assert results[0].section_id == "4"


def test_retriever_returns_deterministic_score_order(retriever: TfidfRetriever) -> None:
    results = retriever.search("simulador", top_k=5)

    assert len(results) == 5
    assert [result.score for result in results] == sorted(
        (result.score for result in results), reverse=True
    )


def test_retriever_can_filter_low_similarity(retriever: TfidfRetriever) -> None:
    results = retriever.search(
        "calibrar una máquina de rayos X dental",
        top_k=3,
        min_score=0.25,
    )

    assert results == []


def test_retriever_validates_parameters(retriever: TfidfRetriever) -> None:
    with pytest.raises(ValueError, match="no puede estar vacía"):
        retriever.search("   ")
    with pytest.raises(ValueError, match="al menos 1"):
        retriever.search("monitor", top_k=0)
    with pytest.raises(ValueError, match="entre 0 y 1"):
        retriever.search("monitor", min_score=1.1)


def test_retriever_rejects_empty_index() -> None:
    with pytest.raises(ValueError, match="al menos una sección"):
        TfidfRetriever([])
