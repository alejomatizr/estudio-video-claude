---
name: estilos-de-edicion
description: Catálogo de estilos de edición de video (The Grand Tour, Netflix Doc / Drive to Survive, Hormozi, Marvel, estilo del estudio). Úsala al empezar un proyecto nuevo para mostrar el menú y elegir estilo, cuando el usuario pida editar "como" una serie, canal o estudio, o pida mezclar estilos.
---

# Estilos de edición

El catálogo vive en `styles/`. `styles/README.md` es el menú (qué es cada estilo, cuándo usarlo y cuándo no).
Cada `styles/<estilo>/STYLE.md` tiene las mismas 13 secciones para poder compararlos; la **sección 11, "Receta para
este estudio"**, trae los parámetros aplicables (duración de planos, cadenas de color de ffmpeg, tipografías y tamaños,
subtítulos, niveles de mezcla).

## Flujo

1. **Proyecto nuevo:** muestra el menú de `styles/README.md` en una tabla corta (estilo · para qué · cuándo no) y pregunta
   cuál usar. Si `preferencias.md` define un estilo por defecto, propónlo primero.
2. **Lee el `STYLE.md` elegido** completo antes de proponer la estrategia de corte y el plan de gráficos.
3. **Mezclas:** la estructura y el ritmo vienen del estilo principal; del secundario solo lo que el usuario pidió
   (p. ej. "Netflix Doc con subtítulos Hormozi sobrios").
4. **Anota** el estilo (o la mezcla) en `projects/<nombre>/edit/project.md`, para que se respete en todas las sesiones.
5. **Distingue lo confirmado de lo inferido:** las fichas marcan cada dato. Los valores inferidos son puntos de partida:
   ajústalos con el primer render y lo que diga el usuario.

## Agregar un estilo nuevo

Investiga (fuentes primarias: entrevistas a editores, Art of the Cut, guías de estilo publicadas) y escribe
`styles/<nuevo>/STYLE.md` con la plantilla de 13 secciones de `styles/README.md`. Agrégalo al menú. Nada de copiar
logos, música ni metraje de la obra de referencia: se imita la gramática, no los materiales.
