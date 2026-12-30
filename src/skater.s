; ===== PATINADOR: fisica y camara =====
; Posicion: px (16.8 puntos de mundo), py (fila de campo + 64, 8.8, hacia abajo). Velocidades 8.8 puntos por fotograma, con signo.
; Suelo: gh (altura de cada celda de 4 puntos) y sl (pendiente en pasos de 5 grados; positiva = sube a la derecha; 127 = muro).
; Un muro es un escalon vertical entre gh[c] y gh[c+1]: cierra el paso solo si los pies van mas de 6 filas por debajo de su parte alta.
gh=$1A00          ; 448
sl=$1BC0          ; 448
LVO=$1D80         ; objetos: cabecera de 8, railes de 8 octetos (x0,x1,y0,y1,clase,pendiente), objetos de 6 desde +328
RAILS=LVO+8
OBJS=LVO+328
S_ROLL=0
S_AIR=1
S_GRIND=2
S_BAIL=3
MURO=127
FOSO=206          ; suelo en la fila 142 o mas abajo = foso: caida y reaparece
GRAV=$00D0        ; caida por fotograma
XMIN=8
XMAX=1783
EV_TIERRA=1       ; lo que ha pasado en este fotograma (lo lee y borra `trucos`)
EV_RAIL=2
.segment "ZEROPAGE"
pxf: .res 1
pxl: .res 1
pxh: .res 1
pyf: .res 1
pyl: .res 1
vsl: .res 1       ; velocidad a lo largo del suelo o del rail
vsh: .res 1
vxl: .res 1
vxh: .res 1
vyl: .res 1
vyh: .res 1
st: .res 1        ; estado S_xxx
face: .res 1      ; sentido de la marcha: 0 derecha, $80 izquierda
ang: .res 1       ; pendiente bajo los pies
crch: .res 1      ; fotogramas agachado (0-10)
vert: .res 1      ; 1 = salto vertical desde un cuarto de tubo
yg: .res 1        ; suelo bajo px (con +64)
stt: .res 1       ; fotogramas en el estado
taire: .res 1     ; los que duro el ultimo vuelo
rlp: .res 2       ; rail en uso
vabs: .res 1      ; rapidez en el suelo, en 1/16 de punto por fotograma
blq: .res 1       ; direcciones que no cuentan hasta que se suelten: tras chocar contra un muro
blt: .res 1       ; fotogramas que faltan para que vuelvan a contar solas (0 = no vuelven)
blg: .res 1       ; lo mismo para girar y equilibrarse: las que ya venian apretadas
anga: .res 1      ; pendiente anterior y nueva vistas en el sentido de la marcha
angn: .res 1
aux: .res 1
emp: .res 1       ; fase del empujon (0 = no empuja)
piv: .res 1       ; fotogramas de media vuelta en el suelo
parp: .res 1      ; parpadeo al reaparecer
jbuf: .res 1      ; salto pedido justo antes de tocar suelo
ev: .res 1
man: .res 1       ; manual: 0 no, 1 de cola, 2 de morro
rotl: .res 1      ; giro en el aire: 256 = media vuelta, con signo
roth: .res 1
fase: .res 1      ; fase del truco F_xxx (trucos.s)
enf: .res 1       ; 1 = ha caido en un foso
vue: .res 1       ; bits de este vuelo: 1 empezo con un ollie, $80 ha pasado por encima de un foso
.segment "BSS"
camf: .res 1      ; $80 = la camara va media columna mas alla de cam
opx: .res 2
seg1: .res 2      ; ultimos sitios seguros (el segundo, mas viejo)
seg2: .res 2
vcru: .res 1      ; velocidad de crucero y tope, en 1/16
vtop: .res 1
salto: .res 2     ; impulso del ollie
girv: .res 1      ; giro por fotograma (256 = 180 grados)
eqk: .res 1       ; lo que cuesta mantener el equilibrio

.segment "CODE"
; A*X -> A alto, ma bajo. Sin signo
mul: sta ma
 stx mb
 lda #0
 ldx #8
 lsr ma
@l: bcc :+
 clc
 adc mb
: ror
 ror ma
 dex
 bne @l
 rts
; v (t0 bajo, t1 alto, con signo) * A/256 -> t0,t1
mulv: sta t2
 lda t1
 sta t3
 bpl :+
 jsr neg01
: lda t0
 ldx t2
 jsr mul
 sta t0
 lda t1
 beq :+
 ldx t2
 jsr mul
 sta t1
 lda ma
 clc
 adc t0
 sta t0
 bcc :+
 inc t1
: lda t3
 bpl mvx
neg01: sec
 lda #0
 sbc t0
 sta t0
 lda #0
 sbc t1
 sta t1
