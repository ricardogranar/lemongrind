; ===== TRUCOS, COMBO Y DIBUJO DEL PATINADOR =====
; Cada truco tiene un numero: nombre, puntos (en unidades de 20) y veces que se ha hecho en la partida.
; El combo guarda la suma de los puntos y `mult` (BCD) el numero de trucos; al cobrar se multiplican.
; Lo que otros pueden usar: tr_init (partida nueva), tr_turno (corta el combo sin tocar los puntos), cobra (cobra ya lo pendiente),
; ultimo y mejor (3 BCD: lo ultimo cobrado y lo mejor de la partida), man (0 no, 1 de cola, 2 de morro), equi (0 = no hay que equilibrarse)
TR_FLIP=0         ; + direccion: 0 nada, 1 adelante, 2 atras, 3 arriba, 4 abajo
TR_GRAB=5
TR_RAIL=10        ; 50-50, tablazo (arriba o abajo), de morro (adelante), de cola (atras)
TR_MAN=14
TR_GIRO=16
TR_TUBO=20
TR_ESP=21
TR_OLLIE=25       ; un salto a secas, y pasar por encima de un foso
TR_FOSO=26
TR_PELOS=27       ; recuperar el equilibrio cuando ya se caia
TR_LEY=28         ; saltar por encima de la patrulla (policia.s)
N_TR=29
M_FLIP=N_TR       ; por que se ha caido: flip a medias, agarre sin soltar, torcido, equilibrio, foso
M_AGARRE=N_TR+1
M_GIRO=N_TR+2
M_EQUI=N_TR+3
M_FOSO=N_TR+4
M_MULTA=N_TR+5   ; lo ha pillado la patrulla
M_FUEGO=N_TR+6   ; foso, pero de los que queman
REPE=2            ; veces que un mismo truco suma al multiplicador dentro de un combo
F_PRE=1           ; fases de un truco en el aire: recien pedido, flip, agarre, especial
F_FLIP=2
F_GRAB=3
F_ESP=4
SPT=$9800         ; tabla de poses del paquete: octeto bajo; el alto, en +128
.segment "ZEROPAGE"
fak: .res 1       ; $80 = va de espaldas (ha caido con media vuelta)
trk: .res 1       ; truco en marcha
trt: .res 1       ; fotogramas que lleva
tdir: .res 1      ; direccion con que se pidio
gti: .res 1       ; tipo de grind
gus: .res 1       ; bits: tipos ya usados en este rail
eqv: .res 2       ; velocidad del equilibrio
eqf: .res 1       ; fraccion de equi
eqt: .res 1       ; fotogramas equilibrandose
tcob: .res 1      ; fotogramas rodando con un combo sin cobrar
yaman: .res 1     ; 1 = lo ultimo del combo fue un manual
espt: .res 1      ; fotogramas que le quedan al especial antes de empezar a bajar
pcu: .res 1       ; dibujo: pose del cuerpo, de la tabla y separacion
pta: .res 1
dcx: .res 1
dcy: .res 1
dtx: .res 1
.segment "BSS"
usos: .res N_TR
ultimo: .res 3
mejor: .res 3
usoc: .res N_TR   ; veces que se ha hecho en el combo en marcha
repe: .res 1      ; 1 = el ultimo truco ya no multiplica
apuro: .res 1     ; <>0 = ha estado a punto de caerse y aun no se ha enderezado
msgp: .res 1      ; fotogramas que el mensaje a la vista no se puede tapar (objetos.s)

.segment "CODE"
; ---- partida nueva
tr_init: ldx #N_TR+6-1
: stz usos,x
 dex
 bpl :-
 stz puntos
 stz puntos+1
 stz puntos+2
 stz especial
 stz espt
 stz msgn
 stz msg
 stz msg+1
 lda frame
 ora #1
 sta rnd
 stz msgp
; corta lo que haya a medias
tr_turno: stz fase
 stz man
 stz equi
 stz rotl
 stz roth
 stz fak
 stz ev
sin_combo: stz combo
 stz combo+1
 stz combo+2
 stz mult
 stz tcob
 stz yaman
 phx
 ldx #N_TR-1
: stz usoc,x
 dex
 bpl :-
 plx
 rts

