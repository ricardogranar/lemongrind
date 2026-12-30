# LEMONGRIND — mapa y contratos entre módulos

`/tmp/a2venv/bin/python tools/construye.py` compila todo en `build/lemongrind.po`; `tools/driver.py` maneja el emulador; `tools/mide.py` mide ciclos; `tools/entrega.py` rehace `web/`, con la página que manda el juego al Apple (`tools/pagina.py` y `pagina.html`).
Presupuesto: **40.560 ciclos por fotograma** (2 campos PAL = 25 fps). El motor gasta ~22.600 de media y 32.000 de pico.

## Memoria principal
| Zona | Uso |
|---|---|
| $00-$1F render y sprites (volátil) · $26-$2B y $3C-$4F disco (volátil) · $50-$57 descompresor · $58-$79 núcleo · $80-$FF segmento ZEROPAGE | `src/zp.inc` |
| $0300-$03FF y $0800-$0803 | del Disk II: no tocar |
| $0804-$0BFF | BSS |
| $0C00-$19FF | tablas de desplazamiento de sprites |
| $1A00 gh, $1BC0 sl, $1D80 LVO | suelo, pendientes, raíles y objetos del nivel (los trae su paquete) |
| $2000-$5FFF | dos páginas gráficas. $4000-$5FFF es el búfer de carga: al cargar, enseñar la página 1 |
| $6000-$97FF | MAIN: segmentos CODE y DATA |
| $9800-$BFFF | paquete del patinador: $9800-$BB7F el patinador, $BB80-$BFFF la patrulla (`tools/policia.py`, la misma en los cuatro). En la portada y los menús puede usarlo otro paquete |
| $D000-$DFFF banco 2 | render desenrollado (lleno) · banco 1: LCD1, 4 KB, música |
| $E000-$FFF9 | LC y LCBSS |

Auxiliar: $0800-$1FFF fondo lejano, $2000-$AFFF mundo, $B000/$B100/$B200 TOP/BOT/CID, $BF00-$BFFF objetos.s, $B300-$BEFF libre.
Con RAMRD=auxiliar solo se puede ejecutar desde la tarjeta de lenguaje. Para usar el banco 1: `lda $C08B` dos veces y volver con `$C083` dos veces.

## Pantalla
Filas 0-15 marcador, 16-159 campo (144), 160-191 texto de combo y mensajes. El marcador y el texto se escriben en las dos páginas.

## Reglas del código
- 65C02 (sin RMB/SMB/BBR/BBS). `VPOLL` al menos cada 4.500 ciclos; destruye A. `stm` es temporal de render/sprite.
- Las etiquetas `@` se cortan con cualquier etiqueta normal. Nada de `.local` en macros que se usen entre `@`.
- En los parques claros (`LVO+5`<>0) `ob_tono` pone en negativo chapas y gato; patinador y patrulla se pintan igual que de noche. Un sprite del patinador ocupa como mucho 255 octetos y 4 de ancho.
- La patrulla no puede pisar suelo por encima de la fila 68 del campo: `po_trozo`, asomando por la izquierda, mancharía el marcador. Hoy el más alto al que llega es la 81.
- Queda muy poco sitio: ~50 octetos en MAIN, ~190 en LC y ~80 en LCD1 (lo dice `construye.py`). Lo nuevo, a MENUC o a los paquetes.
- Cada módulo solo toca sus archivos. Lo que necesite de otro, se pide por estos contratos.
- Trabaja en una copia propia (`rsync -a --exclude .git <proyecto>/ /tmp/lg-<módulo>/`) y al acabar copia SOLO tus archivos al proyecto.

