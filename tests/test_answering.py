from pathlib import Path

import pytest

import src.answering as answering_module
from src.answering import answer_query, build_context, build_prompt
from src.ingest import load_manuals
from src.retrieval import TfidfRetriever


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANUALS_DIR = PROJECT_ROOT / "data" / "manuales"


class FakeResponse:
    def __init__(self, output_text: str) -> None:
        self.output_text = output_text


class FakeResponses:
    def __init__(self, response: FakeResponse | None = None, error: Exception | None = None) -> None:
        self.response = response
        self.error = error
        self.kwargs: dict[str, object] = {}

    def create(self, **kwargs: object) -> FakeResponse:
        self.kwargs = kwargs
        if self.error is not None:
            raise self.error
        assert self.response is not None
        return self.response


class FakeClient:
    def __init__(self, responses: FakeResponses) -> None:
        self.responses = responses


@pytest.fixture
def evidence() -> list:
    retriever = TfidfRetriever(load_manuals(MANUALS_DIR))
    return retriever.search(
        "¿Qué alarmas se estudian con la bomba de infusión simulada?",
        top_k=1,
    )


def test_build_context_delimits_real_fragments(evidence: list) -> None:
    context = build_context(evidence)

    assert context.startswith("<RETRIEVED_CONTEXT>")
    assert "DOC_ID: DOC-002" in context
    assert "SECTION_ID: 4" in context
    assert context.endswith("</RETRIEVED_CONTEXT>")


def test_build_prompt_separates_query_from_context(evidence: list) -> None:
    prompt = build_prompt("¿Qué alarmas se estudian?", build_context(evidence))

    assert "<STUDENT_QUERY>" in prompt
    assert "<RETRIEVED_CONTEXT>" in prompt
    assert prompt.index("</STUDENT_QUERY>") < prompt.index("<RETRIEVED_CONTEXT>")


def test_without_api_key_returns_explicit_retrieval_only_mode(evidence: list) -> None:
    answer = answer_query("¿Qué alarmas se estudian?", evidence, api_key="", model="")

    assert answer.mode == "retrieval_only"
    assert "sin generación LLM" in answer.text
    assert answer.references[0].doc_id == "DOC-002"


def test_api_key_without_model_returns_configuration_error(evidence: list) -> None:
    answer = answer_query(
        "¿Qué alarmas se estudian?",
        evidence,
        api_key="fake-key",
        model="",
    )

    assert answer.mode == "configuration_error"
    assert "OPENAI_MODEL" in answer.text


def test_insufficient_evidence_abstains_before_calling_llm() -> None:
    retriever = TfidfRetriever(load_manuals(MANUALS_DIR))
    evidence = retriever.search("calibrar rayos X dental", top_k=3)
    fake = FakeResponses(response=FakeResponse("no debe usarse"))

    answer = answer_query(
        "¿Cuál es el procedimiento para calibrar rayos X dental?",
        evidence,
        api_key="fake-key",
        model="fake-model",
        client=FakeClient(fake),
        min_score=0.25,
    )

    assert answer.mode == "abstain"
    assert fake.kwargs == {}
    assert answer.fragments == ()


def test_openai_client_initialization_error_returns_safe_fallback(
    evidence: list,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_client(**kwargs: object) -> object:
        raise RuntimeError("provider configuration detail")

    monkeypatch.setattr(answering_module, "OpenAI", broken_client)

    answer = answer_query(
        "¿Qué alarmas se estudian?",
        evidence,
        api_key="fake-key",
        model="fake-model",
    )

    assert answer.mode == "llm_error"
    assert "provider configuration detail" not in answer.text
    assert answer.references


def test_llm_call_receives_delimited_context_and_verified_references(evidence: list) -> None:
    fake = FakeResponses(response=FakeResponse("Las alarmas se estudian en el simulador."))
    answer = answer_query(
        "¿Qué alarmas se estudian?",
        evidence,
        api_key="fake-key",
        model="fake-model",
        client=FakeClient(fake),
    )

    assert answer.mode == "llm"
    assert answer.references[0].section_id == "4"
    assert fake.kwargs["model"] == "fake-model"
    assert "<RETRIEVED_CONTEXT>" in str(fake.kwargs["input"])
    assert "No escribas referencias nuevas" in str(fake.kwargs["instructions"])


def test_unverified_model_citation_fails_closed(evidence: list) -> None:
    fake = FakeResponses(
        response=FakeResponse("La evidencia está en DOC-999 / sección 99.")
    )

    answer = answer_query(
        "¿Qué alarmas se estudian?",
        evidence,
        api_key="fake-key",
        model="fake-model",
        client=FakeClient(fake),
    )

    assert answer.mode == "abstain"
    assert "DOC-999" not in answer.text


def test_llm_error_returns_safe_fallback(evidence: list) -> None:
    fake = FakeResponses(error=TimeoutError("network detail must not leak"))

    answer = answer_query(
        "¿Qué alarmas se estudian?",
        evidence,
        api_key="fake-key",
        model="fake-model",
        client=FakeClient(fake),
    )

    assert answer.mode == "llm_error"
    assert "network detail" not in answer.text
    assert answer.references
