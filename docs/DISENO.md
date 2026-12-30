# LEMONGRIND — diseño del juego

Juego de skate **original** para Apple IIe Enhanced de 128 KB, pantalla monocroma, 65C02 a 1 MHz. Del género toma lo que es de todos (ollies, grinds,
manuales, combos que multiplican, objetivos contrarreloj). Nombre, dibujos, música, textos y objetivos son propios. **Prohibido** usar nombres,
logotipos, parques, músicas u objetivos con sello de otros juegos o marcas (nada de recoger las letras de
S-K-A-T-E, ni cintas de vídeo secretas, ni escudos, marcas de cerveza o emblemas oficiales reales).

**El nombre**: LEMONGRIND = Lemonglade (donde trabajan los tres) + *grind*, que es deslizarse por un bordillo, moler café y currar.

**Tony Jauks** es una parodia cariñosa que pidió el autor: caricatura, nunca burla, y sin nada sacado de los juegos del aludido.

**Historia**: tres programadores web de **Lemonglade** cierran el portátil y se bajan a patinar por **Marín y Pontevedra**, de Mollabao a las fiestas de la
Peregrina, con la Policía Local («LA LOCAL») detrás. Tono: colegas, humor seco, castellano de la calle con algún guiño gallego. Se ríe **con** ellos.
La patrulla es genérica: nunca una persona ni un cargo real.

## Los patinadores (los tres primeros, personas reales: el autor y sus amigos)
`quien`: 0 ODÍN, 1 IAGO, 2 G.RICH, 3 TONY JAUKS. Retratos en `tools/retratos/*.png` (84x96, hechos a partir de las imágenes del autor: **no se redibujan**).

| Clave | Nombre | Quién es | Fuerte en | Habilidad (siempre activa) | Especial |
|---|---|---|---|---|---|
| ODIN | ODÍN DEL RÍO (corto: ODÍN) | programador web; de Marín, vive en Dubái. Le pierden el sol, la cerveza, los pechos y hacer el gamberro | EQUILIBRIO: patina con una cerveza en la mano y no derrama ni gota | **GAMBERRO**: cada cosa que rompe le da 500 puntos y sube el especial | SOL Y CAÑA: se tumba en la tabla a tomar el sol con gafas y cerveza |
| IAGO | IAGO LASTRA (corto: IAGO) | programador web; de Pontevedra. Cerveza, política y liberalismo. Salta a la mínima | SALTO: salta a la mínima | **RECURRE LA MULTA**: la primera de cada partida no le quita puntos ni lo tira | MANO INVISIBLE: suelta la tabla y una mano a trazos se la sostiene |
| GRICH | G.RICH | programador web y DJ; de Marín. Loco de la música y del café de especialidad; habla a voces | VELOCIDAD: va de café hasta arriba | **PEGA UN GRITO**: cuando la patrulla se le acerca, chilla y la deja clavada unos segundos (se recarga) | SCRATCH: hace girar la tabla como un vinilo |
| JAUKS | TONY JAUKS (corto: TONY JAUKS) | el fichaje: vino de California a un campeonato en Marín y se quedó por el pulpo. Todo el mundo le dice que se parece a alguien | GIRO: ha dado más vueltas que nadie | **¿ERES TÚ?**: la patrulla duda si es él y lo deja antes (la persecución dura la mitad) | 900 Y PICO: dos vueltas y media como una peonza |

En la tabla: Odín, pelo rizado corto, barba y chaleco a cuadros sobre camiseta; Iago, pelo liso con raya, barba, sudadera con capucha y chaleco a cuadros;
G.RICH, **gorra negra del revés** (visera por detrás), barba, pendiente, cadena y camiseta clara; Tony Jauks, alto y desgarbado, sin barba, casco de rampa, coderas y rodilleras.

