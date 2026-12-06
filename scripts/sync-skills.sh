#!/usr/bin/env bash
# Trae las herramientas de terceros del estudio, en las versiones con las que está probado:
#   - tools/video-use            ← browser-use/video-use (helpers + SKILL.md; enlazado como .claude/skills/video-use)
#   - .claude/skills/<hf skills> ← heygen-com/hyperframes (skills 0.9 y doctrina de motion)
#   - .claude/skills/gsap-*      ← greensock/gsap-skills (MIT)
#   - .claude/skills/anatomy     ← wheresryan22/anatomy (MIT): máquinas explicativas en isométrico
# Queda local al proyecto a propósito: `npx hyperframes skills update` instala en ~/.claude/skills (global).
#
#   scripts/sync-skills.sh            versiones fijadas (recomendado)
#   scripts/sync-skills.sh --latest   lo último de cada repositorio (puede romper el estudio; si upstream
#                                     renombra o quita una skill, el script se detiene sin tocar nada)
set -euo pipefail

VIDEO_USE_REV=43cfc566833548093455c9d4a46bd69913b7e552   # browser-use/video-use
HF_REV=c8235f123524584e86e90a6818ad1692f993e62e          # heygen-com/hyperframes (nov-2026; el CLI va fijado en scripts/hf)
GSAP_REV=aed9cfd3277740755f6bfc1155c7aa645403b760        # greensock/gsap-skills
ANAT_REV=1482e8469b0a9e0d8cc18ea2740a01423d29ae80        # wheresryan22/anatomy
if [ "${1:-}" = "--latest" ]; then VIDEO_USE_REV=HEAD; HF_REV=HEAD; GSAP_REV=HEAD; ANAT_REV=HEAD; fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS="$ROOT/.claude/skills"
mkdir -p "$ROOT/tools" "$SKILLS"

# Skills de HyperFrames (skills/ del repo). Fuera a propósito: figma, remotion-to-hyperframes, slideshow.
HF_SKILLS=(hyperframes hyperframes-cli hyperframes-registry media-use reverse-any-video style-sampling)
# Doctrina interna del repositorio (en .claude/skills del repo de hyperframes)
HF_INTERNAL=(motion-doctrine cut-the-curve captions-overlay seam-craft oversized-cursor)
# Skills oficiales de GSAP. Fuera: scrolltrigger, react, frameworks (son para páginas web, no video).
GSAP_SKILLS=(gsap-core gsap-timeline gsap-plugins gsap-utils gsap-performance)
# anatomy, sin las páginas/PDF de ejemplo ya construidos, tests ni metadatos del repo.
ANATOMY_KEEP=(SKILL.md LICENSE kit references scripts examples)
ANATOMY_EXCLUDE=(--exclude='*.pdf' --exclude='examples/*/*.html' --exclude='*.test.mjs')

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fetch() {  # url carpeta revisión
  if [ "$3" = HEAD ]; then git clone -q --depth 1 "$1" "$2"
  else git init -q "$2" && git -C "$2" fetch -q --depth 1 "$1" "$3" && git -C "$2" checkout -q FETCH_HEAD; fi
}

echo "→ descargando"
fetch https://github.com/heygen-com/hyperframes "$TMP/hf" "$HF_REV"
fetch https://github.com/greensock/gsap-skills "$TMP/gsap" "$GSAP_REV"
fetch https://github.com/wheresryan22/anatomy "$TMP/anatomy" "$ANAT_REV"

missing=()
for s in "${HF_SKILLS[@]}";   do [ -f "$TMP/hf/skills/$s/SKILL.md" ]         || missing+=("hyperframes:skills/$s"); done
for s in "${HF_INTERNAL[@]}"; do [ -f "$TMP/hf/.claude/skills/$s/SKILL.md" ] || missing+=("hyperframes:.claude/skills/$s"); done
for s in "${GSAP_SKILLS[@]}"; do [ -f "$TMP/gsap/skills/$s/SKILL.md" ]       || missing+=("gsap-skills:skills/$s"); done
for f in "${ANATOMY_KEEP[@]}"; do [ -e "$TMP/anatomy/$f" ]                     || missing+=("anatomy:$f"); done
if [ ${#missing[@]} -gt 0 ]; then
  echo "✗ upstream cambió: faltan ${missing[*]}" >&2
  echo "  No se tocó nada. Usa las versiones fijadas (sin --latest) o ajusta las listas de este script." >&2
  exit 1
fi
mkdir -p "$TMP/anatomy-skill"
(cd "$TMP/anatomy" && rsync -a "${ANATOMY_EXCLUDE[@]}" "${ANATOMY_KEEP[@]}" "$TMP/anatomy-skill/")

echo "→ video-use"
if [ ! -d "$ROOT/tools/video-use/.git" ]; then git clone -q https://github.com/browser-use/video-use "$ROOT/tools/video-use"; fi
git -C "$ROOT/tools/video-use" fetch -q origin
if [ "$VIDEO_USE_REV" = HEAD ]; then git -C "$ROOT/tools/video-use" checkout -q origin/HEAD
else git -C "$ROOT/tools/video-use" checkout -q "$VIDEO_USE_REV"; fi
ln -sfn ../../tools/video-use "$SKILLS/video-use"

echo "→ skills"
replace() {  # carpeta-fuente nombre: copia primero y luego cambia (nunca deja la skill a medias)
  rm -rf "$SKILLS/.$2.new"; cp -R "$1" "$SKILLS/.$2.new"
  rm -rf "${SKILLS:?}/$2"; mv "$SKILLS/.$2.new" "$SKILLS/$2"
}
for s in "${HF_SKILLS[@]}";   do replace "$TMP/hf/skills/$s" "$s"; done
for s in "${HF_INTERNAL[@]}"; do replace "$TMP/hf/.claude/skills/$s" "$s"; done
for s in "${GSAP_SKILLS[@]}"; do replace "$TMP/gsap/skills/$s" "$s"; done
cp "$TMP/gsap/LICENSE" "$SKILLS/gsap-core/LICENSE.gsap-skills"
replace "$TMP/anatomy-skill" anatomy
# skills de la 0.8 que la 0.9 juntó en `hyperframes` (por si quedaron de una instalación anterior)
for old in hyperframes-core hyperframes-animation hyperframes-keyframes hyperframes-creative hyperframes-audio \
           hyperframes-studio talking-head-recut embedded-captions motion-graphics general-video; do
  rm -rf "${SKILLS:?}/$old"
done
short() { git -C "$1" rev-parse --short HEAD; }
printf 'hyperframes %s\ngsap-skills %s\nanatomy %s\n' "$(short "$TMP/hf")" "$(short "$TMP/gsap")" "$(short "$TMP/anatomy")" \
  > "$SKILLS/.hyperframes-version"

echo "✓ video-use @ $(git -C "$ROOT/tools/video-use" rev-parse --short HEAD), $(tr '\n' ' ' < "$SKILLS/.hyperframes-version")"
