#!/usr/bin/env bash
# Trae las herramientas de terceros del estudio, en las versiones con las que está probado:
#   - tools/video-use            ← browser-use/video-use (helpers + SKILL.md; enlazado como .claude/skills/video-use)
#   - .claude/skills/<hf skills> ← heygen-com/hyperframes (skills y doctrina de motion)
# Queda local al proyecto a propósito: `npx hyperframes skills update` instala en ~/.claude/skills (global).
#
#   scripts/sync-skills.sh            versiones fijadas (recomendado)
#   scripts/sync-skills.sh --latest   lo último de cada repositorio (puede romper el estudio: HyperFrames
#                                     reorganizó sus skills después de la versión fijada)
set -euo pipefail

VIDEO_USE_REV=43cfc566833548093455c9d4a46bd69913b7e552     # browser-use/video-use
HYPERFRAMES_REV=4efe5f206d07ca07bac58247f78e19ecd8875768   # heygen-com/hyperframes (serie v0.8.1xx, sep-2026)
if [ "${1:-}" = "--latest" ]; then VIDEO_USE_REV=HEAD; HYPERFRAMES_REV=HEAD; fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS="$ROOT/.claude/skills"
mkdir -p "$ROOT/tools" "$SKILLS"

HF_SKILLS=(
  hyperframes hyperframes-core hyperframes-animation hyperframes-keyframes
  hyperframes-creative hyperframes-cli hyperframes-registry hyperframes-audio
  hyperframes-studio media-use
  talking-head-recut embedded-captions motion-graphics general-video
)
# Doctrina interna del repositorio (en .claude/skills del repo de hyperframes)
HF_INTERNAL=(motion-doctrine cut-the-curve captions-overlay seam-craft oversized-cursor)

checkout() {  # url, carpeta, revisión
  if [ ! -d "$2/.git" ]; then git clone -q "$1" "$2"; fi
  git -C "$2" fetch -q origin
  if [ "$3" = HEAD ]; then git -C "$2" checkout -q origin/HEAD; else git -C "$2" checkout -q "$3"; fi
}

echo "→ video-use"
checkout https://github.com/browser-use/video-use "$ROOT/tools/video-use" "$VIDEO_USE_REV"
ln -sfn ../../tools/video-use "$SKILLS/video-use"

echo "→ hyperframes skills"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
checkout https://github.com/heygen-com/hyperframes "$TMP/hf" "$HYPERFRAMES_REV"
for s in "${HF_SKILLS[@]}"; do
  if [ -d "$TMP/hf/skills/$s" ]; then rm -rf "${SKILLS:?}/$s" && cp -R "$TMP/hf/skills/$s" "$SKILLS/$s"
  else echo "  ! $s no existe en esta versión de hyperframes"; fi
done
for s in "${HF_INTERNAL[@]}"; do
  if [ -d "$TMP/hf/.claude/skills/$s" ]; then rm -rf "${SKILLS:?}/$s" && cp -R "$TMP/hf/.claude/skills/$s" "$SKILLS/$s"
  else echo "  ! $s no existe en esta versión de hyperframes"; fi
done
git -C "$TMP/hf" rev-parse --short HEAD > "$SKILLS/.hyperframes-version"

echo "✓ video-use @ $(git -C "$ROOT/tools/video-use" rev-parse --short HEAD), hyperframes @ $(cat "$SKILLS/.hyperframes-version")"