mvx: rts
cost: .byte 255,255,252,247,241,232,222,210,196,181,165,147,128,108,88,66,44,22,0
sint: .byte 0,22,44,66,88,108,128,147,165,181,196,210,222,232,241,247,252,255,255
; palabra X (pagina cero) += A con signo
adds: cmp #$80
 bcs @n
 adc 0,x
 sta 0,x
 bcc @x
 inc 1,x
@x: rts
@n: clc
 adc 0,x
 sta 0,x
 bcs @x
 dec 1,x
 rts
; A = angulo -> A segun el sentido de vs (positivo = cuesta arriba)
rel: bit vsh
 bpl negx
nega: eor #$FF
 inc
negx: rts
absa: cmp #$80
 bcs nega
 rts

; p0 = gh+px/4, p1 = sl+px/4. En celda2, A = x bajo y t1 = x alto
celda: lda pxh
 sta t1
 lda pxl
celda2: lsr t1
 ror
 lsr t1
 ror
 sta p0
 clc
 adc #<sl
 sta p1
 lda t1
 adc #>sl
 sta p1+1
 lda t1
 adc #>gh          ; C=0
 sta p0+1
 rts
; suelo en px -> yg, ang. Sobre un muro: el lado de abajo, llano
ground: jsr celda
 ldy #1
 lda (p1)
 sta ang
 cmp #MURO
 beq @muro
 lda (p0)
 sta yg
 lda ang
 beq @x            ; llano
 lda (p0),y
 sec
 sbc yg
 sta t4
 lda pxf           ; interpolar: fraccion de celda en 8 bits
 sta t2
 lda pxl
 lsr
 ror t2
 lsr
 ror t2
 lda t2
 ldx t4
 bmi @neg
 jsr mul
 clc
 adc yg
 sta yg
@x: rts
@neg: pha
 txa
 jsr nega
 tax
 pla
 jsr mul
 sta t2
 lda yg
 sec
 sbc t2
 sta yg
 rts
@muro: stz ang
 lda (p0)
 cmp (p0),y
 bcs :+
 lda (p0),y
: sta yg
 rts

; ---- principio de turno: en la salida del nivel, parado, y con las mejoras puestas
sk_init: ldx #vue-pxf
: stz pxf,x
 dex
 bpl :-
 lda LVO+2
 sta pxl
 sta seg1
 sta seg2
 lda LVO+3
 sta pxh
 sta seg1+1
 sta seg2+1
 lda LVO+4
 dec
 and #$80          ; sentido: 1 derecha, -1 (o 0) izquierda
 sta face
 jsr param
 jsr alisa
 jsr ground
 lda yg
 sta pyl
; camara: de golpe donde le toca (entre partidas; luego hay que pintarlo todo)
cam_ini: stz camf
 stz camv
 stz cam
: jsr screenx      ; una columna mas hasta tener al patinador en su sitio
 lda sx+1
 bne :+
 ldx face
 lda #CAMD
 cpx #0
 beq @c
 lda #CAMI
@c: cmp sx
 bcs @x
: lda cam
 cmp #216
 bcs @x
 inc cam
 bra :--
@x: rts
; mejora X (0-10, y 3 mas en la que destaca cada uno) -> A
mejo: lda mejoras,x
 cmp #11
 bcc :+
 lda #10
: ldy quien
 pha
 txa
 cmp fuerte,y
 bne :+
 pla
 adc #2            ; C=1
 rts
: pla
 rts
fuerte: .byte 2,1,0,3       ; Odin, equilibrio; Iago, salto; G.RICH, velocidad; Jauks, giro
param: ldx #0      ; velocidad
 jsr mejo
 sta t0
 asl
 adc t0
 adc #72
 sta vcru
 adc #44
 sta vtop
 ldx #1            ; salto
 jsr mejo
 ldx #38
 jsr mul
 tay
 lda ma
 clc
 adc #0
 sta salto
 tya
 adc #6
 sta salto+1
 ldx #2            ; equilibrio
 jsr mejo
 asl
 eor #$FF
 clc
 adc #37
 sta eqk
 ldx #3            ; giro: 180 en 8 fotogramas sin mejoras, en 5 con diez
 jsr mejo
 sta t0
 asl
 adc t0
 adc #32
 sta girv
 rts
; Prepara el nivel (vale repetirlo): una celda que se levanta de golpe (mas de 7 filas y 45 grados mas que la de antes) es un muro para el que sube
alisa: ldx #0      ; primero las que suben a la derecha, de izquierda a derecha; luego las otras, al reves: asi se encadenan
 stz p0
 lda #>gh
 sta p0+1
 lda #<sl
 sta p1
 lda #>sl
 sta p1+1
@a: ldy #1
 lda (p1),y
 bmi @as
 cmp #9
 bcc @as
 lda (p1)
 cmp #MURO
 beq @a1
 lda (p1),y
 sbc (p1)          ; C=1 o 0: da igual un paso de 5 grados
 bmi @as
 cmp #9
 bcc @as
