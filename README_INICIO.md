# BioMed-RAG Guard — Kit inicial para dirigir a Codex

**Este ZIP no contiene aún una aplicación desarrollada ni pruebas ejecutadas.** Contiene la especificación, el contexto del agente, tres manuales sintéticos, casos de evaluación y plantillas de evidencia para que Codex construya el producto bajo supervisión humana.

## Cómo empezar
1. Descomprime este paquete en una carpeta local, por ejemplo `BioMed-RAG-Guard`.
2. Abre esa carpeta como proyecto o workspace en el equipo donde utilizas Codex.
3. Si trabajas con Codex conectado a GitHub, asegúrate de que sea el mismo repositorio y tenga los documentos del paquete.
4. Pega a Codex el texto completo de `PROMPT_01_PARA_CODEX.txt`.
5. Revisa su respuesta: **solo debe proponer el plan, sin editar nada todavía**.
6. Después de aprobar el plan, dale la primera tarea del backlog; exige pruebas reales y revisión del diff antes de commit.

## Aclaración importante
La sesión de Codex autenticada con ChatGPT no equivale a disponer de una clave gratuita para usar una API LLM dentro de la aplicación. El modo de generación en vivo requiere proveedor LLM habilitado. Sin clave se podrá mostrar recuperación documental, claramente identificada como tal.

## Evidencia académica
Completa `docs/BITACORA.md` conforme realmente trabajes; agrega capturas, comandos, resultados y hash de commit. No conviertas plantillas ni casos preparados en resultados o experiencias que aún no ocurrieron.
