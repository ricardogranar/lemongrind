# LIJA — diseño del juego

Juego de skate **original** para Apple IIe Enhanced de 128 KB, pantalla monocroma, 65C02 a 1 MHz. Del género toma lo que es de todos
(ollies, grinds, manuals, combos que multiplican, objetivos contrarreloj). Nombre, personajes, parques, dibujos, música, textos y objetivos son
propios. **Prohibido** usar nombres, logotipos, parques, personajes, músicas u objetivos con sello de otros juegos, patinadores reales o marcas
(nada de recoger las letras de S-K-A-T-E ni cintas de vídeo secretas).

Historia: el ayuntamiento de **Puerto Lija** va a cerrar los sitios donde se patina. Cuatro vecinos los recorren de noche, uno a uno, para llegar a
la verbena de San Asfalto y ganarla. Tono: barrio, humor seco, castellano de la calle sin tacos.

## Patinadores (inventados)
| Clave | Nombre | Quién es | Fuerte en | Especial |
|---|---|---|---|---|
| CHISPA | LA CHISPA | electricista, casco y coleta | giros | CORTOCIRCUITO |
| TOCHO | TOCHO | panadero grande, gorro | velocidad | HORNADA |
| NIEBLA | NIEBLA | capucha, nadie le ha visto la cara | equilibrio | DESVANECE |
| PACO | DON PACO | jubilado, boina y bastón | ollie | LA SIESTA |

## Parques (6, de noche salvo el 2 y el 4)
1. **EL SOLAR**: descampado con rampas de tablones, valla, bañera, coche sin ruedas. Fácil; enseña.
2. **EL MERCADO** (amanece, cielo claro): puestos, toldos, cajas de fruta, carretillas.
3. **EL BALNEARIO**: piscinas vacías, trampolín, toboganes, azulejos.
4. **LAS AZOTEAS** (atardecer claro): saltos entre edificios, tendederos, antenas, claraboyas. Caer entre edificios = caída y reaparece.
5. **EL METRO**: andenes, barandillas, tornos, bancos, vías.
6. **LA VERBENA**: escenario, casetas, coches de choque, guirnaldas. Final.

## Una partida: 2 minutos
Objetivos de cada parque (5): PUNTOS (cifra), PUNTOS DE LOCOS (cifra alta), **5 CHAPAS** repartidas, **ROMPER 5** cosas propias del parque, **EL GATO**
(un gato distinto escondido en un sitio difícil: tocarlo). Con 3 objetivos cumplidos (acumulados entre partidas) se abre el siguiente parque.
En la verbena, además, ganar a la puntuación del jurado. Cada objetivo da 1 punto de mejora: VELOCIDAD, SALTO, EQUILIBRIO, GIRO.
Modos: BARRIO (carrera), LIBRE (sin tiempo) y PIQUE (2 jugadores por turnos de 20 s: quien no supere el combo del otro se lleva una letra de L-I-J-A).
Progreso por CLAVE de 8 letras (sin escribir en el disco).

## Mando (palanca de 2 botones o teclado)
| | Suelo | Aire | Rail |
|---|---|---|---|
| Palanca izq./der. | impulso, frenar y girar | girar el cuerpo (180 por ~8 fotogramas) | equilibrio |
| Botón 0 (ESPACIO, Z) | mantener = agacharse, soltar = ollie | mantener al caer sobre un borde = grindar | soltar = saltar del rail |
| Botón 1 (X) | manual (arriba: de cola; abajo: de morro), izq./der. equilibran | con dirección = truco: toque = flip, mantener = agarre | cambiar de grind |

## Combo
Puntos base x número de trucos. Se cobra al rodar 10 fotogramas sin manual. Repetir un truco en la misma partida vale 100/75/50/25/10 %. Giros: 180 = +1
al multiplicador y puntos; se aterriza con margen generoso (skater.s y trucos.s, `land`), si no, caída. Dentro de un combo, un mismo truco solo suma dos veces al multiplicador. Aterrizar con un flip a medias o un agarre sin soltar = caída. Medidor
ESPECIAL: sube al cobrar, baja solo, se vacía al caer; lleno, ARRIBA+botón 1 en el aire = truco especial del patinador.
Lo que manda es que sea **divertido y generoso**: caída corta (menos de 1,5 s), nada de esperas, siempre algo que enlazar delante.

## Cifras vigentes (29-12-2026, ajustadas con robots; falta verlas con personas)
PUNTOS / LOCOS: solar 5.000/45.000, mercado 10.000/60.000, balneario 15.000/75.000, azoteas 15.000/70.000, metro 20.000/90.000, verbena 25.000/120.000. Jurado: 40.000.
También puntúan OLLIE (20), AL OTRO LADO por cruzar un foso (200) y POR LOS PELOS por enderezarse (100). El salto vale hasta 2 fotogramas tarde y hasta 6 antes de caer.