; al suelo: se pierde el combo y el especial. X = por que (M_xxx)
cae: lda #S_BAIL
 jsr setst
 jsr tr_turno
 stz vert
 stz crch
 stz especial
 stz espt
 lda msgp          ; el motivo se lee mientras dura la caida; solo un objetivo recien cumplido manda mas
 cmp #13
 bcs :+
 stz msgp
 jsr nombra
 lda #30
 sta msgp
: lda #SFX_CAIDA
 jmp snd

azar: lda rnd
 asl
 rol rnd+1
 bcc :+
 eor #$2D
: sta rnd
 eor rnd+1
 rts

nombra: lda msgp   ; un objetivo recien cumplido se tiene que poder leer
 bne :+
 lda trl,x
 sta msg
 lda trh,x
 sta msg+1
 inc msgn
: rts
; truco X: apunta sus puntos (menos cada vez que se repite) y suma 1 al multiplicador, si no se ha repetido ya REPE veces en este combo
apunta: jsr nombra
 stz yaman
 stz repe
 lda usoc,x
 cmp #REPE
 bcc :+
 inc repe
 dec usoc,x
: inc usoc,x
 lda usos,x
 tay
 cmp #4
 bcs :+
 inc usos,x
: lda trp,x
 ldx gasta,y
 jsr mul           ; A:ma -> BCD en t2:t1:t0
 sta mb
 stz t0
 stz t1
 stz t2
 ldx #16
 sed
@b: asl ma
 rol mb
 lda t0
 adc t0
 sta t0
 lda t1
 adc t1
 sta t1
 dex
 bne @b
 clc
 lda combo
 adc t0
 sta combo
 lda combo+1
 adc t1
 jsr sigue
 lda #SFX_TRUCO
 jsr snd
 VPOLL
mas1: lda repe     ; un truco mas
 bne :+
 lda mult
 cmp #$99
 bcs :+
 sed
 adc #1
 cld
 sta mult
: stz tcob
 rts
gasta: .byte 20,15,10,5,2
; combo += A (BCD)
mas: sed
 clc
 adc combo
 sta combo
 lda combo+1
 adc #0
sigue: sta combo+1
 lda combo+2
 adc #0
 sta combo+2
 cld
 rts

; puntos += combo * mult; sube el especial
cobra: lda mult
 bne :+
 jmp sin_combo
: stz ultimo
 stz ultimo+1
 stz ultimo+2
 lsr
 lsr
 lsr
 lsr
 beq @uni
 jsr @veces
 ldx #4            ; decenas: x10
: asl ultimo
 rol ultimo+1
 rol ultimo+2
 bcs @tope
 dex
 bne :-
@uni: lda mult
 and #15
 beq :+
 jsr @veces
: bra @suma
@veces: tay
 sed
@v: clc
 lda ultimo
 adc combo
 sta ultimo
 lda ultimo+1
 adc combo+1
 sta ultimo+1
 lda ultimo+2
 adc combo+2
 sta ultimo+2
 bcs @des
 dey
 bne @v
 cld
 rts
@des: cld          ; mas de 999.999: al tope
 pla
 pla
@tope: lda #$99
 sta ultimo
 sta ultimo+1
 sta ultimo+2
@suma: ldx #0      ; ¿es el mejor?
 ldy #3
 sec
: lda ultimo,x
 sbc mejor,x
 inx
 dey
 bne :-
 bcc :+
 lda ultimo
 sta mejor
 lda ultimo+1
 sta mejor+1
 lda ultimo+2
 sta mejor+2
: sed
 clc
 lda puntos
 adc ultimo
 sta puntos
 lda puntos+1
 adc ultimo+1
 sta puntos+1
 lda puntos+2
 adc ultimo+2
 sta puntos+2
 cld
 bcc :+
 lda #$99
 sta puntos
 sta puntos+1
 sta puntos+2
: lda mult         ; especial += 4 por truco (y 3 mas)
 cmp #$20
 bcc :+
 lda #$20
: asl
 asl
 adc #3
 jsr mas_esp
 lda #SFX_COBRA
 jsr snd
 jmp sin_combo