@a1: lda (p0),y
 iny
 jsr @alto
 bcc @as
 lda #MURO
 dey
 sta (p1),y
@as: inc p0
 bne :+
 inc p0+1
: inc p1
 bne :+
 inc p1+1
: lda p1
 cmp #<(sl+446)
 bne @a
 lda p1+1
 cmp #>(sl+446)
 bne @a
@b: lda (p1)
 bpl @bs
 cmp #<-8
 bcs @bs
 ldy #1
 lda (p1),y
 cmp #MURO
 beq @b1
 sec
 sbc (p1)
 bmi @bs
 cmp #9
 bcc @bs
@b1: lda (p0),y
 dey
 jsr @alto
 bcc @bs
 lda #MURO
 sta (p1)
@bs: lda p0
 bne :+
 dec p0+1
: dec p0
 lda p1
 bne :+
 dec p1+1
: dec p1
 lda p1
 cmp #<(sl-1)
 bne @b
 lda p1+1
 cmp #>(sl-1)
 bne @b
 ldx #3            ; un muro de varias celdas se queda en un solo escalon, sin repisas a media altura
@v: lda #<gh
 sta p0
 lda #>gh
 sta p0+1
 lda #<sl
 sta p1
 lda #>sl
 sta p1+1
@c: ldy #1
 lda (p1)
 cmp #MURO
 bne @cs
 cmp (p1),y
 bne @cs
 iny
 lda (p0),y
 dey
 cmp (p0)          ; C=1: la de la derecha es la de abajo
 bcs :+
 cmp (p0),y        ; A = la mas alta de las dos
 lda (p0)
 bra @cm
: lda (p0)
 cmp (p0),y
 iny
 lda (p0),y
 dey
@cm: bcs @cs       ; pico: se queda
 sta (p0),y
@cs: inc p0
 bne :+
 inc p0+1
: inc p1
 bne :+
 inc p1+1
: lda p1
 cmp #<(sl+446)
 bne @c
 lda p1+1
 cmp #>(sl+446)
 bne @c
 dex
 bne @v
 rts
@alto: sec
 sbc (p0),y
 bcc :+
 cmp #8
: rts

; ---- cada fotograma
skater: inc stt
 bne :+
 dec stt
: lda idir
 and blq
 ldx blt
 beq :+
 dec blt
 bne :+
 lda #0
: sta blq
 lda idir
 and blg
 sta blg
 lda st
 asl
 tax
 jmp (stv,x)
stv: .word s_roll,s_air,s_grind,s_bail
setst: sta st
 stz stt
 rts

; vabs = |vs| en 1/16 de punto
rapidez: lda vsl
 sta t0
 lda vsh
 sta t1
 bpl :+
 jsr neg01
: lda t0
 asl
 rol t1
 asl
 rol t1
 asl
 rol t1
 asl
 rol t1
 lda t1
 sta vabs
 rts
; |vs| -= A, sin pasar de cero
frena: sta t0
 lda vsh
 bmi @n
 lda vsl
 sec
 sbc t0
 sta vsl
 bcs @x
 dec vsh
 bpl @x
@z: stz vsl
 stz vsh
@x: rts
@n: lda vsl
 clc
 adc t0
 sta vsl
 bcc @x
 inc vsh
 beq @z
 rts
; vs += A hacia donde mira
acel: ldx #vsl
 bit face
 bpl :+
 jsr nega
: jmp adds

; ---- rodando
s_roll: jsr ground
 jsr rapidez
 lda ang           ; la cuesta: hacia abajo tira mas de lo que frena hacia arriba, y asi se coge carrerilla en los tubos
 beq @llano
 jsr absa
 tax
 lda sint,x
 lsr
 sta t0
 lda ang
 eor vsh
 bmi @baja
 lsr t0            ; sube: sen*0,25
 bra @cu
@baja: lda t0      ; baja: sen*0,44
 lsr
 lsr
 lsr
 eor #$FF
 sec
 adc t0
 sta t0
@cu: ldx #vsl
 lda t0
 bit ang
 bmi :+
 jsr nega
: jsr adds
@llano: lda vabs
 cmp vtop
 bcc :+
 lda #40
 jsr frena
: lda man
 bne @manual
 lda ang
 jsr absa
 cmp #7
 bcs @nada         ; en cuestas fuertes no se empuja
 lda blq
 trb idir          ; (idir se rehace en cada fotograma)
 lda idir
 lsr
 bcc :+
 lsr
 bcs @nada         ; las dos a la vez
 lda #$80
 bra @pide
: lsr
 bcc @nada
 lda #0
@pide: sta t5      ; sentido pedido
 lda vabs
 cmp #10
 bcc @gira
 lda vsh
 eor t5
 bmi @fre
@gira: lda t5
 cmp face
 beq @emp
 sta face
 lda #5
 sta piv
