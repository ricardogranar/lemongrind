#!/bin/sh
# Doble clic: abre LEMONGRIND en un Apple IIe emulado (Apple2TS, carpeta emulador/) en el navegador. No hace falta internet.
cd "$(dirname "$0")" || exit 1
fin() { echo; echo "$1"; [ -t 0 ] && { printf 'Pulsa RETURN para cerrar. '; read -r _; }; exit 1; }
[ -f web/lemongrind.dsk ] || fin "Falta web/lemongrind.dsk. Se hace con: tools/entrega.py"
[ -f emulador/index.html ] || fin "Falta la carpeta emulador/. Abre el Terminal en esta carpeta y ejecuta: tools/setup.sh"
command -v python3 >/dev/null || fin "Falta python3. Instálalo escribiendo en el Terminal: xcode-select --install"
V=$(cksum < web/lemongrind.dsk | cut -d' ' -f1); D="lemongrind-$V.dsk"          # el nombre cambia con el juego: el navegador nunca usa uno viejo
mkdir -p emulador/juego; rm -f emulador/juego/lemongrind-*.dsk emulador/juego/lija-*.dsk; cp web/lemongrind.dsk "emulador/juego/$D"
P=${PORT:-6510}; N=0                                                # primer puerto libre, o el que ya sirve este mismo juego
while nc -z localhost $P 2>/dev/null; do
  curl -s -m 1 -f -o /dev/null "http://localhost:$P/juego/$D" && YA=1 && break
  P=$((P+1)); N=$((N+1)); [ $N -lt 20 ] || fin "No encuentro un puerto libre."
done
URL="http://localhost:$P/?machine=iie&boot=1&appmode=game&color=white&s6d1=http%3A%2F%2Flocalhost%3A$P%2Fjuego%2F$D"
cat <<T

  L E M O N G R I N D
  $URL

  Si no se oye nada, haz clic en la pantalla del juego: el navegador calla hasta que lo tocas.
  Flechas: moverse, frenar, girar y mantener el equilibrio.
  ESPACIO o Z (u Option izquierda): mantener para agacharse, soltar para saltar.
  X (u Option derecha): trucos en el aire, manual en el suelo.
  ESC: pausa. Todo lo demás, en README.md.

T
abre() { [ -n "$NO_OPEN" ] || open "$URL"; }
if [ -n "$YA" ]; then echo "  Ya estaba en marcha en otra ventana: uso esa."; abre; exit 0; fi
echo "  Para terminar, cierra esta ventana."
(sleep 1; abre) &
exec python3 -m http.server "$P" --bind localhost --directory emulador >/dev/null 2>&1