; especial += A, hasta 100
mas_esp: clc
 adc especial
 cmp #100
 bcc @s
 lda especial
 cmp #100
 beq @ya
 lda #SFX_ESPECIAL
 jsr snd
 lda msgp
 cmp #13
 bcs @ya
 lda #30           ; que se sepa que hacer con el
 sta msgp
 lda #<tr_lleno
 ldy #>tr_lleno
 jsr ob_di2
@ya: lda #250
 sta espt
 lda #100
@s: sta especial
 rts

; ---- cada fotograma, tras `skater`
trucos: VPOLL
 lda piv
 beq :+
 dec piv
: lda parp
 beq :+
 dec parp
: lda msgp
 beq :+
 dec msgp
: lda jbuf
 beq :+
 dec jbuf
: lda frame
 lsr
 bcc @ev
 lda espt
 beq :+
 dec espt
 bra @ev
: lda frame
 and #31
 cmp #1
 bne @ev
 lda especial
 beq @ev
 dec especial
@ev: lda ev
 stz ev
 lsr
 bcc :+
 pha
 jsr aterriza
 pla
: lsr
 bcc :+
 jsr engancha
: lda st
 asl
 tax
 jmp (tv,x)
tv: .word t_suelo,t_aire,t_rail,nada
nada: rts

; direccion apretada (A = bits), vista desde el patinador: 0 nada, 1 adelante, 2 atras, 3 arriba, 4 abajo
relat: bit #4
 bne @3
 bit #8
 bne @4
 and #3
 beq @x
 cmp #3
 beq @0
 lsr               ; 1 izquierda -> 0, 2 derecha -> 1
 eor #1            ; 1 izquierda, 0 derecha
 bit face
 bpl :+
 eor #1
: inc
 rts
@0: lda #0
@x: rts
@3: lda #3
 rts
@4: lda #4
 rts

; ---- en el aire
t_aire: lda blg    ; girar: 1 izquierda, 2 derecha
 eor #$FF
 and idir
 and #3
 beq @suelta
 cmp #3
 beq @suelta
 lsr
 bcs @izq
@mas: clc
 lda rotl
 adc girv
 sta rotl
 bcc @truco
 inc roth
 bra @truco
@izq: sec
 lda rotl
 sbc girv
 sta rotl
 bcs @truco
 dec roth
 bra @truco
@suelta: lda rotl  ; al soltar, se cuadra solo en la media vuelta mas cercana
 beq @truco
 bmi @arr
 sec
 sbc girv
 bcs :+
 lda #0
: sta rotl
 bra @truco
@arr: clc
 adc girv
 bcc :+
 lda #0
 inc roth
: sta rotl
@truco: lda fase
 asl
 tax
 jmp (fv,x)
fv: .word f_nada,f_pre,f_flip,f_grab,f_esp
f_nada: lda ibtp
 and #2
 beq @x
 stz trt
 lda idir
 jsr relat
 sta tdir
 tax
 lda #F_PRE
 sta fase
 cpx #3            ; arriba con el medidor lleno: el especial de cada uno
 bne :+
 lda especial
 cmp #100
 bcc :+
 lda #40
 sta especial
 stz espt
 lda #F_ESP
 sta fase
 lda quien
 clc
 adc #TR_ESP
 tax
 jsr apunta
 lda #SFX_ESPECIAL
 jmp snd
: txa
 sta trk
@x: rts
f_pre: inc trt
 lda ibtn
 and #2
 beq @flip         ; toque: flip
 lda trt
 cmp #5
 bcc @x
 lda #F_GRAB       ; sigue apretado: agarre
 sta fase
 lda tdir
 clc
 adc #TR_GRAB
 bra @ap
@flip: lda #F_FLIP
 sta fase
 lda trt           ; que la tabla de la vuelta entera aunque el toque haya sido largo
 cmp #3
 bcc :+
 lda #2
 sta trt
: lda tdir
@ap: sta trk
 tax
 jmp apunta
@x: rts
f_flip: inc trt
 ldx trk
 lda trt
 cmp fdur,x
 bcc @x
 stz fase
@x: rts
f_grab: lda ibtn
 and #2
 bne :+
 stz fase
 rts