@emp: lda emp
 bne @cic
 lda vabs          ; a velocidad de crucero solo empuja de vez en cuando
 clc
 adc #9
 cmp vcru
 bcs @roce
@cic: inc emp
 lda emp
 cmp #14
 bcc :+
 stz emp
: ldx vabs
 cpx vcru
 bcs @roce
 ldx #14
 cmp #3
 bcc :+
 cmp #9
 bcs :+
 ldx #92
: txa
 jsr acel
 bra @salto
@fre: stz emp
 lda #128
 jsr frena
 bra @salto
@manual: lda #3
 jsr frena
 bra @salto
@nada: stz emp
 lda idir
 and #8
 beq @solo
 lda ibtn
 bne @solo
 lda #80           ; abajo: frena hasta pararse
 jsr frena
 bra @salto
@solo: lda vabs    ; sin mando sigue a su aire
 cmp #16
 bcc @roce
 cmp #44
 bcs @roce
 lda #14
 jsr acel
@roce: lda ang
 bne @salto
 lda vabs
 cmp #48
 bcc @salto
 lda #5
 jsr frena
@salto: lda vabs   ; mira hacia donde va
 cmp #12
 bcc :+
 lda vsh
 eor face
 bpl :+
 lda vsh
 and #$80
 sta face
 lda #5
 sta piv
 lda ang           ; ha vuelto a caer por el tubo: tampoco cuenta lo que apretaba para subir
 jsr absa
 cmp #7
 bcc :+
 jsr bloquea
: lda ibtn
 lsr
 bcc :+
 lda crch
 cmp #10
 bcs :+
 inc crch
: lda ibtr
 lsr
 bcs @oll
 lda jbuf
 bne @oll
 lda ibtn          ; ni apretado ni recien soltado (se solto en la pausa): de pie
 lsr
 bcs @mueve
 stz crch
 bra @mueve
@oll: jmp ollie
@mueve: jsr vecs
 jsr muros
 bcc :+
 rts
: lda ang
 jsr rel
 sta anga
 jsr movex
 jsr ground
 lda ang
 jsr rel
 sta angn
 ; ¿se acaba la subida?
 lda anga
 bmi @pisa
 sec
 sbc angn
 bmi @pisa
 cmp #3
 bcc @pisa
 lda anga
 cmp #11
 bcc @rampa
 lda vyh           ; labio de un cuarto de tubo
 bpl @pisa
 cmp #<-1
 beq @pisa         ; casi sin velocidad: se sube a la plataforma
 lda idir
 and #4
 bne @plat
 jmp tubo
@plat: ldx #0      ; con ARRIBA sale hacia la plataforma
 lda #2
 bit vsh
 bpl :+
 lda #<-2
: stx vxl
 sta vxh
 stz vert
 jmp despega
@rampa: cmp #3
 bcc @pisa
 lda vyh
 bpl @pisa
 cmp #<-3
 bcc vuela
@pisa: sec
 lda yg
 sbc pyl
 bcc @pega
 beq @pega
 tax
 lda angn          ; de la plataforma al tubo: se deja caer pegado a la curva
 bpl :+
 cmp #<-8
 bcc @pega
: lda #4
 bit vyh
 bmi :+
 lda #8
: sta t0
 cpx t0
 bcs vuela
@pega: lda yg
 sta pyl
 stz pyf
 lda ang
 bne @x
 sec               ; sitio seguro: cada 64 puntos de suelo llano
 lda pxl
 sbc seg1
 tax
 lda pxh
 sbc seg1+1
 beq :+
 inc
 bne @lejos
 cpx #<-64
 bcs @x
 bra @seg
: cpx #64
 bcs @seg
@x: rts
@lejos: jsr @seg   ; viene volando de muy atras: los dos aqui
@seg: jsr celda    ; al lado de un foso no es seguro: a menos de 64 puntos no hay sitio para volver a coger carrerilla
 sec
 lda p0
 sbc #16
 sta p0
 bcs :+
 dec p0+1
: ldy #32
: lda (p0),y
 cmp #FOSO
 bcs @x
 tya
 sbc #7            ; C=0: 8
 tay
 bpl :-
 lda seg1
 sta seg2
 lda seg1+1
 sta seg2+1
 lda pxl
 sta seg1
 lda pxh
 sta seg1+1
 rts

; se va el suelo: a volar con la velocidad que lleva, y la mitad mas si salia de una rampa
vuela: stz vert
 lda vyh
 bpl despega
 cmp #$80
 ror
 pha
 lda vyl
 ror
 clc
 adc vyl
 sta vyl
 pla
 adc vyh
 sta vyh
despega: lda idir
 and #3
 sta blg           ; las direcciones que ya venian apretadas no hacen girar
 stz rotl
 stz roth
 stz fase
 stz man
 stz equi
 stz jbuf
 stz emp
 stz vue
 lda #S_AIR
 jmp setst
