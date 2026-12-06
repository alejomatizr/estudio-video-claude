# Cómo dejar funcionando la planeación de videos

```
claude.ai (planear)  ──plan.md──▶  Claude Code, este estudio (editar)
```

## Una sola vez: preparar claude.ai (~5 min)

0. **Generar el paquete** (ya está generado; repítelo si cambias algo):
   ```bash
   scripts/build_planning_pack.sh
   ```
   Crea `planeacion/claude-ai/dist/planear-video.zip` y la carpeta `planeacion/claude-ai/dist/conocimiento/`.

1. **Activar la ejecución de código.** En claude.ai: *Configuración → Capacidades*. Enciende
   **"Ejecución de código y creación de archivos"** (las skills lo necesitan).

2. **Subir la skill.** En la misma página, sección **Skills** → *Subir skill* → elige
   `planeacion/claude-ai/dist/planear-video.zip`. Verifica que aparezca **planear-video** y que esté encendida.

3. **Crear el proyecto.** *Proyectos → Crear proyecto* → nombre: **Planeación de videos**.

4. **Instrucciones del proyecto.** Abre el proyecto → *Instrucciones* → pega el texto de
   `planeacion/claude-ai/INSTRUCCIONES_PROYECTO.md`.

5. **Conocimiento del proyecto.** *Archivos / Conocimiento → Agregar* → sube los 8 archivos de
   `planeacion/claude-ai/dist/conocimiento/` (estilos, BRAND, preferencias, plantilla).

6. **Probar.** En un chat nuevo del proyecto escribe: *"Quiero planear un reel de 45 s sobre <tema>"*.
   Debería preguntarte en bloques de 2–3 preguntas, mostrarte el menú de estilos y entregarte un `plan.md`
   descargable con las 10 secciones. En el celular, la app de Claude usa el mismo proyecto.

## Cada video

1. **Planear** en el proyecto de claude.ai (o aquí mismo, diciendo "planeemos un video").
   Para ideas sueltas: *"Anota esta idea: …"* (modo rápido).
2. **Grabar** usando la lista de tomas y las notas de grabación del plan.
3. **Editar:** abre una sesión de Claude Code en este estudio y pásame:
   - el `plan.md` (pegado o arrastrado), y
   - la ruta del video crudo.

   Yo lo guardo en `projects/<nombre>/plan.md`, te resumo el plan en una frase, te pregunto solo lo pendiente
   y arranco con el corte.

## Mantenimiento

- Si cambias la skill, un estilo, `BRAND.md` o `preferencias.md` (en la raíz del estudio): corre `scripts/build_planning_pack.sh` y
  vuelve a subir lo que cambió (la skill se reemplaza subiendo el zip de nuevo; los archivos de conocimiento,
  borrando el viejo y subiendo el nuevo).
- Cuando aprendamos algo nuevo de tus gustos editando, lo agrego a `preferencias.md` y te aviso para resubirlo.
