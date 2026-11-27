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


def test_app_uses_evaluation_retrieval_depth_for_supported_query(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)

    app = AppTest.from_file(str(APP_PATH), default_timeout=15)
    app.run()
    app.text_area[0].input(
        "¿Qué debo revisar físicamente antes de usar un monitor multiparámetro de entrenamiento?"
    )
    app.form_submit_button[0].click().run()

    assert not app.exception
    assert any("DOC-001 / sección 2" in item.value for item in app.markdown)
