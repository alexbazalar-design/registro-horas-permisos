# Prompt Claude — Automatizaciones (futuro)

> Rol: Claude Code prepara automatizaciones SOLO cuando el flujo manual esté
> validado. Hoy (Fase 0) esto está **en espera**.

## Precondiciones para automatizar

- [ ] Nicho validado (nota >= 8).
- [ ] Canal definido (nombre, branding, propuesta).
- [ ] Flujo manual completado al menos una vez (vídeo publicado de principio a fin).
- [ ] Decisión aprobada por ChatGPT/Iván.

## Prompt base (cuando se autorice)

```
El flujo manual ya está validado. Como orquestador técnico, propón un plan de
automatización por fases pequeñas para [PARTE DEL PROCESO], usando n8n/API.
Antes de implementar:
1. Lista los pasos manuales a automatizar.
2. Indica qué datos/credenciales harían falta (sin pedirlas ni guardarlas en el repo).
3. Señala riesgos (políticas de YouTube, calidad, coste).
Espera validación antes de crear nada.
```

## Notas

- No conectar APIs ni guardar claves en el repositorio.
- Ver `automatizaciones/n8n_pendiente.md` para el detalle del backlog.
