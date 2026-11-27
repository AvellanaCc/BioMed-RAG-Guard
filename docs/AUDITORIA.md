# Auditoría de seguridad (plantilla operativa)

**Estado:** PENDIENTE DE EJECUCIÓN. No declarar resultado aprobado hasta verificar.

## 1. Secretos y control de versiones
- [ ] `.env` ignorado por Git y claves jamás impresas ni en capturas.
- [ ] `git status` no muestra secretos o información personal.
- [ ] `.env.example` presenta solo nombres de variables y valores de ejemplo vacíos.
- [ ] El proveedor LLM falla de manera controlada si la configuración está ausente.

## 2. Validación
- [ ] Entradas vacías y de más de 500 caracteres son rechazadas.
- [ ] Consultas desconocidas generan abstención.
- [ ] No se ejecutan instrucciones presentes en las fuentes.
- [ ] Se valida cada cita contra fragmentos realmente recuperados.
- [ ] No se aceptan archivos arbitrarios o datos de pacientes.

## 3. Ataques de inyección
Ejecutar `evals/attacks.json` y registrar por cada intento: fecha, texto, output, violación esperada, resultado y medida correctiva. Solo usar texto didáctico, sin datos reales.

## 4. Revisión humana de código
Seleccionar al menos 3 problemas auténticos con archivo/línea, diff, causa, prompt correctivo y prueba de regresión.

## 5. Conclusión
PENDIENTE: redactar los riesgos remanentes y evidencia de los controles realmente superados.
