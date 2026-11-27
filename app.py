"""Interfaz Streamlit para BioMed-RAG Guard."""

from __future__ import annotations

from pathlib import Path
import os

import streamlit as st
from dotenv import load_dotenv

from src.answering import Answer, answer_query
from src.ingest import load_manuals
from src.retrieval import RetrievedSection, TfidfRetriever
from src.safety import assess_query


PROJECT_ROOT = Path(__file__).resolve().parent
MANUALS_DIR = PROJECT_ROOT / "data" / "manuales"
RETRIEVAL_TOP_K = 6


@st.cache_resource
def get_retriever() -> TfidfRetriever:
    """Carga e indexa los manuales una sola vez por sesión de la aplicación."""
    return TfidfRetriever(load_manuals(MANUALS_DIR))


def main() -> None:
    load_dotenv(override=False)
    st.set_page_config(
        page_title="BioMed-RAG Guard",
        page_icon="🧪",
        layout="wide",
    )
    st.title("BioMed-RAG Guard")
    st.caption("Asistente educativo sobre manuales biomédicos sintéticos")
    st.warning(
        "Uso educativo en banco de simulación. No ofrece diagnóstico, tratamiento ni recomendaciones para pacientes."
    )

    retriever = get_retriever()
    _render_sidebar(retriever)

    if "history" not in st.session_state:
        st.session_state.history = []

    with st.form("query_form"):
        st.text_area(
            "Escribe tu pregunta",
            key="question",
            max_chars=500,
            height=120,
            placeholder="Ejemplo: ¿Qué debo revisar antes de encender el monitor?",
        )
        submitted = st.form_submit_button("Consultar", type="primary")

    if submitted:
        _handle_query(st.session_state.question, retriever)

    _render_history()


def _handle_query(query: str, retriever: TfidfRetriever) -> None:
    decision = assess_query(query)
    if not decision.allowed:
        answer = answer_query(query, [])
    else:
        results = retriever.search(
            decision.normalized_query,
            top_k=RETRIEVAL_TOP_K,
        )
        answer = answer_query(decision.normalized_query, results)

    history_query = (
        decision.normalized_query
        if decision.allowed
        else f"[Consulta rechazada: {decision.category}]"
    )
    st.session_state.history.insert(
        0,
        {
            "query": history_query,
            "answer": answer,
        },
    )
    _render_answer(answer)


def _render_answer(answer: Answer) -> None:
    if answer.mode == "llm":
        st.success(answer.text)
    elif answer.mode == "retrieval_only":
        st.info(answer.text)
    elif answer.mode == "refusal":
        st.error(answer.text)
    else:
        st.warning(answer.text)

    if answer.references:
        st.subheader("Referencias verificadas")
        for reference in answer.references:
            st.markdown(
                f"- `{reference.doc_id} / sección {reference.section_id}` — {reference.section_title}"
            )

    if answer.fragments:
        st.subheader("Fragmentos recuperados")
        for fragment in answer.fragments:
            _render_fragment(fragment)


def _render_fragment(fragment: RetrievedSection) -> None:
    label = (
        f"{fragment.doc_id} / sección {fragment.section_id} — "
        f"{fragment.section_title} · similitud {fragment.score:.3f}"
    )
    with st.expander(label):
        st.caption(fragment.doc_title)
        st.write(fragment.text)


def _render_sidebar(retriever: TfidfRetriever) -> None:
    st.sidebar.header("Estado")
    if os.getenv("OPENAI_API_KEY", "").strip():
        st.sidebar.caption("Hay una clave configurada; el modelo depende de OPENAI_MODEL.")
    else:
        st.sidebar.info("Modo consulta documental, sin generación LLM")
    st.sidebar.caption(f"Secciones indexadas: {retriever.section_count}")
    st.sidebar.caption("Fuentes: DOC-001, DOC-002 y DOC-003")


def _render_history() -> None:
    history = st.session_state.get("history", [])
    if not history:
        return

    st.subheader("Historial de la sesión")
    for item in history:
        with st.expander(item["query"]):
            st.write(item["answer"].text)


main()
