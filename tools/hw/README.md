# tools/hw: emulador fiel del Apple IIe Enhanced PAL

Comprueba lo que `tools/emu.c` da por hecho: ROM real, carga por cassette, formateo y escritura
del disquete a nivel de flujo magnético y tiempos exactos. Va entre 60 y 200 veces más rápido que la máquina real.

```sh
python3 tools/hw/getroms.py                                      # saca las ROM de emulador/ a build/hw/ (fuera de git)
clang -O2 -o build/hw/emuhw tools/hw/emuhw.c -lm
```

Lo usan `tools/prueba_arranque.py`, `tools/cinta/prueba.py` y, con `EMU=build/hw/emuhw`, las demás `tools/prueba_*.py`.

## Uso

`build/hw/emuhw [imagen.po|.dsk] [floppy|block] [--ram emu|00|ff|dram|rndN] [--semilla N] [--roms DIR]`

Lee órdenes por stdin. Entiende todas las de `tools/emu.c` (`run cyc until flips key hold joy btn shot shotc wav0 wav
peek peekaux poke watch regs prof dumpprof`), así que `tools/driver.py` funciona cambiando el binario. Además:

| Orden | Qué hace |
|---|---|
| `type TEXTO\n` | teclea (`\n` = RETURN, `\e` = ESC, `\xHH`) y espera a que se lea todo |
| `textscreen` | pantalla de texto de 40/80 columnas; `sw` conmutadores |
| `reset`, `power [ram]` | CTRL-RESET; apagar y encender |
| `seg S` | avanza S segundos |
| `tape F.wav [k=v ...]` | carga y reproduce; `tape play/stop/rewind/seek S/pos` |
| `disk load/save F`, `disk check` | mete o saca una imagen (al sacarla decodifica las pistas y verifica los checksums) |
| `disk blank [cero]` | disco sin formatear: flujo aleatorio, o sin flujo |
| `disk wp 0/1`, `rpm %`, `jitter ns`, `eject`, `pos`, `log n` | `disk2 ...` para la unidad 2 |
| `cmpmem HEX F`, `loadmem HEX F`, `dumpmem F` | compara o carga memoria; vuelca main 64K, aux 64K y los dos bancos 1 de $D000 |
| `pokeaux`, `iolog 1`, `lax 1` | `lax`: no parar en opcodes no garantizados; se comporta como el chip NCR/GTE |

Un disco vacío se deja girando, como en la máquina: `run 100`, `reset`, `run 20` llega a `]`.

Parámetros de `tape`: `speed` (%), `gain` (digital, recorta), `vol` (V de pico a fondo de escala, 1), `noise` (rms),
`hum` (50 Hz), `dc`, `ofs` (V, offset del operacional), `inv=1` (polaridad), `rs=44100` (remuestreo), `lp`, `hp` (66,3 Hz),
`slew` (0,5 V/us), `vth` (umbral TTL, 1,3 V), `ch` (1 izq., 2 der.), `interp=sinc|lin|hold`, `play=0`.

## Qué modela

- **CPU** (`cpu65c02.h`): cada acceso es un ciclo, con lecturas fantasma. `cputest.py` lo verifica con 461.689 casos
  de SingleStepTests y el test de Klaus Dormann. RMB/SMB/BBR/BBS/WAI/STP y los NOP sin documentar son error.
  Diferencia voluntaria con SingleStepTests: en `STA abs,X` sin cruce de página se lee antes la dirección efectiva,
  como en el chip real. Sin ese doble acceso, DOS no puede escribir discos (Sather, 9-22).
- **Disk II** (`disk2.h`): secuenciador idéntico a la PROM P6 en sus 512 combinaciones, 2 pasos por ciclo, registro de
  datos, motor con 1 s de retardo, cabezal de 4 fases con cuartos de pista y ruido del MC3470 si no hay flujo.
- **Cassette** (`tape.h`): DAC, condensador de 100 nF y 12k/12k, MC1458/741 inversor con histéresis (+103/-75 mV en
  el jack) y subida limitada. Valores medidos en Applefritter («Apple cassette interface rabbit hole»).
- **MMU/IOU**: 80STORE, RAMRD, tarjeta de lenguaje, INTCXROM, INTC8ROM, $C019, bus flotante, 558 que no se redispara.

## No modela

Sonido `$C020` (SAVE), interrupciones, generador de caracteres (`shot` solo pinta HGR), modos 80 columnas gráficos,
desgaste o alineación de una unidad concreta, ni la tarjeta A2Pico (`block` es una ranura 7 a alto nivel).

## `alargar.py`

La ROM Enhanced espera 3,55 o 3,78 s de tono de 770 Hz antes de cada registro y c2t solo da 4,0 s. En el WAV «seguro» el
tercer registro se queda con 76 ms de margen. `alargar.py entrada.wav salida.wav 2` añade 2 s a cada cabecera.
