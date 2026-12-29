; ===== PAGINA CERO: quien usa que =====
; $26-$27 $2B $3C-$4F  las pisa la ROM del Disk II y el firmware de bloques al cargar: nada que deba durar
; --- render.s y sprite.s (solo valen dentro de cada rutina)
ra=$00            ; primera fila que redibujar
rb=$01            ; ultima
rt=$02            ; fila en que empieza el mundo en esta columna
xn=$03            ; columna del mundo
rcol=$04          ; columna de pantalla
rp=$05            ; 2: puntero a la instruccion de salida
d0=$07            ; 5 punteros de destino de los sprites (2 cada uno)
d1=$09
d2=$0B
d3=$0D
d4=$0F
stm=$11           ; temporal
srow=$12          ; fila de campo
send=$13          ; indice de origen final
sstr=$14          ; octetos de origen por fila
scol=$15          ; columna de pantalla (con signo)
ssh=$16           ; pagina de la tabla de desplazamiento
sw=$17            ; ancho en octetos
sh=$18            ; alto en filas
sp=$19            ; 2: puntero al sprite
sx=$1B            ; 2: x de pantalla en pixeles (con signo); entrada de sprite
sy=$1D            ; fila de pantalla de los pies, con signo; entrada de sprite
sflip=$1E         ; 0 mira a la derecha, $80 a la izquierda; entrada de sprite
syh=$1F           ; octeto alto (signo) de sy
; --- descompresor (unp.s)
vec=$50           ; 8
; --- nucleo
cam=$58           ; columna del mundo en el borde izquierdo (0..216)
camv=$59          ; velocidad de camara
camt=$5A
page=$5B          ; pagina que se esta DIBUJANDO: 0 = $2000, 1 = $4000
vlast=$5C         ; ultimo $C019 visto
vcnt=$5D          ; campos de TV pasados desde el ultimo cambio de pagina
frame=$5E         ; contador de fotogramas
rnd=$5F           ; 2: azar
p0=$61            ; 2: punteros de uso general
p1=$63            ; 2
p2=$65            ; 2
t0=$67
t1=$68
t2=$69
t3=$6A
t4=$6B
t5=$6C
; --- mando (input.s)
idir=$6D          ; bits: 1 izquierda, 2 derecha, 4 arriba, 8 abajo
ibtn=$6E          ; bits: 1 boton 0 (salto), 2 boton 1 (truco): apretados ahora
ibtp=$6F          ; recien apretados en este fotograma
ibtr=$70          ; recien soltados
ikey=$71          ; tecla nueva (ASCII en mayusculas, 0 = ninguna)
kdir=$72          ; direccion que manda el teclado mientras haya una tecla apretada
ijoy=$74          ; 1 = hay palanca
; --- multiplicacion
ma=$75
mb=$76
pgx=$77           ; $60 si se dibuja en la pagina 2, 0 si en la 1
dslot=$78         ; ranura de arranque: $C6 (Disk II) o $C7 (bloques)
dhalf=$79         ; medio paso del cabezal del Disk II
; --- patinador (skater.s)  $80-$AF
