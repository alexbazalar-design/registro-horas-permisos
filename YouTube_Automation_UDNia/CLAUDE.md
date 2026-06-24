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

## Criterio editorial — Regla de suma positiva (canal_001)

> Línea editorial **definitiva y aprobada** del canal "La Biblia en imágenes".
> Aplica a todo el contenido del `canal_001`.

Se permite usar dramatización visual, imaginación cinematográfica y recursos
narrativos potentes **siempre que el resultado sea positivo y respetuoso** con la
fe católica y el texto bíblico canónico.

**Regla práctica:**
- Si suma a la imaginación de forma **positiva**, puede aprobarse.
- Si suma a la imaginación pero **alimenta una idea negativa, confusa, ambigua o
  contraria a la fe**, debe rechazarse.
- Puede ser espectacular, pero **no puede deformar**.
- Puede generar asombro, pero **no confusión**.
- Puede impactar, pero **siempre debe sumar**.

### Aprobado

- Imágenes majestuosas, épicas o asombrosas.
- Representaciones visuales que ayuden a imaginar el pasaje bíblico.
- Tono de belleza, reverencia, contemplación y curiosidad sana.
- Interpretaciones visuales prudentes que no contradigan el sentido del texto.
- Sensación de grandeza, misterio sagrado o temor reverente.
- Recursos visuales que aumenten el interés por la Biblia sin deformarla.

### No aprobado

- Cualquier idea que alimente una percepción negativa de la fe católica.
- Ambigüedad doctrinal.
- Sospecha contra la Iglesia.
- Sensacionalismo oscuro o anticatólico.
- Morbo, burla o terror vulgar.
- Interpretaciones que deformen el sentido bíblico.
- Textos apócrifos como base del contenido.
- Teorías conspirativas.
- Predicciones actuales del fin del mundo.
- Relacionar profecías con política actual, microchips, noticias o conspiraciones.
- Cualquier tema que sugiera vínculos, hechos o interpretaciones no bíblicas sobre
  Jesús, la Virgen María, los apóstoles o la doctrina católica.
- Imágenes, música o clips con copyright.

### Lenguaje recomendado

- "según el texto bíblico"
- "el pasaje describe"
- "la visión de Ezequiel muestra"
- "San Juan describe en el Apocalipsis"
- "la Escritura presenta esta imagen"
- "una imagen poderosa de la Biblia"
- "símbolo bíblico"
- "visión profética"
- "representación visual inspirada en el pasaje"
- "una forma visual de contemplar este relato"
- "una imagen que invita al asombro"

### Lenguaje a evitar

- "la verdad oculta"
- "prohibido"
- "censurado"
- "la Iglesia lo ocultó"
- "nadie quiere que sepas"
- "Jesús y María Magdalena"
- "el Vaticano miente"
- "los textos que cambiaron la Biblia"
- "prueba definitiva"
- "confirmado por la ciencia" (si no hay fuente clara)
- "demoníaco" usado como recurso morboso
- "terrorífico" si convierte lo sagrado en horror vulgar

## Qué NO hacer (estado actual: Fase 0)

- No crear scripts complejos.
- No instalar dependencias.
- No conectar APIs.
- No crear automatizaciones reales.
- No usar datos sensibles ni claves.
- No subir a GitHub.
- Solo estructura documental.
