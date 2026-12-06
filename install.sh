#!/usr/bin/env bash
# Instalador del estudio de video para macOS (Apple Silicon recomendado).
#
#   ./install.sh               instala todo, preguntando antes de cada descarga grande
#   ./install.sh --si          responde "sí" a todo (sin preguntas)
#   ./install.sh --sin-orquesta   omite las librerías de orquesta (~4.4 GB)
#   ./install.sh --sin-generos    omite las librerías de géneros, graves de cine y Surge XT (~7 GB;
#                                 se pueden instalar después con scripts/install_musica.sh)
#
# Es idempotente: se puede volver a correr; salta lo que ya está.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
YES=0; ORCH=1; GEN=1
for a in "$@"; do
  case "$a" in
    --si|--yes|-y) YES=1 ;;
    --sin-orquesta) ORCH=0 ;;
    --sin-generos) GEN=0 ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "Opción desconocida: $a"; exit 1 ;;
  esac
done

ok()   { printf "  \033[32m✓\033[0m %s\n" "$*"; }
step() { printf "\n\033[1m→ %s\033[0m\n" "$*"; }
warn() { printf "  \033[33m!\033[0m %s\n" "$*"; }
ask()  { [ "$YES" = 1 ] && return 0; read -r -p "  $1 [s/N] " r; [[ "$r" =~ ^[sSyY]$ ]]; }

# ───────────────────────────── 0. sistema
step "Sistema"
[ "$(uname)" = "Darwin" ] || { echo "Este estudio por ahora solo funciona en macOS."; exit 1; }
[ "$(uname -m)" = "arm64" ] && ok "macOS en Apple Silicon" || warn "Mac Intel: funciona, pero la transcripción será mucho más lenta (sin Metal)."
FREE_GB=$(df -g "$ROOT" | awk 'NR==2{print $4}')
ok "Espacio libre: ${FREE_GB} GB (el estudio completo ocupa ~16 GB)"
[ "$FREE_GB" -lt 20 ] && warn "Poco espacio: considera --sin-generos y --sin-orquesta."

# ───────────────────────────── 1. Homebrew y programas
step "Programas (Homebrew)"
if ! command -v brew >/dev/null; then
  echo "  Falta Homebrew. Instálalo desde https://brew.sh y vuelve a correr este script."; exit 1
fi
# paquete de Homebrew : comando que debe existir (si ya existe, venga de donde venga, no se toca)
PKGS=(ffmpeg:ffmpeg whisper-cpp:whisper-cli node:node uv:uv zbar:zbarimg git:git fluid-synth:fluidsynth)
MISSING=()
for pc in "${PKGS[@]}"; do command -v "${pc#*:}" >/dev/null || MISSING+=("${pc%%:*}"); done
if [ "${#MISSING[@]}" -gt 0 ]; then
  echo "  Faltan: ${MISSING[*]}"
  if ask "¿Instalarlos con Homebrew?"; then brew install "${MISSING[@]}"; else echo "  Sin esos programas no funciona el estudio."; exit 1; fi
fi
ok "ffmpeg, whisper.cpp, node, uv, zbar, git, fluidsynth"
NODE_MAJOR=$(node -p 'process.versions.node.split(".")[0]')
[ "$NODE_MAJOR" -ge 22 ] && ok "Node $NODE_MAJOR (HyperFrames necesita ≥ 22)" || { warn "Node $NODE_MAJOR es viejo: brew upgrade node"; exit 1; }

# ───────────────────────────── 2. video-use + skills de HyperFrames
step "video-use y skills (HyperFrames, GSAP, anatomy; desde sus repositorios oficiales)"
mkdir -p tools .claude/skills
bash scripts/sync-skills.sh
(cd tools/video-use && uv sync -q) && ok "Entorno de video-use"

# ───────────────────────────── 3. entornos de Python
step "Entorno de transcripción (WhisperX, ~1 GB)"
if [ ! -x tools/stt/.venv/bin/python ]; then
  if ask "¿Crear tools/stt (descarga PyTorch y WhisperX, ~1 GB)?"; then
    uv venv -q --python 3.12 tools/stt/.venv
    uv pip install -q --python tools/stt/.venv/bin/python "whisperx==3.8.6" num2words numpy
  fi
fi
[ -x tools/stt/.venv/bin/python ] && ok "tools/stt" || warn "tools/stt no instalado (sin él no hay transcripción)"