## Módulos y contratos
| Archivo | Rutinas que ofrece |
|---|---|
| `src/skater.s`, `src/trucos.s` | `sk_init`, `skater`, `camera`; `tr_init`, `trucos` (cada fotograma, tras `skater`), `dibuja` (elige pose y pinta tabla y cuerpo) |
| `src/objetos.s` | `ob_init`, `objetos` (choques, romper, recoger), `ob_dibuja`; variables `obj_hechos` (bits: 0 puntos, 1 locos, 2 chapas, 3 romper, 4 gato), `n_chapas`, `n_rotos` |
| `src/policia.s` | `po_init`, `policia` (cada fotograma, tras `objetos`), `po_dibuja` (tras `ob_dibuja`); `po_mul`, `po_esq` (multas y esquinazos de la partida) |
| `src/especiales.inc` | `esta`: qué dibujo de la tabla acompaña al especial de cada patinador |
| `src/texto.s` | `txt` (A/X = cadena acabada en 0, `tcol` 0-39, `tfil` fila de pantalla; en las páginas de `tpag`: 1, 2 o 3 = las dos), `txtnum` (3 octetos BCD) |
| `src/hud.s` | `hud_init`, `hud` (como mucho 1.500 ciclos por fotograma: solo lo que cambia) |
| `src/menus.s` | `portada`, `menu`, `resumen`, `pausa`; deja `quien` (0-3), `parque` (0-5), `modo` (0 barrio, 1 libre, 2 pique) |
| `src/sonido.s` | `snd_init`, `snd` (A = efecto SFX_xxx; prioridad alta gana), `snd_idle` (lo llama `flip` mientras espera: puede sonar hasta que `vcnt` llegue a `stm`), `mus_portada` (bloqueante; vuelve al pulsar algo) |

Variables de partida (BSS, en `src/juego.inc`): `puntos` (3 BCD, bajo primero), `combo` (3 BCD), `mult`, `especial` (0-100), `t_seg` (BCD), `t_min`, `equi` (con signo, -100..100),
`msg` (puntero al nombre del último truco), `msgn` (cambia cada vez que hay truco nuevo), `mejoras` (4).

SFX: OLLIE, CAE, GRIND (continuo, se pide cada fotograma), TRUCO, COBRA, CAIDA, CHAPA, ROMPE, GATO, ESPECIAL, MENU, TIEMPO.

## Patinador: paquete en $9800
$9800 + pose: octeto bajo de la dirección del sprite; $9880 + pose: alto. Datos desde $9900 y como mucho hasta $BB7F. Lista de poses, en `tools/poses.py`. Formato de sprite: `src/sprite.s`.
El cuerpo y la tabla son sprites distintos. Ancla: centro, y en los pies (cuerpo) o en las ruedas (tabla). Cuerpo de hasta 21x30; la tabla mide 21x5 en llano.

## Nivel
`tools/niveles/<parque>.py` con `FOTO=(x,y)` (esquina de su postal de 140x80 en el menú) y `crea()` que devuelve un `Nivel` (`tools/nivel.py`). Objetos: `n.obj(tipo,x,y,dato)`, con (x,y) = centro de la base:
1 chapa, 2 rompible (dato = columnas de ancho; registrar también en `n.rompibles.append((x0,x1))`), 3 gato, 4 zona con nombre (dato = índice en `n.zonas`).

## Añadidos al contrato
- Textos de los menús en `tools/textos.py`; retratos en `tools/retratos/*.png` (84x96, 1 bit); portada y final en `tools/portada.py`.
- `src/main.s`: `portada` -> `menu` -> `carga` -> partida -> `resumen`. `partida` devuelve 0 se juega, 1 cuenta atrás, negativo se acabó.
- El código de los menús (segmento MENUC) viaja en el paquete MENUS y se ejecuta en $9800; por eso `construye.py` da a veces dos vueltas.
- `mus_ini`, `mus_fin`, `mus_on`; `ob_avisos`, `ob_ml/ob_mh`, `ob_umb`; `tr_turno`, `cobra`, `ultimo`, `mejor`. `mult` va en BCD; `equi`=0 es que no hay barra.
- Foso = suelo en la fila 142 o 143. Un nivel admite 42 objetos y 32 columnas de cosas que se rompen, sobre base plana.
- Pruebas: `Juego().entra(parque,quien,modo)` del driver lleva directo a la partida. Todas las `prueba_*.py` y `mide.py` se pueden lanzar a la vez.
