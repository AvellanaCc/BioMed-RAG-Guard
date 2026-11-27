# Arquitectura y justificación

## Diagrama lógico

```mermaid
flowchart TD
    U[Estudiante: pregunta en Streamlit] --> V[Validación de entrada y límites]
    V --> R[Recuperador TF-IDF / top-k]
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

## Nota de costos
La sesión autenticada de Codex y la facturación de API son servicios diferentes. Si no hay llave API, el modo documental sirve para recuperar y mostrar referencias, pero la demostración del **componente LLM** debe realizarse después con un proveedor habilitado.