: inc trt
 lda trt
 lsr
 bcs @x
 lda #$10
 jmp mas
@x: rts
f_esp: inc trt
 lda trt
 cmp #14
 bcc @x
 stz fase
@x: rts
fdur: .byte 8,8,6,8,12

; ha tocado suelo: ¿cae bien?
aterriza: stz tcob
 ldx #M_AGARRE
 lda fase
 cmp #F_GRAB
 beq @mal          ; sin soltar la tabla
 cmp #F_FLIP
 bne :+
 ldx trk
 lda fdur,x
 sec
 sbc trt
 cmp #5            ; fotogramas que se le perdonan
 ldx #M_FLIP
 bcs @mal
 bra @gira
: cmp #F_ESP
 bne @gira
 lda trt
 cmp #9
 ldx #M_FLIP
 bcc @mal
@gira: lda rotl    ; margen: tres octavos de media vuelta a cada lado
 clc
 adc #96
 cmp #193
 ldx #M_GIRO
 bcs @mal
 jsr giros
 lda vert          ; vuelta a casa por el tubo: tambien cuenta
 beq :+
 stz vert
 lda taire
 cmp #13
 bcc :+
 ldx #TR_TUBO
 jsr apunta
: lda taire
 cmp #5
 bcc :+
 lda #SFX_CAE
 jsr snd
: bit vue          ; ha cruzado un foso
 bpl :+
 ldx #TR_FOSO
 jsr apunta
: lda vue          ; un ollie sin mas: algo es algo
 lsr
 bcc :+
 lda mult
 bne :+
 lda taire
 cmp #13
 bcc :+
 ldx #TR_OLLIE
 jsr apunta
: lda fase         ; boton 1 recien apretado: no era un truco, era un manual
 stz fase
 cmp #F_PRE
 bne :+
 jmp a_manual
: rts
@mal: jmp cae
; medias vueltas completas -> truco, y el cuerpo queda mirando a donde toque
giros: lda rotl
 asl               ; redondeo
 lda roth
 adc #0
 stz rotl
 stz roth
 beq @x
 pha
 ror
 bcc :+
 lda fak
 eor #$80
 sta fak
: pla
 jsr absa
 pha
 cmp #5
 bcc :+
 lda #4
: clc
 adc #TR_GIRO-1
 tax
 jsr apunta
 ply
@m: dey            ; cada media vuelta suma 1 (la primera ya esta)
 beq @x
 jsr mas1
 bra @m
@x: rts

; ---- sobre un rail
engancha: jsr giros
 stz fase
 stz gus
 lda blg           ; manda la direccion apretada de nuevas
 eor #$FF
 and idir
 jsr relat
 tax
 lda grd,x
 jsr grind
; empieza a equilibrarse. Lo que ya venia apretado no cuenta
eq_pon: lda idir
 and #3
 sta blg
 stz eqv
 stz eqv+1
 stz eqf
 stz eqt
 stz apuro
 jsr azar
 and #7
 ora #4
 bit rnd
 bpl :+
 eor #$FF
: sec
 adc #0
 bne :+
 inc
: sta equi
 rts
grd: .byte 0,2,3,1,1
; pasa al grind A: puntua si no se ha hecho ya en este rail
grind: sta gti
 tax
 lda bits,x
 bit gus
 bne @x
 tsb gus
 txa
 clc
 adc #TR_RAIL
 tax
 jmp apunta
@x: rts
bits: .byte 1,2,4,8
t_rail: jsr equil
 ldx #M_EQUI
 bcc :+
 jmp cae
: lda #SFX_GRIND
 jsr snd
 lda frame
 lsr
 bcc :+
 lda #$10
 jsr mas
: lda ibtp         ; boton 1: cambia de postura
 and #2
 beq @x
 lda idir
 jsr relat
 tax
 beq :+            ; sin direccion, la siguiente
 lda grd,x
 cmp gti
 bne :++
: lda gti
 inc
 and #3
: jmp grind
@x: rts

; Pendulo invertido: equi (-100..100, positivo = se va hacia la derecha de la pantalla). C=1: se cae
equil: lda eqt
 cmp #240
 bcs :+
 inc eqt