step "Entorno de imagen y música (~650 MB)"
if [ ! -x tools/media/.venv/bin/python ]; then
  uv venv -q --python 3.12 tools/media/.venv
fi
uv pip install -q --python tools/media/.venv/bin/python numpy scipy soundfile soxr librosa pretty_midi \
  mido pedalboard pyloudnorm opencv-python-headless scikit-image segno pymupdf
ok "tools/media"

# ───────────────────────────── 4. modelo de Whisper
step "Modelo de transcripción (whisper.cpp large-v3-turbo q5_0, ~550 MB)"
MODEL=tools/models/ggml-large-v3-turbo-q5_0.bin
if [ ! -s "$MODEL" ]; then
  if ask "¿Descargar el modelo desde Hugging Face (ggerganov/whisper.cpp, licencia MIT)?"; then
    mkdir -p tools/models
    curl -fL --progress-bar -o "$MODEL.part" https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin
    mv "$MODEL.part" "$MODEL"
  fi
fi
[ -s "$MODEL" ] && ok "$MODEL" || warn "Sin modelo: la transcripción no funcionará."

# ───────────────────────────── 5. librerías de orquesta
if [ "$ORCH" = 1 ]; then
  step "Librerías de orquesta (opcional, ~4.4 GB)"
  mkdir -p tools/samples
  if [ ! -d tools/samples/vsco2ce/Strings ]; then
    if ask "¿Descargar VSCO 2 Community Edition (~2.1 GB, licencia CC0)?"; then
      T=$(mktemp -d)
      curl -fL --progress-bar -o "$T/vsco.zip" https://codeload.github.com/sgossner/VSCO-2-CE/zip/refs/heads/master
      unzip -q "$T/vsco.zip" -d "$T" && rm -rf tools/samples/vsco2ce && mv "$T/VSCO-2-CE-master" tools/samples/vsco2ce
      rm -rf "$T"
    fi
  fi
  if [ -d tools/samples/vsco2ce/Strings ] && ! ls tools/samples/vsco2ce/*.sfz >/dev/null 2>&1; then
    echo "  Descargando los 75 instrumentos .sfz de VSCO (rama SFZ)…"
    curl -fsSL "https://api.github.com/repos/sgossner/VSCO-2-CE/git/trees/SFZ?recursive=1" \
      | python3 -c 'import json,sys; print("\n".join(x["path"] for x in json.load(sys.stdin)["tree"] if x["path"].endswith(".sfz")))' \
      | while IFS= read -r f; do curl -fsSL -o "tools/samples/vsco2ce/$f" "https://raw.githubusercontent.com/sgossner/VSCO-2-CE/SFZ/${f// /%20}"; done
  fi
  ls tools/samples/vsco2ce/*.sfz >/dev/null 2>&1 && ok "VSCO 2 CE ($(ls tools/samples/vsco2ce/*.sfz | wc -l | tr -d ' ') instrumentos)"
  if [ ! -d "tools/samples/sso/Sonatina Symphonic Orchestra" ]; then
    if ask "¿Descargar Sonatina Symphonic Orchestra 4.0 (~1.3 GB, licencia CC Sampling Plus 1.0)?"; then
      T=$(mktemp -d)
      curl -fL --progress-bar -o "$T/sso.zip" https://codeload.github.com/peastman/sso/zip/refs/tags/v4.0
      unzip -q "$T/sso.zip" -d "$T" && rm -rf tools/samples/sso && mv "$T/sso-4.0" tools/samples/sso
      rm -rf "$T"
    fi
  fi
  [ -d "tools/samples/sso/Sonatina Symphonic Orchestra" ] && ok "Sonatina 4.0"
fi

# ───────────────────────────── 5a. librerías de géneros, graves de cine y Surge XT
if [ "$GEN" = 1 ]; then
  step "Librerías para componer por género (opcional, ~7 GB)"
  if [ "$YES" = 1 ]; then bash scripts/install_musica.sh --si; else bash scripts/install_musica.sh; fi
fi

# ───────────────────────────── 5b. estilos de película, recetas de tomas, física y voz
step "Estilos, recetas de tomas, física y voz (~360 MB)"
pin_clone() {   # carpeta url commit: clon superficial fijado a un commit (solo lectura; no se corren sus scripts)
  local dir="$1" url="$2" sha="$3"
  if [ "$(git -C "$dir" rev-parse HEAD 2>/dev/null)" != "$sha" ]; then
    rm -rf "$dir"; mkdir -p "$dir"
    git -C "$dir" init -q && git -C "$dir" remote add origin "$url"
    git -C "$dir" fetch -q --depth 1 origin "$sha" && git -C "$dir" checkout -q FETCH_HEAD
  fi
}
if ask "¿Clonar lemo-opuscar (99 estilos de película, ~260 MB) y video-shotcraft (124 recetas de tomas, ~100 MB)?"; then
  pin_clone tools/lemo-opuscar https://github.com/lemomo-ai/lemo-opuscar.git 439b98af08b04400f8fd8a8dd19cd773c0c96532
  pin_clone tools/video-shotcraft https://github.com/Vincentwei1021/video-shotcraft.git 4f563b92a0faa6d401ed67249c369609cc304c60
fi
[ -d tools/lemo-opuscar/styles ] && ok "tools/lemo-opuscar ($(ls tools/lemo-opuscar/styles/*/STYLE.md | wc -l | tr -d ' ') estilos)"
[ -d tools/video-shotcraft/references ] && ok "tools/video-shotcraft"
mkdir -p tools/physics
[ -f tools/physics/package.json ] || printf '{ "name": "studio-physics", "private": true, "type": "module",\n  "dependencies": { "@dimforge/rapier3d-compat": "0.21.0" } }\n' > tools/physics/package.json
(cd tools/physics && npm install --silent --no-audit --no-fund >/dev/null) && ok "tools/physics (Rapier 0.21.0)"
[ -x tools/tts/.venv/bin/python ] || uv venv -q --python 3.12 tools/tts/.venv
uv pip install -q --python tools/tts/.venv/bin/python "edge-tts==7.2.3" && ok "tools/tts (edge-tts, solo borradores)"

