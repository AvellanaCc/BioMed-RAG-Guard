from pathlib import Path

from streamlit.testing.v1 import AppTest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_PATH = PROJECT_ROOT / "app.py"


def test_streamlit_app_starts_in_documentary_mode(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)

    app = AppTest.from_file(str(APP_PATH), default_timeout=15)
    app.run()

    assert not app.exception
    assert app.title[0].value == "BioMed-RAG Guard"
    assert any("Modo consulta documental" in item.value for item in app.sidebar.info)
