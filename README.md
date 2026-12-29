# LIJA

Un juego de patinar para el **Apple IIe**, el ordenador de Apple de los años ochenta. Es un juego **original**: la historia, los personajes, los
parques, los dibujos, la música y los textos están hechos para él. Autor: Ricardo Graña (G.RICH).

![Portada](web/captura-portada.png)

El ayuntamiento de **Puerto Lija** quiere cerrar los sitios donde se patina. Cuatro vecinos los recorren de noche, uno a uno, para llegar a la
verbena de San Asfalto y ganarla.

| El solar | Las azoteas | La verbena |
|---|---|---|
| ![El solar](web/captura-solar.png) | ![Las azoteas](web/captura-azoteas.png) | ![La verbena](web/captura-verbena.png) |

## Jugar en el Mac

Haz doble clic en **`JUGAR.command`**. Se abre una ventana de texto (déjala abierta: es la que sirve el juego) y el navegador con un Apple IIe de
mentira que arranca solo. Tarda unos diez segundos en salir la portada. No hace falta internet.

- **No suena.** Haz clic en la pantalla del juego: los navegadores callan hasta que se toca la página.
- **El Mac dice que no puede abrir `JUGAR.command`.** Ve a Ajustes del Sistema, «Privacidad y seguridad», y abajo pulsa «Abrir igualmente».
- **Dice que falta la carpeta `emulador/`.** Pasa si has bajado el proyecto de nuevo. Abre el Terminal en esta carpeta y escribe
  `brew install cc65 node` y después `tools/setup.sh`. Solo hay que hacerlo una vez, y ahí sí hace falta internet.
- **Va algo más deprisa que en el Apple de verdad**, y algún instante a tirones. Es normal: el emulador imita al modelo americano (60 imágenes por
  segundo) y el juego está ajustado al europeo (50).

Para terminar, cierra la ventana de texto.

## Llevarlo al Apple IIe

Necesitas un Apple IIe **Enhanced** (al encenderlo pone `Apple //e`; si pone `Apple ][`, no lo es) con **128 KB** de memoria. La pantalla puede ser
monocroma: el juego está dibujado para ella. Hay dos caminos.

### Con la tarjeta A2Pico

1. Con el Apple apagado, comprueba que la tarjeta está en la **ranura 7**.
2. Copia `web/lija.po` en la tarjeta de memoria o en el lápiz USB que use tu A2Pico.
3. Elígelo como unidad 1. Se puede hacer desde el Apple (pulsa `C` durante la cuenta atrás que sale al arrancar) o escribiendo en el archivo
   `A2retroNET.txt` de la tarjeta:

   ```
   [drives]
   1=lija.po
   ```
4. Enciende el Apple.

### Con un disquete de verdad, grabado por el cable de sonido

No hace falta ningún aparato especial: el Mac toca un sonido y el Apple, con su disquetera, lo escribe en el disquete. Dura unos cuatro minutos.

**Necesitas** un cable con clavija de auriculares (3,5 mm) en las dos puntas y un disquete de 5,25" de doble densidad, sin la muesca tapada.
**Todo lo que hubiera en el disquete se borra.**

1. Conecta la salida de auriculares del Mac con la **entrada de cassette** del Apple IIe, detrás. Tiene que ser por cable: por Bluetooth no funciona.
2. Pon el volumen del Mac **al máximo** y activa «No molestar»: el ruido de un aviso estropea la grabación.
3. Enciende el Apple. La disquetera se pondrá a girar: pulsa `CTRL` y `RESET` a la vez. Sale el signo `]`.
4. Mete el disquete en la **unidad 1** y cierra la puerta.
5. Con `CAPS LOCK` bajado, escribe `LOAD` y pulsa `RETURN`. El cursor desaparece: está escuchando.
6. Abre `web/lija-grabar-disquete.wav` en el Mac y dale a reproducir. No toques nada más.

| Qué va saliendo en el Apple | Qué hace |
|---|---|
| `LOADING INSTA-DISK` (a los 15 segundos) | carga el programa que graba |
| `FORMATTING DISK` | prepara el disquete |
| `LOADING DATA`, `INFLATING DATA`, `WRITING DATA` | trae un trozo y lo escribe. Se repite cinco veces |
| `DONE. PRESS [RETURN] TO REBOOT.` | ha terminado, unos segundos después de acabar el sonido. Pulsa `RETURN` y a jugar |

