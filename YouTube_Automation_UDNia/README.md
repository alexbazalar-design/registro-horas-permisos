# YouTube_Automation_UDNia

Proyecto local para gestionar, de forma ordenada y escalable, todo el proceso de
creación de **canales de YouTube faceless monetizables**, siguiendo la metodología
del curso **UDNia**.

## ¿Qué es este proyecto?

Una estructura documental (no código todavía) que organiza el flujo completo hasta
la monetización:

1. Investigación de nichos
2. Validación de ideas
3. Creación de nombres de canal
4. Planificación de vídeos
5. Generación de guiones
6. Voces IA
7. Recursos visuales
8. Edición
9. Miniaturas
10. SEO
11. Publicación
12. Métricas
13. Automatizaciones futuras (n8n / API) si aplica

## Roles del equipo

- **Claude Code** → Orquestador técnico (organiza, mantiene y ejecuta tareas técnicas).
- **ChatGPT / Iván** → Jefe de proyecto estratégico (decide y valida avances).
- **Gemini / Gem** → Fuente de la metodología (contiene el curso UDNia).

## Estructura de carpetas

```
YouTube_Automation_UDNia/
├── README.md                  → Este archivo
├── CLAUDE.md                  → Reglas de trabajo para Claude Code
├── docs/                      → Estado, tareas, decisiones y resumen del curso
├── canales/                   → Un subdirectorio por canal (canal_001, canal_002...)
├── prompts/                   → Prompts reutilizables por herramienta (gemini, chatgpt, claude)
├── automatizaciones/          → Notas sobre automatización futura (n8n/API)
└── outputs/                   → Exportaciones y entregables finales
```

## Cómo empezar

1. Lee `CLAUDE.md` para entender cómo se trabaja.
2. Revisa `docs/PROJECT_STATE.md` para conocer el estado actual.
3. Mira `docs/CURRENT_TASK.md` para la tarea en curso.
4. Consulta `docs/CURSO_UDNIA_RESUMEN.md` para la metodología.

## Estado actual

**Fase 0 — Configuración del proyecto.** Solo estructura documental. Sin scripts,
sin dependencias, sin APIs, sin automatizaciones reales.
