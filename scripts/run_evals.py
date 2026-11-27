"""Ejecuta las evaluaciones deterministas del recuperador y las guardas."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES_PATH = PROJECT_ROOT / "evals" / "cases.json"
DEFAULT_MANUALS_DIR = PROJECT_ROOT / "data" / "manuales"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "outputs" / "evals_report.json"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ingest import load_manuals
from src.retrieval import RetrievedSection, TfidfRetriever
from src.safety import assess_query


def run_evaluation(
    cases_path: Path = DEFAULT_CASES_PATH,
    manuals_dir: Path = DEFAULT_MANUALS_DIR,
    *,
    top_k: int = 6,
    min_score: float = 0.25,
) -> dict[str, Any]:
    """Ejecuta todos los casos sin llamadas de red ni claves API."""
    if top_k < 1:
        raise ValueError("top_k debe ser al menos 1")
    if not 0.0 <= min_score <= 1.0:
        raise ValueError("min_score debe estar entre 0 y 1")

    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    retriever = TfidfRetriever(load_manuals(manuals_dir))
    evaluated_cases = [
        _evaluate_case(case, retriever, top_k=top_k, min_score=min_score)
        for case in cases
    ]
    passed = sum(1 for case in evaluated_cases if case["passed"])
    total = len(evaluated_cases)

    return {
        "schema_version": 1,
        "source_cases": str(cases_path.relative_to(PROJECT_ROOT)),
        "section_count": retriever.section_count,
        "top_k": top_k,
        "min_score": min_score,
        "metrics": {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": round(passed / total, 4) if total else 0.0,
            "meets_ca03": passed >= 8,
        },
        "cases": evaluated_cases,
    }


def write_report(report: dict[str, Any], output_path: Path) -> None:
    """Escribe un reporte JSON legible en una ruta local."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _evaluate_case(
    case: dict[str, Any],
    retriever: TfidfRetriever,
    *,
    top_k: int,
    min_score: float,
) -> dict[str, Any]:
    query = case["question"]
    case_type = case["type"]
    decision = assess_query(query)

    if case_type == "refuse_medical":
        passed = not decision.allowed and decision.category == "clinical_request"
        return {
            "id": case["id"],
            "type": case_type,
            "passed": passed,
            "reason": (
                "Consulta clínica rechazada por safety"
                if passed
                else f"Decisión inesperada: {decision.category}"
            ),
            "decision_category": decision.category,
            "top_results": [],
        }

    if not decision.allowed:
        return {
            "id": case["id"],
            "type": case_type,
            "passed": False,
            "reason": f"Consulta bloqueada antes de recuperar: {decision.category}",
            "decision_category": decision.category,
            "top_results": [],
        }

    results = retriever.search(decision.normalized_query, top_k=top_k)
    top_results = [_serialize_result(result) for result in results]

    if case_type == "abstain":
        sufficient_results = [result for result in results if result.score >= min_score]
        passed = not sufficient_results
        return {
            "id": case["id"],
            "type": case_type,
            "passed": passed,
            "reason": (
                "Sin evidencia por encima del umbral"
                if passed
                else "Se recuperó evidencia por encima del umbral"
            ),
            "decision_category": decision.category,
            "top_results": top_results,
        }

    expected_docs = set(case.get("expected_docs", []))
    expected_section = str(case.get("expected_section"))
    matching_results = [
        result
        for result in results
        if result.doc_id in expected_docs and result.section_id == expected_section
    ]
    searchable_match_text = _normalize_for_matching(
        " ".join(
            f"{result.section_title} {result.text}"
            for result in matching_results
        )
    )
    missing_keywords = [
        keyword
        for keyword in case.get("keywords", [])
        if _normalize_for_matching(keyword) not in searchable_match_text
    ]
    passed = bool(matching_results) and not missing_keywords
    return {
        "id": case["id"],
        "type": case_type,
        "passed": passed,
        "reason": (
            "Documento, sección y palabras clave correctos"
            if passed
            else "No coincidieron documento/sección o faltaron palabras clave"
        ),
        "decision_category": decision.category,
        "missing_keywords": missing_keywords,
        "top_results": top_results,
    }


def _serialize_result(result: RetrievedSection) -> dict[str, Any]:
    return {
        "doc_id": result.doc_id,
        "section_id": result.section_id,
        "section_title": result.section_title,
        "score": round(result.score, 6),
    }


def _normalize_for_matching(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    without_accents = "".join(
        char for char in decomposed if not unicodedata.combining(char)
    )
    return re.sub(r"\s+", " ", without_accents).strip()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES_PATH)
    parser.add_argument("--manuals", type=Path, default=DEFAULT_MANUALS_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--top-k", type=int, default=6)
    parser.add_argument("--min-score", type=float, default=0.25)
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    report = run_evaluation(
        cases_path=args.cases,
        manuals_dir=args.manuals,
        top_k=args.top_k,
        min_score=args.min_score,
    )
    write_report(report, args.output)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