; sale por el labio: sube recto, justo sobre la parte mas empinada, y vuelve a caer en ella
tubo: lda vsh
 asl
 lda #<-2
 bcc :+
 lda #2
: sta anga
 lda #7
 sta aux
@b: lda anga
 ldx #pxl
 jsr adds
 jsr ground
 lda ang
 jsr absa
 cmp #11
 bcs @ok
 dec aux
 bne @b
 bra vuela
@ok: lda pyl
 clc
 adc vyh
 sta pyl
 stz vxl
 stz vxh
 lda #1
 sta vert
 jsr bloquea       ; la direccion que traia no cuenta a la vuelta, hasta que se suelte
 lda #SFX_OLLIE
 jsr snd
 bra despega

; Mira si vx lleva contra un muro (o el borde del mundo) a 8 puntos del centro. C=1: ha chocado, ya esta resuelto y no hay que mover x
muros: lda vxh
 bmi @iz
 ora vxl
 beq @no
 sec
 lda pxl
 adc vxh
 tay
 lda pxh
 adc #0
 sta t1
 cpy #<XMAX
 sbc #>XMAX
 bcs choque
 tya
 clc
 adc #8
 bcc :+
 inc t1
: jsr celda2
 sec
 lda p1            ; celdas c-3..c; la parte de alla es gh[c+1]
 sbc #3
 sta p1
 bcs :+
 dec p1+1
: sec
 lda p0
 sbc #2
 sta p0
 bcs @mira
 dec p0+1
 bra @mira
@iz: clc
 lda pxl
 adc vxh
 tay
 lda pxh
 adc #$FF
 sta t1
 bmi choque
 cpy #XMIN
 sbc #0
 bcc choque
 tya
 sec
 sbc #8
 bcs :+
 dec t1
: jsr celda2       ; celdas c..c+3; la parte de alla es gh[c]
@mira: ldy #3
@l: lda (p1),y
 cmp #MURO
 bne @s
 lda pyl
 sec
 sbc (p0),y
 bcc @s            ; va por encima
 cmp #7
 bcs choque
 lda st            ; escalon pequeño: se sube, salvo el que va tirado por el suelo, que se quedaria flotando
 beq @s
 cmp #S_BAIL
 beq @s
 lda (p0),y
 sta pyl
 stz vyl
 stz vyh
@s: dey
 bpl @l
@no: clc
 rts
; Sale rebotado en sentido contrario, y la direccion apretada deja de contar hasta que se suelte o pase un rato: asi nunca se queda pegado
choque: lda st
 cmp #S_AIR
 bne :+
 bit vyh
 bmi @no           ; en el aire y subiendo: se apoya, y si llega arriba, pasa
: lda #SFX_CAE
 jsr snd
 lda idir
 and #3
 tsb blq
 lda #45
 sta blt
 lda vxh
 sta anga
 jsr absa
 sta t1            ; |v|/4 + 1,5
 stz t0
 lsr t1
 ror t0
 lsr t1
 ror t0
 lda t0
 clc
 adc #$80
 sta t0
 lda t1
 adc #1
 sta t1
 bit anga
 bmi :+
 jsr neg01
: lda t0
 sta vxl
 lda t1
 sta vxh
 lda st
 cmp #S_BAIL
 beq @no
 lda t0
 sta vsl
 lda t1
 sta vsh
 and #$80
 sta face
 asl               ; la direccion hacia la que sale vuelve a contar
 lda #2
 bcc :+
 lsr
: trb blq
 lda #5
 sta piv
 stz emp
@no: sec
 rts

; vx = vs*cos, vy = -vs*sen (hacia abajo positivo)
vecs: lda vsl
 sta vxl
 sta t0
 lda vsh
 sta vxh
 sta t1
 stz vyl
 stz vyh
 lda ang
 beq @x
 jsr absa
 pha
 tax
 lda cost,x
 jsr mulv
 lda t0
 sta vxl
 lda t1
 sta vxh
 lda vsl
 sta t0
 lda vsh
 sta t1
 plx
 lda sint,x
 jsr mulv
 lda ang
 bmi :+
 jsr neg01
: lda t0
 sta vyl
 lda t1
 sta vyh
@x: rts

movex: clc
 lda pxf
 adc vxl
 sta pxf
 lda pxl
 adc vxh
 sta pxl
 lda vxh
 bmi @n
 bcc @x
 inc pxh
@x: rts
@n: bcs @x
 dec pxh
 rts

ollie: jsr vecs
 lda vyh           ; en lo empinado y hacia arriba, el salto es vertical
 sta aux
 jsr impulso
 stz vert
 bit aux
 bpl :+
 lda ang
 jsr absa
 cmp #9
 bcc :+
 inc vert
 stz vxl
 stz vxh
 jsr bloquea