A partir de ahí, para jugar basta con meter el disquete y encender. Si también tienes la A2Pico puesta, arrancará ella: pulsa `CTRL`+`RESET` y escribe
`PR#6` para arrancar el disquete.

**Si algo falla**, apaga el Apple, vuelve a encenderlo y repite desde el paso 3. No basta con `CTRL`+`RESET` y otro `LOAD`: el programa que graba se
queda a medias en la memoria.

| Qué ves | Qué hacer |
|---|---|
| No pasa nada 30 segundos después de darle a reproducir | El sonido no llega: sube el volumen, mira el cable y prueba la otra toma de cassette |
| `ERR` o `ERROR` | Se ha estropeado un trozo: algún aviso, el volumen o un ecualizador. Quítalo y repite |
| `DISK ERROR` | No hay disquete, la puerta está abierta, está protegido contra escritura o está gastado. Prueba con otro |

## Controles

Funcionan a la vez la palanca (joystick de dos botones) y el teclado. La palanca, enchufada **antes** de encender.

| | Palanca | Teclado del Apple IIe | Teclado del Mac |
|---|---|---|---|
| Dirección | palanca | flechas | flechas |
| **Salto** | botón 0 | **Manzana abierta** (a la izquierda del espacio), o `ESPACIO`, o `Z` | `ESPACIO`, `Z` u `Option` izquierda |
| **Truco** | botón 1 | **Manzana cerrada** (a la derecha), o `X` | `X` u `Option` derecha |
| Pausa | los dos botones apretados segundo y medio, en el suelo | `ESC` | `ESC` |
| Quitar o poner la música | | `M` | `M` |

**Con las flechas del Apple IIe, las teclas Manzana responden mejor como botones.** Ese teclado solo sabe decir cuál ha sido la última tecla. Con una
flecha apretada, `ESPACIO` y `X` funcionan como un toque: no se puede medir el salto ni mantener un agarre. Las teclas Manzana van por otro lado y
no tienen ese problema. En el Mac también vale un mando USB.

Todo esto está también dentro del juego, en la opción **MANDOS** del menú.

En los menús: dirección para elegir, **salto** o `RETURN` para aceptar, **truco** o `ESC` para volver.

### Qué hace cada cosa

| | En el suelo | En el aire | Sobre un borde o barandilla |
|---|---|---|---|
| Izquierda / derecha | coger impulso, frenar, dar la vuelta | girar el cuerpo | mantener el equilibrio |
| Salto | mantener = agacharse; soltar = saltar. Cuanto más agachado, más alto | mantener al caer sobre un borde = deslizarse por él | soltar = saltar de él |
| Truco | con algo de velocidad, manual (rodar sobre dos ruedas): solo o con arriba, de cola; con abajo, de morro. Izquierda y derecha equilibran | un toque = la tabla gira; mantener = agarrarla. Suéltala antes de caer | cambiar de postura |

## Trucos

En el aire, según hacia dónde apuntes al pulsar **truco**. «Adelante» es hacia donde vas.

| Dirección | Un toque | Mantener | Al caer en un borde |
|---|---|---|---|
| nada | KICKFLIP | INDY | 50-50 |
| adelante | HEELFLIP | NOSEGRAB | NOSEGRIND |
| atrás | POP SHOVIT | TAILGRAB | 5-0 |
| arriba | IMPOSSIBLE | METODO | BOARDSLIDE |
| abajo | 360 FLIP | MELON | BOARDSLIDE |

**El combo.** Lo que enlazas sin volver a rodar tranquilo se suma, y el total se multiplica por el número de trucos. Se cobra al rodar un momento; si te
caes, se pierde. Por eso lo bueno es encadenar: salto con truco, borde, salto, manual, salto...

