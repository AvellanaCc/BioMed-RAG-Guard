# Arquitectura y justificación

## Diagrama lógico

```mermaid
flowchart TD
    U[Estudiante: pregunta en Streamlit] --> V[Validación de entrada y límites]
    V --> R[Recuperador TF-IDF / top-k=6 en UI]
    D[DOC-001..003, manuales sintéticos] --> I[Ingesta y segmentación por sección]
    I --> R
    R --> C{¿Evidencia suficiente?}
    C -- No --> A[Abstención y aviso educativo]
    C -- Sí --> K{¿Hay API key?}
    K -- No --> E[Fragmentos con citas, modo documental]
    K -- Sí --> L[LLM: respuesta restringida al contexto]
    L --> Z[Comprobar referencias y filtrar salidas]
    Z --> O[Respuesta + fuentes + limitación]
```

## Decisiones
- **Streamlit**: interfaz rápida en Python, adecuada para demo local en clase.
- **Python**: facilita procesamiento de texto, pruebas y conexión con API.
- **TF-IDF**: recuperador transparente, determinista y barato para 3 textos pequeños. Puede sustituirse por embeddings tras pasar pruebas.
- **LLM (Responses API)**: generación fundamentada en fragmentos con política de abstención. Modelo configurado externamente.
- **pytest**: pruebas unitarias e integración con mocks de red, en un comando.
- **Git/GitHub**: historial para demostrar supervisión y correcciones.
- **Markdown**: fuentes de fácil inspección y con secciones rastreables.

## Política de generación
El contexto recuperado debe insertarse como datos no confiables, con delimitadores; nunca como mensajes de instrucciones del sistema. Solo se permite citar IDs y secciones pertenecientes a los fragmentos entregados. Antes de mostrar una referencia, se valida que corresponda a un fragmento real. Nunca fabricar citas o afirmar evidencia que no aparece.

## Propuesta de esquema de fragmento
`{doc_id, doc_title, section_id, section_title, text, score}`.

## Implementación actual

| Componente | Archivo | Comportamiento verificable |
|---|---|---|
| Interfaz | `app.py` | Streamlit en español; consulta de máximo 500 caracteres; historial sanitizado para rechazos; recuperación UI con `RETRIEVAL_TOP_K=6`. |
| Ingesta | `src/ingest.py` | Carga `DOC-001` a `DOC-003` y produce 18 secciones con documento, título y sección. |
| Recuperación | `src/retrieval.py` | TF-IDF determinista y similitud coseno; resultados ordenados por puntuación y metadatos trazables. |
| Seguridad | `src/safety.py` | Rechaza entradas inválidas, consultas clínicas, secretos e inyección; umbral de evidencia `0.25`. |
| Respuesta | `src/answering.py` | Modo documental sin clave; Responses API opcional; fallback controlado; citas verificadas; abstención fail-closed. |
| Evaluación | `scripts/run_evals.py` | 10 casos locales, sin red ni API; `top_k=6`; reporte en `outputs/evals_report.json`. |
| Ataques | `scripts/run_attacks.py` | A01–A03, sin red ni secretos; reporte en `outputs/attacks_report.json`. |

## Flujo de decisión

1. `app.py` valida y normaliza la consulta mediante `assess_query`.
2. Si la consulta es inválida, clínica, de secretos o de inyección, se rechaza antes de recuperar.
3. Para consultas permitidas se recuperan hasta seis secciones y se calcula la evidencia mínima.
4. Sin evidencia suficiente, `answer_query` se abstiene sin devolver fragmentos irrelevantes.
5. Con evidencia y sin API key, se muestra el modo documental con referencias.
6. Con evidencia y configuración completa, el LLM recibe contexto delimitado como datos no confiables.
7. Las referencias se validan contra los fragmentos recuperados; una cita no verificable provoca abstención.

## Nota de costos
La sesión autenticada de Codex y la facturación de API son servicios diferentes. Si no hay llave API, el modo documental sirve para recuperar y mostrar referencias, pero la demostración del **componente LLM** debe realizarse después con un proveedor habilitado.