## Sitios (6, reales; `parque` 0-5)
| | Archivo | Sitio | Ambiente | Romper 5 | Gato |
|---|---|---|---|---|---|
| 0 | `mollabao.py` | **MOLLABAO** (Pontevedra): el mítico skatepark debajo del puente de la autopista | noche, focos, pilares pintados. Fácil; enseña | LITRONAS | LIMÓN |
| 1 | `puerto.py` | **EL PUERTO** (Marín): lonja, grúas, contenedores, pesqueros | amanece, cielo claro | CAJAS DE PESCADO | SARDINA (gata) |
| 2 | `portocelo.py` | **PORTOCELO** (Marín): la playa y su paseo en la noche de San Xoán | noche, hogueras que se saltan | NEVERAS | MEIGA (gata) |
| 3 | `lerez.py` | **EL LÉREZ** (Pontevedra): del Ponte do Burgo al Ponte dos Tirantes | atardecer claro. Fosos = caer al río | VALLAS DE OBRA | LAMPREA (gata) |
| 4 | `alameda.py` | **LA ALAMEDA** (Marín): la alameda y la puerta de la Escuela Naval | noche, farolas | PAPELERAS | GRUMETE |
| 5 | `peregrina.py` | **LA PEREGRINA** (Pontevedra): la plaza en fiestas, de la Ferrería a la iglesia | noche, feria y fuegos. Final | TORRES DE LATAS | RAVACHOL |

## Una partida: 2 minutos
Objetivos de cada sitio (5): PUNTOS (cifra), PUNTOS DE LOCOS (cifra alta), **5 CHAPAS** (de botella) repartidas, **ROMPER 5** cosas propias del sitio, **EL
GATO** (uno distinto, escondido en un sitio difícil: tocarlo). Con 3 objetivos cumplidos (acumulados entre partidas) se abre el siguiente. En la Peregrina,
además, ganar a la puntuación del jurado. Cada objetivo da 1 punto de mejora: VELOCIDAD, SALTO, EQUILIBRIO, GIRO.
Modos: BARRIO (carrera), LIBRE (sin tiempo) y PIQUE (2 jugadores por turnos de 20 s: quien no supere el combo del otro se lleva una letra de L-E-M-O-N).
Progreso por CLAVE de 8 letras (sin escribir en el disco).

## La patrulla (solo en BARRIO)
A los ~25 s sale por el borde de la pantalla, por detrás, un agente de LA LOCAL corriendo (aviso y sirena). Corre algo menos que un patinador lanzado: quien
rueda, escapa; quien se para o se cae, no. No sabe subir paredes ni cruzar fosos, y no alcanza a quien va por un raíl.
- **Te pilla** (te toca en el suelo): caída corta, MULTA de 1.000 puntos (nunca por debajo de 0; los objetivos conseguidos no se quitan) y se va contento.
- **Le saltas por encima**: truco POR ENCIMA DE LA LEY, que suma en el combo; se queda patidifuso un momento.
- **Aguantas ~12 s o lo dejas muy atrás**: LE DAS ESQUINAZO, +500 puntos y sube el especial. Vuelve a intentarlo al cabo de un rato.
- Odín, cuando rompe cosas, la atrae antes; Iago recurre la primera; G.RICH la para de un grito; a Tony Jauks lo persigue la mitad de tiempo.
- Sube rampas y bordillos de hasta 8 filas. Si vas hacia ella, se planta con la mano en alto: hay que saltarla. Cada cosa que rompe Odín adelanta 4 s su salida. Vuelve a los 30 s de una multa y a los 22 s de un esquinazo.
Tiene que dar vidilla, no fastidiar: nunca sale durante la cuenta atrás, en un foso, ni en los últimos 10 s, y jamás toca al que está en el suelo.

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

## Cifras vigentes (ajustadas con robots; falta verlas con personas)
PUNTOS / LOCOS: Mollabao 5.000/45.000, Puerto 10.000/60.000, Portocelo 15.000/65.000, Lérez 15.000/70.000, Alameda 20.000/90.000, Peregrina 25.000/100.000. Jurado: 40.000.
También puntúan OLLIE (20), AL OTRO LADO por cruzar un foso (200) y POR LOS PELOS por enderezarse (100). El salto vale hasta 2 fotogramas tarde y hasta 6 antes de caer.
