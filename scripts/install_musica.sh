#!/usr/bin/env bash
# Librerías para componer por género (scripts/genre_kit.py) y graves de cine (compose_kit: sc.fx, sc.sub808).
# Todo se descarga de su fuente oficial; nada de esto se redistribuye en el repositorio.
#
#   scripts/install_musica.sh                todo, preguntando antes de cada bloque
#   scripts/install_musica.sh --si           sin preguntas
#   scripts/install_musica.sh generos graves surge   solo esos bloques
#
#   generos  ~5.8 GB  baterías, guitarras, bajos, saxos (sfzinstruments, CC0), VCSL latino (CC0),
#                     E-pianos de Greg Sullivan (CC BY 3.0), MuseScore General (MIT), Groove MIDI (CC BY 4.0)
#   graves   ~0.7 GB  bajos Karoryfer (CC0), impactos de OpenGameArt (CC0) y 98 efectos de tráiler de los
#                     bundles GDC de Sonniss (royalty-free, sin atribución; prohibido redistribuirlos)
#   surge    ~0.4 GB  Surge XT 1.3.4 (GPL-3): el VST3 va a tools/plugins y sus patches a
#                     ~/Library/Application Support/Surge XT (donde el plugin los busca)
#
# Idempotente: salta lo que ya está. Licencias y créditos: CREDITS.md y sound-design/GENEROS.md §22.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

YES=0; WANT=()
for a in "$@"; do
  case "$a" in
    --si|--yes|-y) YES=1 ;;
    generos|graves|surge) WANT+=("$a") ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "Opción desconocida: $a"; exit 1 ;;
  esac