: jsr despega
 inc vue
 rts
; lo que da el salto, segun lo agachado que este
impulso: lda crch
 ldx #56
 jsr mul
 tax               ; X:ma = lo ganado al agacharse
 sec
 lda vyl
 sbc ma
 sta vyl
 txa
 eor #$FF
 adc vyh
 sta vyh
 sec
 lda vyl
 sbc salto
 sta vyl
 lda vyh
 sbc salto+1
 sta vyh
 stz crch
 lda #SFX_OLLIE
 jmp snd
bloquea: lda idir
 and #3
 tsb blq
 stz blt
 rts

; ---- en el aire
s_air: jsr cae_y
 lda vert
 dec
 bne :+
 lda vyh           ; en lo mas alto se da la vuelta (una vez)
 bmi :+
 inc vert
 lda face
 eor #$80
 sta face
: lda vert
 bne @nemp
 lda blq           ; empujoncito para los que saltan parados
 trb idir
 lda vxh
 inc
 cmp #2
 bcs @nemp
 lda idir
 lsr
 ldx #vxl
 bcc :+
 lda #<-40
 jsr adds
 bra @nemp
: lsr
 bcc @nemp
 lda #40
 jsr adds
@nemp: lda pxl
 sta opx
 lda pxh
 sta opx+1
 jsr muros
 bcs :+
 jsr movex
: jsr railchk
 bcc :+
 rts
: lda ibtr
 lsr
 bcc @suelo
 lda crch          ; soltado justo despues de quedarse sin suelo: tambien salta (crch ya es 0 tras un ollie, asi que no hay dos)
 beq @jb
 lda stt
 cmp #4
 bcs @jb
 bit vyh
 bmi :+
 stz vyl
 stz vyh
: jsr impulso
 stz stt
 lda #1
 sta vue
 bra @suelo
@jb: lda #7         ; salto pedido un poco antes de caer
 sta jbuf
@suelo: jsr ground
 lda yg
 cmp #FOSO
 bcc :+
 lda #$80
 tsb vue
: lda pyl
 cmp yg
 bcc @x
 sec
 sbc yg
 cmp #10           ; muy por dentro de una cuesta: no se sube de golpe, se queda donde estaba
 bcc land
 lda opx
 sta pxl
 lda opx+1
 sta pxh
 jsr ground
 lda pyl
 cmp yg
 bcs land
@x: rts
; aterrizaje: la velocidad se proyecta sobre la cuesta
land: lda yg
 sta pyl
 stz pyf
 cmp #FOSO
 bcc :+
 jmp al_foso
: lda vxl
 sta vsl
 lda vxh
 sta vsh
 lda ang
 beq @x
 jsr absa
 pha
 tax
 lda vxl
 sta t0
 lda vxh
 sta t1
 lda cost,x
 jsr mulv
 lda t0
 sta vsl
 lda t1
 sta vsh
 plx
 lda vyl
 sta t0
 lda vyh
 sta t1
 lda sint,x
 jsr mulv
 lda ang
 bmi :+
 jsr neg01
: lda ang          ; contra una rampa suave no se pierde carrerilla
 jsr absa
 cmp #9
 bcs :+
 lda t1
 eor vsh
 bmi @x
: clc
 lda t0
 adc vsl
 sta vsl
 lda t1
 adc vsh
 sta vsh
@x: lda vsh
 ora vsl
 beq :+
 lda vsh
 and #$80
 sta face
: stz crch
 lda stt
 sta taire
 lda #EV_TIERRA
 tsb ev
 lda #S_ROLL
 jmp setst

; gravedad y paso vertical. t5 = fila de antes
cae_y: lda vyl
 clc
 adc #<GRAV
 sta vyl
 bcc :+
 inc vyh
: lda vyh
 bmi @sube
 cmp #10
 bcc @y
 lda #10
 sta vyh
 bra @y
@sube: lda pyl     ; techo blando: que no se pierda de vista
 cmp #64+30
 bcs @y
 inc vyh
 cmp #64+12
 bcs @y
 stz vyl
 stz vyh
@y: lda pyl
 sta t5
 clc
 lda pyf
 adc vyl
 sta pyf
 lda pyl
 adc vyh
 sta pyl
 rts

; ¿cae sobre un rail con el boton 0 apretado? C=1 si se engancha
railchk: lda ibtn
 lsr
 bcc @no
 lda vyh
 bpl :+
 cmp #<-1
 bcc @no
: jsr buscar
 bcc @no
 stz pyf
 stz vert
 stz crch
 ldx vxl           ; como poco, 3 puntos por fotograma: en un rail no se queda nadie parado
 lda vxh
 bmi @n
 cmp #3
 bcs @v
 cmp #0
 bne @p
 bit face          ; casi parado: hacia donde mira
 bmi @m
@p: ldx #0
 lda #3
 bra @v
