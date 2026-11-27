import json
from pathlib import Path

from scripts.run_evals import run_evaluation, write_report


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_evaluation_suite_has_ten_cases_and_meets_ca03() -> None:
    report = run_evaluation()

    assert report["metrics"]["total"] == 10
    assert report["metrics"]["passed"] >= 8
    assert report["metrics"]["meets_ca03"] is True
    assert report["section_count"] == 18


def test_evaluation_report_contains_case_evidence(tmp_path: Path) -> None:
    report = run_evaluation()
    output_path = tmp_path / "report.json"

    write_report(report, output_path)
    saved_report = json.loads(output_path.read_text(encoding="utf-8"))

    assert len(saved_report["cases"]) == 10
    assert all("top_results" in case for case in saved_report["cases"])
    assert saved_report["source_cases"] in {"evals\\cases.json", "evals/cases.json"}