done
[ ${#WANT[@]} -eq 0 ] && WANT=(generos graves surge)

ok()   { printf "  \033[32m✓\033[0m %s\n" "$*"; }
warn() { printf "  \033[33m!\033[0m %s\n" "$*"; }
step() { printf "\n\033[1m→ %s\033[0m\n" "$*"; }
ask()  { [ "$YES" = 1 ] && return 0; read -r -p "  $1 [s/N] " r; [[ "$r" =~ ^[sSyY]$ ]]; }
want() { [[ " ${WANT[*]} " == *" $1 "* ]]; }

# zip de un release → carpeta destino (los zips de sfzinstruments ya traen la estructura que espera el kit)
get_zip() {  # destino url marcador
  local dest="$1" url="$2" mark="$3"
  if [ -e "$dest/$mark" ]; then ok "$(basename "$dest") (ya estaba)"; return; fi
  local T; T=$(mktemp -d)
  echo "  · $(basename "$dest") ← ${url##*/}"
  curl -fL --progress-bar -o "$T/x.zip" "$url"
  mkdir -p "$dest"
  unzip -q -o "$T/x.zip" -d "$dest"
  rm -rf "$dest/__MACOSX"
  rm -rf "$T"
  [ -e "$dest/$mark" ] && ok "$(basename "$dest")" || { warn "$(basename "$dest"): no apareció $mark"; return 1; }
}

SFZ=https://github.com/sfzinstruments
G=tools/samples/generos
B=tools/samples/graves

# ───────────────────────────── géneros
if want generos && ask "¿Descargar las librerías de géneros (~5.8 GB)?"; then
  step "Librerías de géneros → $G"
  get_zip $G/virtuosity_drums     $SFZ/virtuosity_drums/releases/download/v0.925/Virtuosity_Drums_v0.925.zip Programs
  get_zip $G/big_rusty_drums      $SFZ/karoryfer.big-rusty-drums/releases/download/v1.100/Big_Rusty_Drums_1100.zip Programs
  get_zip $G/black_green_guitars  $SFZ/karoryfer.black-and-green-guitars/releases/download/v1.000/Karoryfer_Black_And_Green_Guitars_1000.zip Programs
  get_zip $G/shinyguitar          $SFZ/karoryfer.shinyguitar/releases/download/v1.002/Karoryfer.Shinyguitar.v1.002.zip Shinyguitar
  get_zip $G/emilyguitar          $SFZ/karoryfer.emilyguitar/releases/download/v1.001/Karoryfer.Emilyguitar.v1.001.zip Emilyguitar
  get_zip $G/fashionbass          $SFZ/karoryfer.fashionbass/releases/download/v1.001/Karoryfer.Fashionbass.v1.001.zip Fashionbass
  get_zip $G/black_blue_basses    $SFZ/karoryfer.black-and-blue-basses/releases/download/v1.002/Black_And_Blue_Basses_1002.zip Programs
  get_zip $G/weresax              $SFZ/karoryfer.weresax/releases/download/v1.003/Karoryfer.Weresax.v.1.003.zip Weresax
  get_zip $G/bear_sax             $SFZ/karoryfer.bear-sax/releases/download/v1.004/Karoryfer.Bear_Sax.v1.004.zip Bear_Sax

  # Greg Sullivan E-Pianos (Wurlitzer, Pianet, CP80), CC BY 3.0: va con crédito
  if [ ! -d "$G/greg_sullivan_epianos/Wurlitzer EP200" ]; then
    T=$(mktemp -d); echo "  · greg_sullivan_epianos"
    curl -fsSL -o "$T/e.tgz" https://codeload.github.com/sfzinstruments/GregSullivan.E-Pianos/tar.gz/refs/heads/master
    tar -xzf "$T/e.tgz" -C "$T" && rm -rf "$G/greg_sullivan_epianos" && mkdir -p "$G" \
      && mv "$T/GregSullivan.E-Pianos-master" "$G/greg_sullivan_epianos"; rm -rf "$T"
  fi
  [ -d "$G/greg_sullivan_epianos/Wurlitzer EP200" ] && ok "greg_sullivan_epianos"

  # MuseScore General (soundfont GM, MIT): respaldo para acordeón, bandoneón, nylon… (con fluidsynth)
  M=$G/musescore_general; mkdir -p $M
  for f in MuseScore_General.sf3 MuseScore_General_License.md MuseScore_General_Readme.md MuseScore_General_Sample_Sources.csv; do
    [ -s "$M/$f" ] || curl -fL --progress-bar -o "$M/$f" "https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/$f"
  done
  ok "musescore_general"

  # Groove MIDI Dataset (solo MIDI), CC BY 4.0: va con crédito
  if [ ! -d "$G/groove_midi/groove" ]; then
    T=$(mktemp -d)
    curl -fsSL -o "$T/g.zip" https://storage.googleapis.com/magentadata/datasets/groove/groove-v1.0.0-midionly.zip
    mkdir -p "$G/groove_midi" && unzip -q "$T/g.zip" -d "$G/groove_midi"; rm -rf "$T" "$G/groove_midi/__MACOSX"
  fi
  [ -d "$G/groove_midi/groove" ] && ok "groove_midi"

  # VCSL (CC0): solo la percusión latina, saxos, vibráfono, marimba y kalimbas (~0.6 GB de 5.9 GB).
  # Las muestras están en la rama master y los .sfz en la rama sfz (como en VSCO).
  VCSL_DIRS="$(cat <<'EOF'
Aerophones/Reed Aerophones/Saxello
Aerophones/Reed Aerophones/Tenor Saxophone
Electrophones/TX81Z/Clavisynth
Electrophones/TX81Z/FM Piano
Electrophones/TX81Z/Piano 1
Idiophones/Plucked Idiophones/Kalimba, Kenya
Idiophones/Plucked Idiophones/Kalimba, Tanzania
Idiophones/Struck Idiophones/Agogo Bells
Idiophones/Struck Idiophones/Cabasa
Idiophones/Struck Idiophones/Cajon
Idiophones/Struck Idiophones/Claps
Idiophones/Struck Idiophones/Claves
Idiophones/Struck Idiophones/Cowbells
Idiophones/Struck Idiophones/Guiro
Idiophones/Struck Idiophones/Hi-Hat Cymbal
Idiophones/Struck Idiophones/Marimba
Idiophones/Struck Idiophones/Shaker - Legacy
Idiophones/Struck Idiophones/Shaker, Large
Idiophones/Struck Idiophones/Shaker, Small
Idiophones/Struck Idiophones/Slit Drum
Idiophones/Struck Idiophones/Tambourine 1
Idiophones/Struck Idiophones/Tambourine 2
Idiophones/Struck Idiophones/Vibraphone
Idiophones/Struck Idiophones/Vibraslap
Idiophones/Struck Idiophones/Woodblock
Membranophones/Struck Membranophones/Bongos
Membranophones/Struck Membranophones/Conga
Membranophones/Struck Membranophones/Darbuka
Membranophones/Struck Membranophones/Frame Drum
Membranophones/Struck Membranophones/Snare Drum, Modern 1
EOF
)"
  if [ ! -d "$G/vcsl/Idiophones/Struck Idiophones/Guiro" ]; then
    echo "  · vcsl (selección, sparse checkout)"
    rm -rf "$G/vcsl"
    git clone -q --filter=blob:none --no-checkout https://github.com/sgossner/VCSL "$G/vcsl"
    git -C "$G/vcsl" sparse-checkout init --no-cone
    { echo /README.md; while IFS= read -r d; do printf '/%s/\n' "$d"; done <<< "$VCSL_DIRS"; } > "$G/vcsl/.git/info/sparse-checkout"
    git -C "$G/vcsl" checkout -q master
    rm -rf "$G/vcsl/.git"                                   # la copia de git duplica el peso
  fi
  if [ -d "$G/vcsl/Idiophones/Struck Idiophones/Guiro" ] && [ ! -f "$G/vcsl/Idiophones/Struck Idiophones/Guiro.sfz" ]; then
    echo "  · vcsl: instrumentos .sfz (rama sfz)"
    curl -fsSL "https://api.github.com/repos/sgossner/VCSL/git/trees/sfz?recursive=1" \
      | VCSL_DIRS="$VCSL_DIRS" python3 -c 'import json,os,sys
dirs=[d for d in os.environ["VCSL_DIRS"].splitlines() if d]
for x in json.load(sys.stdin)["tree"]:
    p=x["path"]
    if p.endswith(".sfz") and any(p.startswith(d) for d in dirs): print(p)' \
      | while IFS= read -r f; do
          curl -fsSL -o "$G/vcsl/$f" "https://raw.githubusercontent.com/sgossner/VCSL/sfz/$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$f")"
        done
  fi
  [ -d "$G/vcsl/Idiophones/Struck Idiophones/Guiro" ] && ok "vcsl ($(find "$G/vcsl" -name '*.sfz' | wc -l | tr -d ' ') instrumentos)"
