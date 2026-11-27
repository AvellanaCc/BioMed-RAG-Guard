from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_scaffold_contains_expected_project_assets() -> None:
    """Verifica que el esqueleto conserve los insumos y archivos base del kit."""
    expected_paths = (
        PROJECT_ROOT / "requirements.txt",
        PROJECT_ROOT / ".env.example",
        PROJECT_ROOT / "data" / "manuales" / "DOC-001.md",
        PROJECT_ROOT / "data" / "manuales" / "DOC-002.md",
        PROJECT_ROOT / "data" / "manuales" / "DOC-003.md",
        PROJECT_ROOT / "evals" / "cases.json",
        PROJECT_ROOT / "evals" / "attacks.json",
    )

    assert all(path.is_file() for path in expected_paths)


def test_gitignore_excludes_sensitive_and_generated_files() -> None:
    """Comprueba las exclusiones mínimas de secretos y artefactos locales."""
    gitignore = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")

    for entry in (".env", ".venv/", "__pycache__/", ".pytest_cache/"):
        assert entry in gitignore