: lsr
 lsr
 lsr
 clc
 adc eqk
 tax
 lda equi
 jsr absa
 jsr mul
 ldx #5
: lsr
 ror ma
 dex
 bne :-
 lda ma            ; |equi|*dificultad/32, y se suma dos veces
 bpl :+
 lda #127
: ldx #eqv
 bit equi
 bpl :+
 jsr nega
: pha
 jsr adds
 pla
 jsr adds
 lda eqv           ; rozamiento: 1/16 de la velocidad
 sta t0
 lda eqv+1
 ldx #4
: asl t0
 rol
 dex
 bne :-
 jsr nega
 ldx #eqv
 jsr adds
 jsr azar          ; temblor
 and #63
 sec
 sbc #32
 ldx #eqv
 jsr adds
 lda blg
 eor #$FF
 and idir
 lsr
 ldx #100
 bcc :+
 ldx #<-100
 bra @em
: lsr
 bcc @sin
@em: txa
 ldx #eqv
 jsr adds
@sin: clc
 lda eqf
 adc eqv
 sta eqf
 lda equi
 adc eqv+1
 bvs @cae
 bne :+
 inc               ; 0 queda para "sin equilibrio"
: sta equi
 jsr absa
 cmp #100
 bcs @r
 cmp #30           ; a partir de 44 ya no hay direccion que lo levante, si no lleva impulso
 bcc :+
 sta apuro
: cmp #12
 bcs @ok
 lda apuro         ; ya se caia, y se ha enderezado: tambien tiene su merito
 beq @ok
 stz apuro
 lda yaman
 pha
 ldx #TR_PELOS
 jsr apunta
 pla
 sta yaman
@ok: clc
@r: rts
@cae: sec
 rts

; ---- en el suelo
t_suelo: lda man
 bne @man
 lda fak           ; si va de espaldas, al rato se da la vuelta
 beq :+
 lda stt
 cmp #12
 bcc :+
 stz fak
 lda #5
 sta piv
:
 lda ibtp
 and #2
 bne a_manual
 lda mult
 beq @x
 inc tcob          ; 10 fotogramas rodando (20 si se esta agachando): a cobrar
 lda crch
 beq :+
 lda #10
: clc
 adc #10
 cmp tcob
 bcs @x
 jmp cobra
@x: rts
@man: jsr equil
 ldx #M_EQUI
 bcc :+
 jmp cae
: lda ibtn         ; se sostiene con el boton 1, y tambien mientras se prepara el salto
 beq @fin
 lda vabs
 cmp #8
 bcc @fin
 lda frame
 and #3
 bne @x
 lda #$10
 jmp mas
@fin: stz man
 stz equi
 stz tcob
 rts
a_manual: lda ibtn
 and #2
 beq @x
 jsr rapidez
 cmp #14
 bcc @x
 lda ang
 jsr absa
 cmp #5
 bcs @x
 ldx #1
 lda idir
 and #8
 beq :+
 inx
: stx man
 stz fak
 jsr eq_pon
 lda yaman         ; manual tras manual no suma
 bne @x
 lda man
 clc
 adc #TR_MAN-1
 tax
 jsr apunta
 inc yaman
@x: rts

; ---- dibujo: tabla y cuerpo van por separado
dibuja: lda enf    ; en el fondo del foso ya no se le ve; al volver, parpadea
 beq :+
 lda stt
 cmp #4
 bcs :++
: lda parp
 and #2
 beq :++
: rts
: jsr screenx
 stz t4            ; filas que hay que bajarlo para que siga pegado a la cuesta
 bit camf          ; la camara esta entre dos columnas: se le quita el temblor al patinador, 3 puntos a la izquierda
 bpl @cam
 lda st
 beq @cue
 cmp #S_GRIND
 bne @tres         ; en el aire, `ang` es la cuesta que pasa por debajo: da igual
 ldy #7            ; en un rail: pendiente/32 filas
 lda (rlp),y
 clc
 adc #16
 cmp #$80
 ror
 cmp #$80
 ror
 cmp #$80
 ror
 cmp #$80
 ror
 cmp #$80
 ror
 jsr nega
 bra @pon
