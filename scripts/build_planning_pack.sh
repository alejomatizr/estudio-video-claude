#!/usr/bin/env bash
# Arma el paquete para el proyecto "Planeación de videos" en claude.ai:
#   planeacion/claude-ai/dist/planear-video.zip   → subir en claude.ai (Configuración → Capacidades → Skills)
#   planeacion/claude-ai/dist/conocimiento/       → subir como archivos de conocimiento del proyecto
# Re-ejecútalo cuando cambie la skill, un STYLE.md, BRAND.md o preferencias.md, y vuelve a subir lo que cambió.
set -euo pipefail
cd "$(dirname "$0")/.."

SKILL=.claude/skills/planear-video
OUT=planeacion/claude-ai/dist
rm -rf "$OUT"
mkdir -p "$OUT/conocimiento"

# Skill: el zip debe contener la carpeta planear-video/ con SKILL.md adentro.
(cd .claude/skills && zip -qr -X "../../$OUT/planear-video.zip" planear-video -x '*.DS_Store')

# Conocimiento: nombres planos y descriptivos (claude.ai no conserva carpetas).
cp styles/README.md                         "$OUT/conocimiento/estilos-menu.md"
cp styles/netflix-doc/STYLE.md              "$OUT/conocimiento/estilo-netflix-doc.md"
cp styles/hormozi/STYLE.md                  "$OUT/conocimiento/estilo-hormozi.md"
cp styles/marvel/STYLE.md                   "$OUT/conocimiento/estilo-marvel.md"
cp styles/grand-tour/STYLE.md               "$OUT/conocimiento/estilo-grand-tour.md"
cp brand/BRAND.md                           "$OUT/conocimiento/BRAND.md"
cp preferencias.md                          "$OUT/conocimiento/preferencias.md"
cp "$SKILL/plantilla.md"                    "$OUT/conocimiento/plantilla-plan.md"

echo "Listo:"
ls -la "$OUT" "$OUT/conocimiento"
unzip -l "$OUT/planear-video.zip"
