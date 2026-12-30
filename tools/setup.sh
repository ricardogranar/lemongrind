#!/bin/sh
# Prepara una copia recien clonada: Python, compiladores de pruebas, c2t y Apple2TS (carpeta emulador/). Se puede repetir: solo hace lo que falte.
# Uso: tools/setup.sh           todo (para jugar en el Mac y para probar la entrega)
#      tools/setup.sh basico    sin Apple2TS: basta para compilar el juego (no hace falta node)
# Hace falta antes: brew install cc65 node
set -e
cd "$(dirname "$0")/.."
C2T=76c7a64c388c850db8bc9705be6ef52f04b2abd8                  # versiones fijas, para que el resultado sea siempre el mismo
A2TS=92c51ef8309eef2ef5305c5bc6f2d8365b48cf86
VENV=/tmp/a2venv; PY=$VENV/bin/python                         # si el Mac lo borra al reiniciar, se repite tools/setup.sh
falta() { echo "Falta $1. Se instala con: $2"; exit 1; }
command -v python3 >/dev/null && command -v clang >/dev/null && command -v git >/dev/null || falta "python3, clang o git" "xcode-select --install"
command -v ca65 >/dev/null || falta "ca65" "brew install cc65"
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
traer() { echo "Bajando $1 de $2"; git init -q "$W/$1"; git -C "$W/$1" fetch -q --depth 1 "$2" "$3"; git -C "$W/$1" checkout -q FETCH_HEAD; }

$PY -c 'import numpy,PIL' 2>/dev/null || { python3 -m venv $VENV; $VENV/bin/pip install -q pillow numpy; }
mkdir -p build/tools build/hw build/t
[ -x build/tools/c2t ] || { traer c2t https://github.com/datajerk/c2t.git $C2T; clang -w -Wno-strict-aliasing -I"$W/c2t" -O3 -o build/tools/c2t "$W/c2t/c2t.c" -lm; }
$PY tools/construye.py                                        # compila tambien los emuladores de pruebas
[ "$1" = basico ] && { echo "Listo para compilar."; exit 0; }

if [ ! -f emulador/index.html ]; then
  command -v npm >/dev/null || falta "node" "brew install node"
  traer a2ts https://github.com/ct6502/apple2ts.git $A2TS
  ( cd "$W/a2ts" && npm ci --no-audit --no-fund && node tools/copy-wasm.mjs && node tools/i18n/ensure-catalogs.mjs \
    && NODE_OPTIONS=--max-old-space-size=8192 npx vite build )
  mkdir -p emulador
  rsync -a --delete --exclude disks --exclude collections --exclude '*.map' --exclude CNAME --exclude juego "$W/a2ts/dist/" emulador/
  cp "$W/a2ts/LICENSE" emulador/LICENSE-Apple2TS.txt
fi
[ -f build/hw/apple2e_enh.rom ] || $PY tools/hw/getroms.py    # las ROM que usa el emulador de pruebas; se quedan en build/hw, fuera de git
[ -f web/lemongrind.dsk ] || $PY tools/entrega.py
echo "Listo. Doble clic en JUGAR.command para jugar."