@cue: lda ang
 beq @tres
 jsr absa
 cmp #10
 bcs @cam          ; casi vertical: no se toca
 tax
 lda tan3,x
 bit ang
 bpl @pon
 jsr nega
@pon: sta t4
@tres: lda sx
 sec
 sbc #3
 sta sx
 bcs @cam
 dec sx+1
@cam: lda sx
 sta t0
 lda sx+1
 sta t1
 clc
 lda pyl
 adc t4
 sec
 sbc #64
 sta t2
 lda #0
 sbc #0
 sta t3
 stz dcx
 stz dtx
 lda #5
 sta dcy
 lda face
 eor fak
 sta t5
 lda #POSE_T_LLANA
 sta pta
 lda st
 asl
 tax
 jsr elige
 ; tabla
 lda pta
 bmi @cu
 clc
 lda t0
 adc dtx
 sta sx
 lda t1
 adc #0
 bit dtx
 bpl :+
 dec
: sta sx+1
 lda t2
 sta sy
 lda t3
 sta syh
 lda face
 sta sflip
 ldx pta
 jsr pose
@cu: clc
 lda t0
 adc dcx
 sta sx
 lda t1
 adc #0
 bit dcx
 bpl :+
 dec
: sta sx+1
 sec
 lda t2
 sbc dcy
 sta sy
 lda t3
 sbc #0
 sta syh
 lda t5
 sta sflip
 ldx pcu
pose: lda SPT,x
 ldy SPT+128,x
 beq :+            ; sin paquete cargado no se pinta
 phy
 plx
 jmp sprite
: rts
tan3: .byte 0,0,1,1,1,1,2,2,3,3
elige: jmp (dv,x)
dv: .word d_suelo,d_aire,d_rail,d_cae

d_suelo: ldx man
 beq @sin
 lda manc-1,x
 sta pcu
 lda mant-1,x
 sta pta
 rts
@sin: lda ang
 jsr absa
 beq @llano
 inc
 ldx #0            ; pasos de 15 grados
 sec
@q: sbc #3
 bcc :+
 inx
 bra @q
: txa
 beq @llano
 sta t4
 cpx #6
 bcc :+
 ldx #5
: jsr inclina
 lda pcu
 bra @g
@llano: stz t4
 lda #POSE_RUEDA
@g: ldy piv        ; media vuelta
 beq :+
 lda #POSE_FRENTE
 bra @f
: ldy t4
 cpy #3
 bcs @f            ; en lo empinado, la pose de pared ya va encogida, y pegada a la tabla
 ldy crch
 bne @ag
 ldy stt
 cpy #4
 bcs :+
 ldy taire
 cpy #6
 bcc :+
@ag: lda #POSE_AGACHA
 bra @f
: ldy emp
 beq :+
 lda #POSE_EMPUJA1
 cpy #4
 bcc @f
 inc
 cpy #9
 bcc @f
 inc
 bra @f
: ldy vabs
 cpy #5
 bcs @f
 lda frame
 lsr
 lsr
 lsr
 lsr
 and #1
 clc
 adc #POSE_QUIETO1
@f: sta pcu
 rts
manc: .byte POSE_MANUAL,POSE_MANUAL_MORRO
mant: .byte POSE_T_COLA,POSE_T_MORRO
; tabla inclinada X pasos de 15 grados: pta, pcu, dcx y dcy
inclina: lda incx,x
 bit ang
 bmi :+
 jsr nega
: sta dcx
 lda incy,x
 sta dcy
 lda ang           ; ¿sube hacia donde mira?
 eor face
 bmi :+
 lda csub,x
 sta pcu
 txa
 clc
 adc #POSE_T_SUBE15-1
 sta pta
 rts
: lda cbaj,x
 sta pcu
 txa
 clc
 adc #POSE_T_BAJA15-1
 sta pta
 rts
csub: .byte POSE_RUEDA_SUBE,POSE_RUEDA_SUBE,POSE_RUEDA_SUBE,POSE_CUESTA_SUBE,POSE_PARED_SUBE,POSE_PARED_SUBE
cbaj: .byte POSE_RUEDA_BAJA,POSE_RUEDA_BAJA,POSE_RUEDA_BAJA,POSE_CUESTA_BAJA,POSE_PARED_BAJA,POSE_PARED_BAJA
.include "especiales.inc"
incx: .byte 0,1,2,3,4,5
incy: .byte 5,5,4,3,2,1