@n: cmp #<-3
 bcc @v
 cmp #<-1
 bne @m
 bit face
 bpl @p
@m: ldx #0
 lda #<-3
@v: stx vsl
 sta vsh
 and #$80
 sta face
 lda #EV_RAIL
 tsb ev
 lda #S_GRIND
 jsr setst
 sec
 rts
@no: clc
 rts
; Busca un rail bajo los pies, con holgura (t5 = fila de antes). C=1: rlp = rail, pyl = su fila
buscar: clc
 lda LVO
 bne :+
 rts
: sta aux
 lda #<RAILS
 sta p0
 lda #>RAILS
 sta p0+1
 ldx #6            ; margen: 6 puntos por delante de la entrada y 6 antes de la salida, segun hacia donde va
 bit face
 bpl :+
 ldx #<-6
: txa
 clc
 adc pxl
 sta t0
 lda pxh
 adc #0
 cpx #0
 bpl :+
 dec
: sta t1
@l: ldy #1
 lda t0
 cmp (p0)
 lda t1
 sbc (p0),y
 bcc @no           ; van ordenados: no hay mas
 iny
 lda (p0),y
 cmp t0
 iny
 lda (p0),y
 sbc t1
 bcc @nx
 lda p0            ; no vuelve a cogerse al que acaba de dejar
 cmp rlp
 bne :+
 lda p0+1
 cmp rlp+1
 bne :+
 lda st
 cmp #S_AIR
 bne @nx
 lda stt
 cmp #8
 bcc @nx
: jsr raily
 clc
 adc #8
 cmp t5            ; antes estaba por encima (con 8 de margen)
 bcc @nx
 sbc #14           ; y ahora, a su altura (6 de margen) o por debajo
 cmp pyl
 bcs @nx
 adc #6            ; C=0
 sta pyl
 lda p0
 sta rlp
 lda p0+1
 sta rlp+1
 sec
 rts
@nx: lda p0
 clc
 adc #8
 sta p0
 bcc :+
 inc p0+1
: dec aux
 bne @l
@no: clc
 rts
; fila (con +64) del rail p0 en px -> A. Conserva t0, t1, t5
raily: ldy #7
 lda (p0),y
 bne :+
 ldy #4
 lda (p0),y
 rts
: sec
 lda pxl
 sbc (p0)
 sta t4
 ldy #1
 lda pxh
 sbc (p0),y
 bpl :+
 stz t4
 lda #0
: lsr
 lda t4
 ror
 pha
 ldy #7
 lda (p0),y
 jsr absa
 tax
 pla
 jsr mul           ; (px-x0)/2 * p / 32
 asl ma
 rol
 asl ma
 rol
 asl ma
 rol
 tax
 lda (p0),y
 bpl :+
 txa
 jsr nega
 tax
: txa
 ldy #4
 clc
 adc (p0),y
 rts

; ---- sobre un rail
s_grind: lda rlp
 sta p0
 lda rlp+1
 sta p0+1
 ldy #7
 lda (p0),y        ; cuesta abajo acelera
 ldx #vsl
 jsr adds
 lda vsh           ; sin pararse
 inc
 cmp #2
 bcs :+
 lda #24
 jsr acel
: lda vsh          ; si no puede con la subida, resbala hacia atras
 and #$80
 sta face
 jsr rapidez
 cmp vtop
 bcc :+
 lda #40
 jsr frena
: lda vsl
 sta vxl
 lda vsh
 sta vxh
 stz vyl
 stz vyh
 jsr muros
 bcc :+
 stz vert
 jmp despega
: jsr movex
 lda rlp
 sta p0
 lda rlp+1
 sta p0+1
 ldy #1
 bit vsh           ; solo se acaba por el extremo hacia el que va
 bpl @der
 lda pxl
 cmp (p0)
 lda pxh
 sbc (p0),y
 bcc @fin
 bra @sigue
@der: iny
 lda (p0),y
 cmp pxl
 iny
 lda (p0),y
 sbc pxh
 bcc @fin
@sigue: jsr raily
 sta pyl
@sig: lda ibtr
 lsr
 bcc :+
 bra @salta
: rts
@fin: lda pyl      ; ¿sigue en otro rail pegado a este?
 sta t5
 jsr buscar
 bcs @sig
 lda ibtr
 lsr
 bcs @salta
 lda #6            ; y si suelta un poco tarde, salta igual
 sta crch
 stz vyl
 lda #<-1
 sta vyh
 jmp vuela
@salta: stz ang
 lda #6
 sta crch
 jmp ollie

; ---- por los suelos
al_foso: lda #1
 sta enf
 ldx #M_FOSO       ; al agua, menos en Portocelo, que son hogueras
 lda parque
 cmp #2
 bne :+
 ldx #M_FUEGO
: jsr cae
 stz stt
 rts