- El **manual** entre dos trucos evita que el combo se corte.
- Cada media vuelta en el aire suma uno al multiplicador. Cae más o menos recto: a medio girar te vas al suelo.
- Repetir el mismo truco vale cada vez menos, y dentro de un combo solo suma dos veces al multiplicador.
- También puntúan el **ollie**, cruzar un hueco (AL OTRO LADO) y enderezarte cuando casi te caes (POR LOS PELOS).
- La barra **ESPECIAL** crece al cobrar combos. Cuando está llena, **arriba + truco** en el aire hace el truco propio de tu patinador, el que más puntúa.
- Caer con la tabla aún girando, o sin soltarla, es una caída. En los saltos cortos, trucos cortos.

## Patinadores

| | Quién es | Se le da bien | Su especial |
|---|---|---|---|
| **La Chispa** | electricista | girar | CORTOCIRCUITO |
| **Tocho** | panadero | la velocidad | HORNADA |
| **Niebla** | nadie le ha visto la cara | el equilibrio | DESVANECE |
| **Don Paco** | jubilado, con bastón | saltar | LA SIESTA |

## Modos

- **BARRIO**: la aventura. Seis parques, partidas de dos minutos. Con tres objetivos cumplidos en un parque se abre el siguiente; no hace falta que sea
  en la misma partida.
- **LIBRE**: sin reloj ni objetivos, para practicar.
- **PIQUE**: dos jugadores se turnan, veinte segundos cada uno. Quien no supere el combo del otro se lleva una letra. El primero que junta las
  cuatro de L-I-J-A pierde.
- **MANDOS**: qué hace cada botón y qué trucos hay.
- **CLAVE**: para seguir otro día. El juego no guarda nada en el disco: en la pantalla de los parques sale una clave de ocho letras. Apúntala y escríbela aquí.

## Objetivos

Cada parque tiene cinco. Las cinco casillas de arriba a la derecha dicen cómo vas, en este orden:

1. **Puntos**: llegar a la cifra que sale arriba, donde pone META.
2. **Puntos de locos**: otra bastante más alta.
3. **Las cinco chapas** repartidas por el parque. Unas están a ras de suelo y otras en alto: a esas hay que ir desde un borde o una rampa.
4. **Romper cinco cosas**: televisores, cajas de fruta, patos de goma, antenas, tornos o torres de latas. Basta con pasar por encima.
5. **El gato**: en cada parque hay uno en un sitio difícil. Salúdalo tocándolo.

Cada objetivo da un **punto de mejora** para velocidad, salto, equilibrio o giro. Se reparten en la pantalla «¿QUIÉN BAJA?»: abajo hasta el renglón,
derecha para poner e izquierda para quitar. En la verbena, además, hay que ganar al jurado: 40.000 puntos.

Los parques: El Solar, El Mercado, El Balneario, Las Azoteas (ojo con los huecos entre edificios), El Metro y La Verbena.

## Qué hay en la carpeta `web/`

| Archivo | Para qué |
|---|---|
| `lija.po` | el disco, para la A2Pico |
| `lija.dsk` | el mismo disco, para emuladores y programas de copia |
| `lija-grabar-disquete.wav` | el sonido que graba el disquete |

## Para quien toque el código

```sh
tools/setup.sh                              # una vez por copia (con «basico», sin el emulador del navegador)
/tmp/a2venv/bin/python tools/construye.py   # compila el juego en build/lija.po
tools/entrega.py                            # compila, prueba y rehace todo lo de web/ (--rapido: sin los márgenes del audio)
```

`tools/entrega.py` solo cambia `web/` si pasan todas las pruebas: arranque por disquete y por tarjeta con la memoria de ocho maneras
(`tools/prueba_arranque.py`) y grabación completa del disquete desde el audio, comparado sector a sector (`tools/cinta/prueba.py`). El juego se prueba con
`tools/prueba_fisica.py`, `prueba_objetos.py`, `prueba_sonido.py`, `prueba_interfaz.py` y `mide.py` (ciclos por fotograma). El diseño está en
[docs/DISENO.md](docs/DISENO.md) y el mapa del programa en [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md).

El emulador del navegador es [Apple2TS](https://github.com/ct6502/apple2ts), de Chris Torrence y colaboradores (licencia MIT). El audio se hace con
[c2t](https://github.com/datajerk/c2t).

**Por comprobar en la máquina real:** todo está probado en un emulador que imita la ROM, la entrada de cassette y la disquetera, pero la grabación del
disquete y el arranque con la A2Pico aún no se han probado en un Apple IIe de verdad.