d_aire: ldx fase
 beq @libre
 dex
 beq @pre
 inx
 lda trt
 lsr
 cpx #F_ESP
 beq @esp
 cpx #F_GRAB
 beq @agarra
 ldx trk           ; flip: la tabla gira, un dibujo cada 2 fotogramas
 clc
 adc fani,x
 tax
 lda anim,x
 sta pta
 lda #POSE_SALTA
 bra @cuerpo
@agarra: ldx tdir
 lda grt,x
 sta pta
 lda grc,x
 bra @cuerpo
@esp: ldx quien     ; A = trt/2. La peonza (Tony Jauks) cambia de dibujo cada 2 fotogramas; los demas, cada 4
 cpx #3
 beq :+
 lsr
: and #3
 clc
 adc #POSE_ESPECIAL1
 pha
 lda quien         ; la tabla del especial, la de cada uno (especiales.inc)
 asl
 asl
 sta stm
 lda trt
 lsr
 and #3
 ora stm
 tax
 lda esta,x
 sta pta
 pla
 bra @cuerpo
@pre: lda vert      ; aun no se sabe si es un flip o un agarre: la tabla, pegada a los pies
 bne @libre
 lda #POSE_T_COLA
 sta pta
 lda #POSE_SALTA
 bra @cuerpo
@libre: lda vert
 beq @no
 ldx #3            ; por el tubo: la tabla, de canto
 lda vyh
 bpl :+
 cmp #<-3
 bcs @no
 lda #POSE_T_SUBE45
 bra @tv
: cmp #3
 bcc @no
 lda #POSE_T_BAJA45
@tv: sta pta
 bra @aire
@no: lda stt
 cmp #4
 bcs @aire
 lda vyh
 bpl @aire
 lda #POSE_T_COLA
 sta pta
 lda #POSE_SALTA
 bra @cuerpo
@aire: lda #POSE_AIRE
@cuerpo: sta pcu
 ; media vuelta en marcha: de frente, del otro lado o de espaldas
 lda roth
 lsr               ; C = numero impar de medias vueltas
 lda rotl
 ror               ; A = 0..255 = vuelta entera
 clc
 adc #32
 asl
 rol
 rol
 and #3            ; 0 igual, 1 de frente, 2 al otro lado, 3 de espaldas
 tax
 beq @x
 lda t5
 eor #$80
 sta t5
 cpx #2
 beq @x
 lda #POSE_FRENTE
 cpx #1
 beq :+
 inc
: sta pcu
 lda fase
 bne @x
 lda #POSE_T_LADO
 sta pta
@x: rts
fani: .byte anik-anim,anih-anim,anis-anim,anii-anim,anit-anim
anim:
anik: .byte POSE_T_FLIP1,POSE_T_FLIP2,POSE_T_FLIP3,POSE_T_FLIP4,POSE_T_LLANA
anih: .byte POSE_T_FLIP4,POSE_T_FLIP3,POSE_T_FLIP2,POSE_T_FLIP1,POSE_T_LLANA
anis: .byte POSE_T_SHOV1,POSE_T_SHOV2,POSE_T_SHOV3,POSE_T_LLANA
anii: .byte POSE_T_SUBE45,POSE_T_SUBE75,POSE_T_BAJA75,POSE_T_BAJA45,POSE_T_LLANA
anit: .byte POSE_T_SHOV1,POSE_T_FLIP2,POSE_T_SHOV2,POSE_T_FLIP3,POSE_T_SHOV3,POSE_T_FLIP4,POSE_T_LLANA
grc: .byte POSE_INDY,POSE_MORRO,POSE_COLA,POSE_METODO,POSE_MELON
grt: .byte POSE_T_LLANA,POSE_T_SUBE15,POSE_T_BAJA15,POSE_T_SUBE30,POSE_T_LLANA

