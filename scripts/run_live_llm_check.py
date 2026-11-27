"""Ejecuta una comprobación LLM real sin imprimir la clave ni datos de entorno."""

from __future__ import annotations

import os
from pathlib import Path
import sys

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.answering import answer_query
from src.ingest import load_manuals
from src.retrieval import TfidfRetriever


QUESTION = "¿Qué alarmas se estudian con la bomba de infusión simulada?"
MANUALS_DIR = PROJECT_ROOT / "data" / "manuales"


def main() -> int:
    load_dotenv(override=False)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "").strip()
    if not api_key or not model:
        print("LIVE_LLM_CHECK=skipped; faltan OPENAI_API_KEY u OPENAI_MODEL")
        return 2

    retriever = TfidfRetriever(load_manuals(MANUALS_DIR))
    evidence = retriever.search(QUESTION, top_k=6)
    answer = answer_query(QUESTION, evidence, api_key=api_key, model=model)
    print(f"LIVE_LLM_CHECK=completed; mode={answer.mode}")
    print(
        "REFERENCES="
        + ", ".join(
            f"{reference.doc_id}/seccion-{reference.section_id}"
            for reference in answer.references
        )
    )
    if answer.mode != "llm":
        print("LLM_RESULT=not_verified; el proveedor no devolvio una respuesta LLM valida")
        return 1

    print("LLM_RESULT=verified; respuesta recibida con referencias verificadas")
    print("ANSWER=" + answer.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