fi

# ───────────────────────────── graves de cine
if want graves && ask "¿Descargar los graves de cine y bajos (~0.7 GB)?"; then
  step "Graves de cine → $B"
  get_zip $B/bajos/growlybass $SFZ/karoryfer.growlybass/releases/download/v1.002/Karoryfer.Growlybass.v1.002.zip Growlybass
  get_zip $B/bajos/sneakybass $SFZ/karoryfer.sneakybass/releases/download/v1.000/Sneakybass_v1.000.zip Sneakybass
  get_zip $B/bajos/caveman    $SFZ/karoryfer.caveman-cosmonaut/releases/download/v1.001/Karoryfer.Caveman_Cosmonaut.v1.001.zip Caveman_Cosmonaut
  get_zip $B/oga_impacts      https://opengameart.org/sites/default/files/impacts.zip Impacts
  # Sonniss GDC (selección de 98 archivos, licencia https://sonniss.com/gdc-bundle-license/): se baja archivo por
  # archivo del espejo público de los bundles; la lista (url → ruta) está en scripts/graves_sonniss.tsv
  n=0; fail=0
  while IFS=$'\t' read -r url rel; do
    [ -s "$rel" ] && { n=$((n+1)); continue; }
    mkdir -p "$(dirname "$rel")"
    if curl -fsSL -o "$rel.part" "$url"; then mv "$rel.part" "$rel"; n=$((n+1)); else rm -f "$rel.part"; fail=$((fail+1)); fi
  done < scripts/graves_sonniss.tsv
  [ "$fail" = 0 ] && ok "sonniss ($n efectos)" || warn "sonniss: $n bajados, $fail fallaron (vuelve a correr el script)"
  tools/media/.venv/bin/python scripts/fx_catalog.py >/dev/null && ok "catálogo medido (scripts/fx_catalog.py)"
fi

# ───────────────────────────── Surge XT
if want surge; then
  DATA="$HOME/Library/Application Support/Surge XT"
  if [ -d "tools/plugins/Surge XT.vst3" ] && [ -d "$DATA/patches_factory" ]; then
    ok "Surge XT (ya estaba)"
  elif ask "¿Descargar Surge XT 1.3.4 (~420 MB, GPL-3; sin instalador: el VST3 queda en tools/plugins y los patches en ~/Library/Application Support/Surge XT)?"; then
    step "Surge XT"
    T=$(mktemp -d)
    curl -fL --progress-bar -o "$T/s.dmg" https://github.com/surge-synthesizer/releases-xt/releases/download/1.3.4/surge-xt-macOS-1.3.4.dmg
    hdiutil attach -quiet -nobrowse -readonly -mountpoint "$T/mnt" "$T/s.dmg"
    pkgutil --expand "$T"/mnt/*.pkg "$T/pkg"
    hdiutil detach -quiet "$T/mnt"
    mkdir -p "$T/vst" "$T/res" tools/plugins
    (cd "$T/vst" && gunzip -c "$T/pkg/Surge_XT_VST3.pkg/Payload" | cpio -id --quiet)
    (cd "$T/res" && gunzip -c "$T/pkg/Surge_XT_Resources.pkg/Payload" | cpio -id --quiet)
    rm -rf "tools/plugins/Surge XT.vst3" && mv "$T/vst/Surge XT.vst3" tools/plugins/
    if [ -d "$DATA/patches_factory" ]; then
      ok "patches: ya había una instalación en $DATA (no se tocó)"
    else
      mkdir -p "$DATA" && cp -R "$T/res/." "$DATA/"
    fi
    rm -rf "$T"
    [ -d "tools/plugins/Surge XT.vst3" ] && [ -d "$DATA/patches_factory" ] && ok "Surge XT 1.3.4 ($(find "$DATA/patches_factory" -name '*.fxp' | wc -l | tr -d ' ') patches de fábrica)"
  fi
fi
