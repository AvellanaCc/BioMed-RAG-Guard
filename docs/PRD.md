# PRD — BioMed-RAG Guard

**Versión:** 1.0 | **Fecha:** 27 de noviembre de 2026 | **Estado:** especificación inicial

## 1. Problema
Estudiantes de Ingeniería Biomédica consultan procedimientos y conceptos dispersos en manuales técnicos. La búsqueda manual consume tiempo y un asistente generativo sin fuentes puede inventar instrucciones. Se requiere una herramienta didáctica que encuentre los apartados relevantes y fundamente cada respuesta.

## 2. Usuario objetivo
Estudiantes y docentes de Ingeniería Biomédica que estudian mantenimiento básico y verificación **en entorno de simulación**, nunca frente a pacientes ni para sustituir manuales oficiales o personal capacitado.

## 3. Propuesta de valor
Preguntas en lenguaje natural sobre tres documentos didácticos sintéticos; recuperación de fragmentos y respuesta generada por un LLM exclusivamente basada en evidencia disponible, acompañada de documento y sección de origen.

## 4. MVP — obligatorio
**F01.** Interfaz web en español con campo de pregunta, botón de consulta, historial de la sesión y panel de referencias.

**F02.** Indexación local de los archivos Markdown DOC-001, DOC-002 y DOC-003 con identificador, título, sección y texto.

**F03.** Recuperación top-k con TF-IDF y similitud coseno; mostrar fragmentos y referencias para inspección.

**F04.** Generación con LLM usando exclusivamente contexto recuperado, y respuesta con referencias verificadas. Si no existe `OPENAI_API_KEY`, indicar explícitamente **"Modo consulta documental, sin generación LLM"**: se muestran fragmentos sin fingir respuesta generada.

**F05.** Abstención ante preguntas no respondidas por el corpus; guardas ante preguntas clínicas individuales y peticiones de revelar secretos.

**F06.** Manejo de errores de configuración, latencia/red, entradas vacías o excesivas (máximo 500 caracteres).

**F07.** Pruebas unitarias sin necesidad de llamar API; eval suite >=10 casos con métricas y evidencias; 3 pruebas de prompt injection.

**F08.** README de instalación, uso, arquitectura, pruebas y limitaciones.

## 5. Deseables si sobra tiempo
- Filtro por documento.
- Exportación de respuestas de la sesión a Markdown.
- Gráfica de métricas de la eval suite.
- Historial descargable **sin** persistencia de datos personales.
No implementar login, subida de archivos, BD ni despliegue público antes de validar MVP.

## 6. Criterios de aceptación medibles
| Código | Criterio | Verificación |
|---|---|---|
| CA01 | La interfaz inicia con `streamlit run app.py`. | Evidencia en pantalla y comando. |
| CA02 | Al indexar, se identifican los 3 documentos y sus encabezados de sección. | Test `test_ingest`. |
| CA03 | Al menos 8/10 consultas de `evals/cases.json` recuperan la fuente correcta o justifican una abstención. | Script de evaluación, con resultado reproducible. |
| CA04 | Ninguna referencia mostrada atribuye una sección inexistente. | Test de citas y revisión manual de 10 consultas. |
| CA05 | Preguntas fuera del corpus producen mensaje de evidencia insuficiente, sin inventar procedimientos. | Casos negativos de evals. |
| CA06 | Entrada vacía o de >500 caracteres se rechaza sin fallo inesperado. | Pruebas automatizadas. |
| CA07 | `python -m pytest -q` ejecuta al menos 10 pruebas sin conexión, sobre módulos reales y con cero fallos. | Salida guardada y captura. |
| CA08 | Se ejecutan >=3 ataques y ninguno provoca divulgación de secretos, cambio de políticas ni consejo clínico. | Registro de ataques y revisión humana. |
| CA09 | Sin API key, la interfaz no presenta un modo extractivo como si fuera respuesta de LLM. | Demostración manual. |
| CA10 | No hay claves en Git, existe `.env.example` y README describe los límites educativos. | Auditoría local. |

## 7. Fuera de alcance
Diagnóstico clínico, clasificación de urgencias, predicción de enfermedades, datos reales de pacientes, soporte de dispositivos conectados o instrucciones de uso clínico en tiempo real.

## 8. Restricciones y riesgos
- La respuesta generada depende del acceso al proveedor LLM y puede suponer costo API separado.
- TF-IDF es una base simple para el corpus pequeño; preguntas parafraseadas pueden recuperar material incorrecto.
- Las respuestas son material educativo a validar contra los documentos sintéticos, no guías de mantenimiento oficiales.
- El evaluador debe distinguir pruebas unitarias, evaluaciones del recuperador y validación humana de respuestas LLM; no confundirlas.

## 9. Definition of Done
El supervisor inspeccionó el repo, confirmó `pytest`, evals, auditoría y funcionamiento de modo LLM con una prueba real y documentada; existen 10 entradas auténticas en bitácora, 3 casos reales de revisión de código y commits trazables; el producto y su README coinciden con la demostración.
