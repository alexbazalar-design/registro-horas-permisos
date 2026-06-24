# Prompt Gemini — Extraer método del curso UDNia

> Objetivo: que Gemini/Gem (que contiene el curso) vuelque el método estructurado
> para completar `docs/CURSO_UDNIA_RESUMEN.md`.

## Prompt

```
Eres la fuente de la metodología del curso UDNia sobre canales de YouTube faceless.
Resume el método del curso de forma estructurada y accionable. Incluye:

1. Criterios exactos para puntuar y validar un nicho (cómo se calcula la nota, y
   por qué el umbral es >= 8).
2. Flujo recomendado de Shorts -> vídeos largos (>8 min).
3. Buenas prácticas de SEO, miniaturas y retención (con números objetivo si los hay).
4. Frecuencia de publicación recomendada.
5. Qué partes del proceso conviene automatizar más adelante con n8n.

Devuelve el resultado en formato Markdown, claro y por secciones.
```

## Uso

Pegar la respuesta (depurada) en `docs/CURSO_UDNIA_RESUMEN.md`.
