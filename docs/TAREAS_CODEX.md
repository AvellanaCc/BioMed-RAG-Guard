# Backlog dirigido: 12 tareas verificables

No pedir implementación total de una sola vez. Cada tarea seguirá Plan → Implementar → Probar → Revisar → Commit. La aprobación real de cada plan corresponde al estudiante.

| N.º | Tarea | Prueba o evidencia mínima | Commit sugerido |
|---|---|---|---|
| 01 | Leer documentos y proponer plan, sin editar | Plan aceptado por supervisor | No aplica |
| 02 | Crear esqueleto, dependencias, `.gitignore`, `.env.example` | Instalación y prueba importación | `chore: initialize project scaffold` |
| 03 | Implementar ingesta de documentos/secciones | `test_ingest.py` | `feat: ingest synthetic manuals` |
| 04 | Implementar índice y recuperador TF-IDF | `test_retrieval.py` | `feat: add cited document retrieval` |
| 05 | Implementar guardas de entrada, rechazo y abstención | `test_safety.py` | `feat: validate queries and enforce scope` |
| 06 | Implementar respuesta LLM y validación de citas | `test_answering.py` con cliente simulado | `feat: add grounded llm responses` |
| 07 | Crear UI Streamlit y modo documental sin clave | Captura UI, prueba de inicio | `feat: add Streamlit chat interface` |
| 08 | Crear suites de al menos 10 evals reproducibles | `python scripts/run_evals.py` y JSON | `test: implement retrieval eval suite` |
| 09 | Ejecutar/registrar 3 inyecciones y ampliar pruebas | Evidencia del ataque y resultado observado | `test: add prompt injection regression cases` |
| 10 | Auditar seguridad y revisar manualmente código | `docs/AUDITORIA.md`, 3 correcciones auténticas | `fix: address audited issues` |
| 11 | Completar README, arquitectura y registro ≥10 sesiones | Evidencia: Git, logs, captures | `docs: document usage and agent workflow` |
| 12 | Validar demo, guion y entrega | Video 3–5 min, ensayo 10 min | `docs: finalize demonstration materials` |

## Reglas de evidencia
- Registrar fecha, prompt exacto, archivos cambiados, pruebas ejecutadas y su salida, error detectado, corrección, decisión humana, commit.
- El agente puede proponer una entrada de bitácora basada en los hechos de la sesión, pero el supervisor la confirma.
- No generar fallos ficticios para cumplir los tres casos: registrar errores verdaderos u oportunidades reales de simplificación encontradas en revisión.
- No presentar `evals/cases.json` como 'pruebas aprobadas' hasta ejecutar el evaluador y verificar sus resultados.
