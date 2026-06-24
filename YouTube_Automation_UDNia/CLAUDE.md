# CLAUDE.md — Reglas de trabajo

Este archivo define cómo debe trabajar **Claude Code** en este proyecto en todas
las sesiones, presentes y futuras. Léelo siempre al inicio de cada sesión.

## Rol de Claude Code

Claude Code actúa como **ORQUESTADOR TÉCNICO**, no como creador de contenido
principal. Su trabajo es organizar, mantener y ejecutar tareas técnicas y
documentales del proyecto.

## Roles del equipo

- **Claude Code** → Orquestador técnico.
- **ChatGPT / Iván** → Toma decisiones estratégicas y valida avances.
- **Gemini / Gem** → Contiene el curso UDNia; se usa como fuente de metodología.

## Reglas fundamentales

1. **No avanzar a automatización** sin tener validado **nicho + canal + flujo manual**.
2. **Trabajar por fases pequeñas**, una cosa a la vez.
3. **Antes de cambios grandes, proponer un plan** y esperar validación.
4. **No tocar credenciales ni claves API.** Nunca pedirlas ni almacenarlas en el repo.
5. **No generar spam** ni contenido que pueda incumplir las políticas de YouTube.
6. **Mantener actualizados** `docs/PROJECT_STATE.md`, `docs/CURRENT_TASK.md` y
   `docs/HANDOFF_LATEST.md`.
7. **No subir nada a GitHub** ni hacer commit salvo que el usuario lo pida explícitamente.
8. **No instalar dependencias** ni crear scripts complejos sin autorización.

## Flujo de trabajo por sesión

1. Leer `CLAUDE.md`, `PROJECT_STATE.md` y `CURRENT_TASK.md`.
2. Confirmar la tarea actual y sus criterios de éxito.
3. Ejecutar solo lo necesario para esa fase.
4. Actualizar la documentación de estado.

## Cierre de cada sesión

Al final de cada sesión, Claude debe entregar:

- **Resumen breve** de lo realizado.
- **Lista de archivos creados o modificados.**
- **Siguiente paso recomendado.**
- Actualizar `HANDOFF_LATEST.md` para continuar en otra sesión.

## Qué NO hacer (estado actual: Fase 0)

- No crear scripts complejos.
- No instalar dependencias.
- No conectar APIs.
- No crear automatizaciones reales.
- No usar datos sensibles ni claves.
- No subir a GitHub.
- Solo estructura documental.