# ───────────────────────────── 6. prueba rápida
step "Prueba rápida"
tools/media/.venv/bin/python -c "import soundfile, soxr, scipy, pretty_midi, mido, pedalboard, pyloudnorm, cv2" && ok "Librerías de imagen y audio"
[ -x scripts/hf ] && scripts/hf --version >/dev/null 2>&1 && ok "HyperFrames $(scripts/hf --version 2>/dev/null | tail -1) (scripts/hf)"
[ -d tools/physics/node_modules ] && node scripts/physics_bake.mjs --demo -o "$(mktemp -d)/demo.json" >/dev/null && ok "Física: escena de prueba precalculada"
[ -x tools/stt/.venv/bin/python ] && tools/stt/.venv/bin/python -c "import whisperx" 2>/dev/null && ok "WhisperX"
if [ -s "$MODEL" ]; then
  T=$(mktemp -d)
  say -v Paulina "Hola, esta es una prueba del estudio." -o "$T/p.aiff" 2>/dev/null || say "Hola, esta es una prueba del estudio." -o "$T/p.aiff"
  ffmpeg -nostdin -v error -y -i "$T/p.aiff" -ar 16000 -ac 1 "$T/p.wav"
  HEARD=$(whisper-cli -m "$MODEL" -l es -nt -np "$T/p.wav" 2>/dev/null | tr -d '\n')
  rm -rf "$T"
  echo "$HEARD" | grep -qi "prueba" && ok "Transcripción: \"${HEARD# }\"" || warn "La transcripción de prueba no funcionó (whisper-cli dijo: '$HEARD')"
fi
if [ -d tools/samples/vsco2ce/Strings ] && [ -d "tools/samples/sso/Sonatina Symphonic Orchestra" ]; then
  tools/media/.venv/bin/python examples/musica/cuatro_piezas.py humor >/dev/null && ok "Orquesta: projects/musica/out/humor/humor.wav"
fi
if [ -d tools/samples/generos/big_rusty_drums/Programs ] && [ -d "tools/plugins/Surge XT.vst3" ]; then
  tools/media/.venv/bin/python examples/generos/muestrario.py synthwave >/dev/null && ok "Géneros: projects/musica/generos/out (synthwave)"
fi

cat <<'EOF'

Listo. Abre esta carpeta con Claude Code (claude, o la app de escritorio) y pídele, por ejemplo:
  "Te dejo este video en projects/mi-video/raw/. Edítalo."
Antes, si quieres, llena preferencias.md con tus gustos.
EOF