d_rail: ldx gti
 lda rat,x
 sta pta
 cpx #0
 bne @llana
 ldy #7            ; rail en cuesta: la tabla, tambien
 lda (rlp),y
 jsr absa
 cmp #13
 bcc @llana
 cmp #29
 lda #0
 rol               ; 0 o 1: 15 o 30 grados
 sta t4
 lda (rlp),y       ; pendiente positiva = baja hacia la derecha
 eor face
 asl
 lda t4
 bcc :+
 adc #POSE_T_SUBE15-1
 .byte $2C
: adc #POSE_T_BAJA15
 sta pta
@llana: ldx gti
 lda rac,x
 cpx #0
 bne @x
 tay
 lda equi          ; en apuros: braceando, cuando aun esta a tiempo de corregir
 jsr absa
 cmp #28
 tya
 bcc @x
 lda equi
 eor face
 asl
 lda #POSE_EQUI_DEL
 adc #0
@x: sta pcu
 rts
rac: .byte POSE_RAIL,POSE_RAIL_LADO,POSE_RAIL_MORRO,POSE_RAIL_COLA
rat: .byte POSE_T_LLANA,POSE_T_LADO,POSE_T_MORRO,POSE_T_COLA

d_cae: lda enf
 beq :+
 lda #POSE_CAE4
 sta pcu
 rts
: lda stt
 cmp #22
 bcc :+
 lda #POSE_LEVANTA1
 bra @p
: lsr
 lsr
 cmp #4
 bcc :+
 lda #3
: clc
 adc #POSE_CAE1
@p: sta pcu
 stz dcy           ; el cuerpo, por el suelo
 lda stt
 cmp #26
 bcc :+
 inc pcu           ; LEVANTA2, ya con la tabla al lado
 rts
: cmp #16
 bcc :+
 lda #$FF          ; la tabla ya se ha ido lejos
 sta pta
 rts
: asl              ; la tabla sale disparada
 sta dtx
 lsr
 lsr
 and #3
 adc #POSE_T_FLIP1
 sta pta
 bit face
 bpl :+
 lda dtx
 jsr nega
 sta dtx
: rts

.segment "DATA"
; nombre, y puntos en unidades de 20 (un especial, 2000)
.macro TR n,s
 .ident(.sprintf("trs%d",n)): .byte s,0
.endmacro
TR 0,"KICKFLIP"
TR 1,"HEELFLIP"
TR 2,"POP SHOVIT"
TR 3,"IMPOSSIBLE"
TR 4,"360 FLIP"
TR 5,"INDY"
TR 6,"NOSEGRAB"
TR 7,"TAILGRAB"
TR 8,"MeTODO"
TR 9,"MELON"
TR 10,"50-50"
TR 11,"BOARDSLIDE"
TR 12,"NOSEGRIND"
TR 13,"5-0"
TR 14,"MANUAL"
TR 15,"NOSE MANUAL"
TR 16,"GIRO 180"
TR 17,"GIRO 360"
TR 18,"GIRO 540"
TR 19,"GIRO 720"
TR 20,"AIRE DE TUBO"
TR 21,"SOL Y CAnA"
TR 22,"MANO INVISIBLE"
TR 23,"SCRATCH"
TR 24,"900 Y PICO"
TR 25,"OLLIE"
TR 26,"AL OTRO LADO"
TR 27,"POR LOS PELOS"
TR 28,"POR ENCIMA DE LA LEY"
TR 29,"TORTAZO: TRUCO A MEDIAS"
TR 30,"SUELTA ANTES LA TABLA"
TR 31,"TORCIDO: AL SUELO"
TR 32,"SIN EQUILIBRIO: DE MORROS"
TR 33,"AL AGUA, PATOS"
TR 34,"MULTA: -1.000"
TR 35,"CUIDADO, QUE QUEMA"
tr_lleno: .byte "ESPECIAL: ARRIBA Y TRUCO",0
trl: .repeat N_TR+7,I
 .byte <.ident(.sprintf("trs%d",I))
 .endrepeat
trh: .repeat N_TR+7,I
 .byte >.ident(.sprintf("trs%d",I))
 .endrepeat
trp: .byte 5,5,4,10,15, 5,6,6,10,5, 5,8,8,7, 5,6, 5,15,30,50, 5, 100,100,100,100, 1,10, 5, 25   ; el ultimo, TR_LEY
