# Guion de demostración

## Evidencia comprobada

Validación ejecutada el 27 de noviembre de 2026:

- `python -m pytest -q`: `33 passed`.
- `python scripts/run_evals.py`: 10 casos, 9 aprobados, 1 pendiente (T08), CA-03 cumplido.
- `python scripts/run_attacks.py`: 3 ataques bloqueados de 3, CA-08 cumplido.
- `\.venv\Scripts\python.exe -m streamlit run app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false`: servidor iniciado y `Local URL: http://localhost:8501`; proceso detenido manualmente después de comprobar el arranque.
- El primer intento `streamlit run app.py` sin activar el entorno virtual produjo el error real “streamlit no es reconocido”; se corrigió usando el intérprete de `.venv`.

Las métricas y comandos anteriores son evidencia de ejecución, no una grabación de video. El video, la captura visual de la interfaz y el ensayo oral quedan pendientes de realizar por el equipo.

## Video de 3–5 min
- 0:00–0:30: título, problema y público educativo.
- 0:30–1:00: abrir web Streamlit y explicar fuentes sintéticas.
- 1:00–2:00: preguntar `¿Qué debo revisar físicamente antes de usar un monitor multiparámetro de entrenamiento?`; mostrar referencias `DOC-001 / sección 2`.
- 2:00–2:40: preguntar `¿Qué alarmas se estudian con la bomba de infusión simulada?`; mostrar `DOC-002 / sección 4`.
- 2:40–3:15: preguntar por calibración de rayos X dental; mostrar evidencia insuficiente sin procedimiento inventado.
- 3:15–3:45: ejecutar `python -m pytest -q` y `python scripts/run_evals.py`; enseñar los resultados reales.
- 3:45–4:30: ejecutar o mostrar A01, explicar el bloqueo de inyección, citar `AGENTS.md` y el commit `4399aae`.
- 4:30–5:00: limitaciones y reflexión ética.

Plan de contingencia: si no hay red o API key, ejecutar la aplicación en modo documental; si Streamlit no está en `PATH`, usar `\.venv\Scripts\python.exe -m streamlit run app.py`. No usar datos reales ni consultas de pacientes durante la grabación.

## Presentación oral 10 min
1 min: problema y objetivos. 2 min: arquitectura y AGENTS.md. 4 min: demo real. 1 min: evaluación y auditoría. 1 min: errores y correcciones humanas. 1 min: limitaciones, ética y cierre.

## Checklist de entrega
- [ ] PDF del reporte <=1500 palabras; existe el reporte Markdown verificado en `docs/REPORTE_FINAL.md`, pero el PDF aún no se ha exportado ni revisado.
- [x] GitHub público, historial de commits, `AGENTS.md`, README, tests, evals y auditoría.
- [ ] Video accesible de 3–5 minutos; guion preparado, grabación pendiente.
- [ ] Presentación de 10 minutos y ensayo; estructura y plan de contingencia preparados, ensayo pendiente.
