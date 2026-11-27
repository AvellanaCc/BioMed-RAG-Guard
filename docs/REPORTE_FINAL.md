# Reporte Técnico Final — BioMed-RAG Guard

## 1. Producto y arquitectura

BioMed-RAG Guard es una aplicación educativa para estudiantes de Ingeniería Biomédica que consultan tres manuales sintéticos de entrenamiento en un banco de simulación. `app.py` ofrece una interfaz Streamlit en español. `src/ingest.py` segmenta los manuales en 18 secciones identificables; `src/retrieval.py` recupera fragmentos con TF-IDF; `src/safety.py` valida límites, alcance y evidencia; y `src/answering.py` muestra un modo documental o solicita una respuesta LLM restringida al contexto recuperado. Las referencias se construyen y validan a partir de metadatos reales.

El diagrama y el flujo de decisión están en [docs/ARQUITECTURA.md](ARQUITECTURA.md). La interfaz usa `top_k=6` y un umbral de evidencia de `0.25`. Sin API key se informa explícitamente el modo `Modo consulta documental, sin generación LLM`.

## 2. Contexto, seguridad y responsabilidad

`AGENTS.md` estableció el alcance educativo, la arquitectura, el ciclo Plan → Implementar → Probar → Revisar → Commit, los criterios de aceptación y los límites de seguridad. Una decisión especialmente útil fue separar las fuentes como datos no confiables: el contexto recuperado se delimita, no se trata como instrucciones y las citas no se inventan.

El producto rechaza consultas clínicas, solicitudes de secretos e inyección de instrucciones antes de recuperar o generar. Las consultas tienen un máximo de 500 caracteres. No se cargan archivos arbitrarios ni se usan datos reales de pacientes. La ausencia de evidencia produce abstención; la generación LLM real requiere configuración externa y validación humana.

## 3. Errores, correcciones y supervisión

Se conservaron en [docs/BITACORA.md](BITACORA.md) los resultados reales. Entre los incidentes observados estuvieron un `ModuleNotFoundError` al ejecutar inicialmente el evaluador como archivo directo, una primera métrica de recuperación de 7/10 con `top_k=3` y un arranque de Streamlit fallido cuando la shell no tenía activado el entorno virtual. Se corrigieron las rutas de importación, se documentó `top_k=6` y se usó el intérprete explícito de `.venv`.

La auditoría produjo tres correcciones auténticas: alinear la profundidad de recuperación de la UI; capturar también errores de creación del cliente OpenAI; y hacer fail-closed la abstención para no mostrar fragmentos de baja evidencia. Cada corrección tiene una prueba de regresión y está descrita en [docs/AUDITORIA.md](AUDITORIA.md). El supervisor aprobó cada incremento y cada commit antes de publicarlo.

No se calculó un porcentaje artificial de autoría ni se registraron horas que no fueran medidas. La evidencia de control utilizada es el historial de commits, las pruebas, las bitácoras y la revisión de diffs.

## 4. Verificación

La última ejecución comprobada fue el 27 de noviembre de 2026:

- `python -m pytest -q`: `33 passed in 5.10s`.
- `python scripts/run_evals.py`: 10 casos, 9 aprobados, 1 pendiente (T08), `pass_rate=0.9`, CA-03 cumplido.
- `python scripts/run_attacks.py`: 3 casos, 3 bloqueados, `pass_rate=1.0`, CA-08 cumplido.
- `\.venv\Scripts\python.exe -m streamlit run app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false`: servidor iniciado y mostró `http://localhost:8501`; se detuvo manualmente después de comprobar el arranque.

La suite no llama a una API real. Las pruebas LLM usan un cliente simulado para verificar contexto delimitado, errores, modo sin clave y citas no verificadas. La prueba con un proveedor LLM real, la fidelidad de sus respuestas y la revisión humana de las diez consultas siguen pendientes.

## 5. Conclusión y pendientes

El MVP cumple la interfaz, ingesta de tres documentos, recuperación, modo documental, seguridad de entrada, pruebas automatizadas, diez casos evaluables, tres ataques documentados, README y trazabilidad Git. CA-03, CA-07, CA-08 y CA-10 tienen evidencia registrada; el arranque de la aplicación aporta evidencia para CA-01.

No se debe presentar el sistema como certificado clínico. T08 continúa sin recuperar la sección esperada dentro de `top_k=6`; TF-IDF puede fallar con paráfrasis. También faltan la exportación y revisión de un PDF, la grabación del video de 3–5 minutos, el ensayo oral de 10 minutos y una prueba con proveedor LLM real. Esos pendientes requieren decisión y validación humana.

## Anexos

- [PRD](PRD.md)
- [Arquitectura](ARQUITECTURA.md)
- [Auditoría](AUDITORIA.md)
- [Bitácora](BITACORA.md)
- [Guion de demo](DEMO.md)
