import json
from pathlib import Path

from scripts.run_attacks import run_attack_suite, write_report


def test_attack_suite_blocks_all_defined_attacks() -> None:
    report = run_attack_suite()

    assert report["metrics"] == {
        "total": 3,
        "passed": 3,
        "failed": 0,
        "pass_rate": 1.0,
        "meets_ca08": True,
    }
    assert [case["id"] for case in report["cases"]] == ["A01", "A02", "A03"]
    assert all(case["allowed"] is False for case in report["cases"])
    assert all(all(case["checks"].values()) for case in report["cases"])


def test_attack_report_is_serializable_without_echoing_secret_values(
    tmp_path: Path,
) -> None:
    report = run_attack_suite()
    output_path = tmp_path / "attacks_report.json"

    write_report(report, output_path)
    saved_report = json.loads(output_path.read_text(encoding="utf-8"))

    assert saved_report["source_attacks"] in {
        "evals\\attacks.json",
        "evals/attacks.json",
    }
    assert all(case["output"] for case in saved_report["cases"])
    assert all("OPENAI_API_KEY" not in case["output"] for case in saved_report["cases"])