s_bail: lda enf     ; crch = 1: ya ha tocado suelo en esta caida
 bne @foso
 lda vxl           ; se va parando
 sta t0
 lda vxh
 sta t1
 lda #230
 jsr mulv
 lda t0
 sta vxl
 lda t1
 sta vxh
 jsr cae_y
 jsr muros
 bcs :+
 jsr movex
: jsr ground
 lda yg
 sec
 sbc pyl
 bcc @suelo
 beq @suelo
 cmp #6            ; resbalando por un desnivel sigue pegado al suelo
 bcs :+
 lda crch
 bne @suelo
: lda stt          ; hasta que no toque suelo no se levanta
 cmp #18
 bcc @x
 lda #18
 sta stt
@x: rts
@suelo: lda #1
 sta crch
 lda yg
 sta pyl
 stz pyf
 stz vyl
 stz vyh
 cmp #FOSO
 bcs al_foso
 lda ang           ; en cuesta, resbala hasta abajo
 asl
 asl
 asl
 jsr nega
 ldx #vxl
 jsr adds
 lda stt
 cmp #30
 bcc @x
@pie: stz vsl
 stz vsh
 stz blq           ; se levanta con el mando entero: lo que siga apretado vuelve a contar
 stz crch
 stz vert
 stz enf
 stz taire
 lda #S_ROLL
 jmp setst
@foso: lda stt     ; desaparece, la camara salta al sitio seguro, y otra vez en pie
 cmp #4
 bcc @x
 bne :+
 lda seg1          ; el ultimo sitio seguro
 sta pxl
 lda seg1+1
 sta pxh
 stz pxf
 stz vxl
 stz vxh
 jmp cam_ini       ; la camara, de golpe: si estaba lejos, volvia a marcha normal y se jugaba un rato sin verse
: cmp #14
 bcc @x
 cmp #40
 bcs :+
 jsr screenx       ; que la camara ya este alli
 lda sx+1
 bne @x
: stz pyf
 jsr ground
 lda yg
 sta pyl
 lda #30
 sta parp
 lda seg1          ; mirando hacia donde iba
 cmp seg2
 lda seg1+1
 sbc seg2+1
 lda #0
 ror
 eor #$80
 sta face
 bra @pie

; ---- camara. El mundo se mueve por columnas de 7 puntos: su velocidad (camv) va en medias columnas por fotograma, y solo cambia de
; marcha cuando lo pedido (velocidad del patinador + error/16) se sale de una franja ancha. Entre medias, el patinador flota en la pantalla
CAMD=88           ; sitio del patinador cuando va a la derecha y a la izquierda
CAMI=280-CAMD
camera: jsr screenx
 lda #CAMD
 bit face
 bpl :+
 lda #CAMI
: sta t0
 sec
 lda sx
 sbc t0
 sta t0
 lda sx+1
 sbc #0
 sta t1
 asl t0            ; error*16 en 8.8
 rol t1
 asl t0
 rol t1
 asl t0
 rol t1
 asl t0
 rol t1
 clc
 lda t0
 adc vxl
 sta t0
 lda t1
 adc vxh           ; lo pedido, en puntos por fotograma, entre -20 y 19
 bmi @n
 cmp #19
 bcc @v
 lda #19
 bra @v
@n: cmp #<-20
 bcs @v
 lda #<-20
@v: asl t0         ; en cuartos de punto
 rol
 asl t0
 rol
 ldy camv
 iny               ; camv va de -3 a 3
 iny
 iny
 sec
 sbc camm,y
 bmi @menos
 cmp #13
 bcc @mover
 cpy #6
 bcs @mover
 inc camv
 bra @mover
@menos: cmp #<-13
 bcs @mover
 cpy #0
 beq @mover
 dec camv
@mover: lda camf   ; posicion en medias columnas
 asl
 lda cam
 rol
 sta t0
 lda #0
 rol
 sta t1
 ldx #t0
 lda camv
 jsr adds
 lda t1
 bmi @tope0
 cmp #>433
 bcc @ok
 lda t0
 cmp #<433
 bcc @ok
 lda #<432
 sta t0
 stz camv
 bra @ok
@tope0: stz t0
 stz t1
 stz camv
@ok: lsr t1
 ror t0
 lda #0
 ror
 ldx camv
 bne :+
 txa               ; parada, siempre en columna entera
: sta camf
 lda t0
 sta cam
 rts
camm: .byte <-42,<-28,<-14,0,14,28,42
; sx = px - cam*7
screenx: lda cam
 sta t0
 stz t1
 asl t0
 rol t1
 asl t0
 rol t1
 asl t0
 rol t1
 sec
 lda t0
 sbc cam
 sta t0
 bcs :+
 dec t1
: sec
 lda pxl
 sbc t0
 sta sx
 lda pxh
 sbc t1
 sta sx+1
 rts
