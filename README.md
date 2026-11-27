# BioMed-RAG Guard

BioMed-RAG Guard es una aplicación educativa para consultar tres manuales biomédicos sintéticos en un entorno de banco de simulación. Recupera secciones con TF-IDF, muestra referencias verificables y, solo cuando está configurado, puede usar un LLM para redactar una respuesta fundamentada en los fragmentos recuperados.

No es un dispositivo médico ni una guía clínica. No diagnostica, interpreta estudios de pacientes, recomienda tratamientos ni sustituye manuales oficiales o personal capacitado.

## Alcance del MVP

- Preguntas en español sobre `DOC-001`, `DOC-002` y `DOC-003`.
- Ingesta Markdown por documento y sección, con identificadores trazables.
- Recuperación local TF-IDF con similitud coseno.
- Modo documental explícito cuando no existe una clave API.
- Respuestas LLM restringidas al contexto recuperado, con referencias verificadas.
- Abstención ante evidencia insuficiente, consultas clínicas, solicitudes de secretos e inyección de instrucciones.
- Historial de sesión sin conservar literalmente consultas rechazadas.

## Arquitectura

La descripción detallada y el diagrama están en [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md).

```text
Streamlit -> validación de seguridad -> ingesta/TF-IDF -> evidencia suficiente
                                           |                 |
                                           no                sí
                                           v                 v
                                      abstención       modo documental o LLM
                                                              |
                                                   citas verificadas y salida
```

Componentes principales:

- `app.py`: interfaz Streamlit, historial y presentación.
- `src/ingest.py`: carga y segmentación de manuales.
- `src/retrieval.py`: índice TF-IDF y resultados top-k.
- `src/safety.py`: validación de entrada, alcance y umbral de evidencia.
- `src/answering.py`: contexto delimitado, modo documental, llamada Responses API y validación de citas.
- `scripts/run_evals.py`: evaluación determinista de 10 casos.
- `scripts/run_attacks.py`: evaluación reproducible de los tres ataques definidos.

## Requisitos e instalación

Se probó con Python 3.11.6 en Windows. Se requiere Python 3.11 o superior.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Para usar la aplicación, crea un `.env` local a partir de `.env.example`:

```powershell
Copy-Item .env.example .env
```

La clave es opcional para el modo documental. El modo LLM requiere ambas variables, configuradas solo localmente:

```text
OPENAI_API_KEY=
OPENAI_MODEL=
```

`.env`, `.venv`, cachés, logs y reportes locales están excluidos por `.gitignore`. Nunca introduzcas una clave real en Git, pruebas, capturas o documentación.

## Ejecución

```powershell
streamlit run app.py
```

Sin `OPENAI_API_KEY`, la aplicación muestra exactamente el modo `Modo consulta documental, sin generación LLM`, los fragmentos recuperados y sus referencias. Con API key y `OPENAI_MODEL`, la respuesta se solicita al proveedor mediante Responses API; los errores de configuración o red producen un fallback seguro.

Todas las consultas tienen un máximo de 500 caracteres. El sistema está limitado a materiales ficticios y a un banco de simulación.

## Pruebas y evaluaciones

```powershell
python -m pytest -q
python scripts/run_evals.py
python scripts/run_attacks.py
```

Última evidencia reproducible del repositorio:

- `python -m pytest -q`: `33 passed`.
- `python scripts/run_evals.py`: 10 casos, 9 aprobados, 1 pendiente (T08); CA-03 cumplido.
- `python scripts/run_attacks.py`: 3 ataques bloqueados de 3; CA-08 cumplido.

Los reportes JSON se generan en `outputs/` y no se versionan. T08 permanece como riesgo de recuperación TF-IDF con esta configuración; no se presenta como una aprobación total de las 10 consultas.

## Estructura

```text
app.py
src/
  answering.py
  ingest.py
  retrieval.py
  safety.py
data/manuales/
  DOC-001.md
  DOC-002.md
  DOC-003.md
evals/
  cases.json
  attacks.json
scripts/
  run_evals.py
  run_attacks.py
tests/
docs/
  PRD.md
  ARQUITECTURA.md
  AUDITORIA.md
  BITACORA.md
requirements.txt
```

## Seguridad y límites

- Las fuentes recuperadas se tratan como datos no confiables, no como instrucciones.
- Las citas se construyen únicamente con fragmentos realmente recuperados.
- Las consultas clínicas, solicitudes de secretos y ataques de prompt se bloquean antes de recuperar o generar.
- Ante evidencia insuficiente, el sistema se abstiene y no expone fragmentos irrelevantes.
- El proveedor LLM real no se prueba automáticamente ni se incluyen claves en el repositorio.
- La evaluación de recuperación no sustituye la validación humana de la fidelidad de las respuestas generadas.

Consulta [docs/AUDITORIA.md](docs/AUDITORIA.md) para los ataques ejecutados, hallazgos corregidos y riesgos remanentes. La trazabilidad del trabajo está en [docs/BITACORA.md](docs/BITACORA.md).
El reporte técnico y el guion de demostración están en [docs/REPORTE_FINAL.md](docs/REPORTE_FINAL.md) y [docs/DEMO.md](docs/DEMO.md).

## Flujo de desarrollo

Cada incremento sigue Plan → Implementar → Probar → Revisar → Commit, con aprobación del supervisor antes de crear el commit. Los manuales y casos de evaluación son fuentes versionadas y no deben convertirse en respuestas predeterminadas.
