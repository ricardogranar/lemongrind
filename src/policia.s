; ===== LA PATRULLA: aparece, persigue al patinador y, si lo pilla, multa =====
; po_init (partida nueva, tras ob_init) | policia (cada fotograma, tras objetos) | po_dibuja (tras ob_dibuja, antes de dibuja). Dibujos: tools/policia.py
; po_mul y po_esq: multas y esquinazos de la partida (0-9), para el resumen
; Lo de cada uno: Odin cobra por romper y la atrae (po_gam), Iago recurre la primera multa, G.RICH la clava de un grito y a Tony Jauks lo persigue la mitad.
; Va por columnas (po_c) y puntos dentro de ellas (po_s, 0-6): asi se pinta sin desplazar nada. Sus pasos se cuentan por medias columnas, de manera
; que los pies no patinan. Persigue 12 s: de lejos esprinta, a media distancia iguala al que rueda y de cerca se queda corto.
; Justicia: solo toca al que rueda por el suelo a su altura; al que se cae lo espera a unos pasos, y al que vuelve de un foso lo pierde de vista un rato.
PO_CORRE=1        ; po_st: 0 no esta
PO_PLOF=2         ; patidifuso: le han saltado por encima, le han gritado o ya no puede mas
PO_MULTA=3        ; escribiendo la multa
PO_VA=4           ; se marcha
PB_LEY=1          ; po_b: ya le han saltado en esta persecucion
PB_FIN=2          ; al espabilar, se marcha
POE_1=156         ; esperas, en unidades de 4 fotogramas: la primera (25 s), tras una multa (30 s) y tras un esquinazo (22 s)
POE_MUL=187
POE_ESQ=137
POE_ROTO=25       ; lo que adelanta su salida cada cosa que rompe Odin (4 s)
PO_M=$BB80        ; 576 mascaras y sus 576 datos
PO_D=PO_M+576
PO_AB=16          ; filas del busto y de las piernas
PO_AP=12
PO_BUS=9          ; bustos: 0-1 corre a la derecha, 2-3 a la izquierda, 4 silba, 5-6 patidifuso, 7-8 multa
PO_PIE=12         ; piernas: 0-3, 4-7, 8-9 de pie, 10-11 flojas
.segment "BSS"
po_mul: .res 1
po_esq: .res 1
.segment "ZEROPAGE"
po_st: .res 1
po_c: .res 1      ; columna del mundo en que se pinta
po_s: .res 1
po_h: .res 1      ; y dieciseisavos de punto que ha andado de mas
po_y: .res 1      ; fila de los pies, con +64
po_f: .res 1      ; mira: 0 derecha, $80 izquierda
po_x: .res 2      ; su centro, en puntos
po_d: .res 1      ; distancia al patinador (255 = eso o mas)
po_ds: .res 1     ; y a que lado esta: 0 derecha, $80 izquierda
po_t: .res 1      ; fotogramas que le quedan al estado
po_p: .res 1      ; y parado, silbando
po_e: .res 1      ; lo que falta para que salga
po_q: .res 1      ; lo que le queda de persecucion, de dos en dos fotogramas
po_l: .res 1      ; lo que lleva muy lejos, tambien
po_r: .res 1      ; respiro para el que se acaba de levantar
po_g: .res 1      ; recarga del grito de G.RICH, de dos en dos
po_b: .res 1      ; bits PB_xxx
po_rec: .res 1    ; 1 = Iago ya ha recurrido
.segment "CODE"
po_init: stz po_mul
 stz po_esq
 stz po_st
 stz po_g
 stz po_rec
 lda #POE_1
 sta po_e
po_nada: rts
policia: lda modo
 bne po_nada
 lda frame
 lsr
 bcc :+
 lda po_g
 beq :+
 dec po_g
: lda po_st
 beq :+
 jmp po_hay
: lda frame
 and #3
 bne po_nada
 lda po_e
 beq :+
 dec po_e
 rts
: jmp po_sale
; ---- esta: donde, a que distancia y si el patinador acaba de pasar de un lado a otro
po_hay: ldx po_ds
 phx
 jsr po_mide
 pla
 eor po_ds
 bpl :+
 lda po_d
 cmp #60
 bcs :+
 lda st
 cmp #S_AIR
 beq po_ley
: lda po_st
 asl
 tax
 jmp (po_v-2,x)
po_v: .word p_corre,p_plof,p_multa,p_va
; le han saltado por encima
po_ley: lda po_st
 cmp #PO_MULTA
 bcs po_seva
 lda po_b
 bit #PB_FIN
 bne p_plof
 lsr
 bcs po_atur
 inc po_b
 lda msgp
 cmp #13
 bcs :+
 stz msgp
: ldx #TR_LEY
 jsr apunta
 lda msgp
 bne :+
 lda #20
 sta msgp
: lda #SFX_ESPECIAL
 jsr snd
po_atur: lda #50
 jmp po_plof
p_multa: dec po_t
 beq po_seva
 rts
; se marcha: al reves de como va el patinador (que si no, irian juntos) y, si esta parado, por el lado contrario al suyo
po_seva: ldx po_ds
 lda vabs
 cmp #16
 bcc :+
 ldx vxh
: txa
 and #$80
 eor #$80
 sta po_f
 lda #PO_VA
 sta po_st
 rts
p_va: sec
 lda po_c
 sbc cam
 inc
 cmp #41
 bcc :+
 stz po_st         ; ya no se le ve
 rts
: lda frame        ; ¿ha dado la vuelta?
 and #15
 bne :+
 lda vabs
 cmp #16
 bcc :+
 jsr po_seva
: lda vcru
 jsr po_anda
 bcc :+
 lda po_f
 eor #$80
 sta po_f
: rts
p_plof: lda enf    ; el patinador sigue desaparecido
 ora parp
 bne :+
 dec po_t
 beq :++
: lda po_b
 and #PB_FIN
 bne po_r1
 bra po_reloj
: lda po_b
 and #PB_FIN
 bne po_seva
 stz po_p
 lda #PO_CORRE
 sta po_st
 rts
; reloj de la persecucion: se acaba por tiempo, por distancia o porque se acaba la partida
po_reloj: lda frame
 lsr
 bcs po_r1
 dec po_q
 beq po_esqu
 ldx po_d
 inx
 beq :+
 stz po_l
 bra :++
: inc po_l
 lda po_l
 cmp #20
 bcs po_esqu
: lda t_min
 bne po_r1
 lda t_seg
 cmp #$11
 bcs po_r1
po_esqu: lda po_esq
 cmp #9
 bcs :+
 inc po_esq
: jsr po_500
 lda #SFX_COBRA
 jsr snd
 lda #1
 ldy po_q
 bne :+            ; no ha sido por tiempo
 ldy quien
 cpy #3
 bne :+
 lda #4
: jsr po_di
 lda #POE_ESQ
 sta po_e
po_fin: lda #PB_FIN
 tsb po_b
 lda #40
po_plof: sta po_t
 lda #PO_PLOF
 sta po_st
po_r1: rts

p_corre: jsr po_reloj
 lda po_st
 dec
 bne po_r1
 lda enf
 ora parp
 beq :+
 lda #30
 bra po_plof
: lda quien        ; G.RICH: en cuanto se le arrima, grita
 cmp #2
 bne :+
 lda po_g
 bne :+
 lda po_d
 cmp #42
 bcs :+
 lda #188
 sta po_g
 lda #SFX_GRITO
 jsr snd
 lda #2
 jsr po_di
 lda #75
 bra po_plof
: ldy #14          ; cuanto se le arrima: en el aire o en un rail, sin ponerse debajo
 lda st
 beq @suelo
 cmp #S_BAIL
 bne @aire
 lda #30           ; caido: espera a unos pasos, y deja un respiro al que se levanta
 sta po_r
@lejos: ldy #48
 bra @ve
@suelo: lda po_r
 beq :+
 dec po_r
 bra @lejos
: lda po_d         ; ---- ¿lo pilla?
 cmp #10
 bcs :+
 lda pyl
 sbc po_y          ; C=0: una de menos
 clc
 adc #20
 cmp #40
 bcs :+
 jmp po_multa
: lda ang          ; en lo empinado, que baje primero
 jsr absa
 cmp #6
 bcs @tubo
 ldy #0
@aire: lda vert
 beq @ve
@tubo: ldy #72
@ve: cpy po_d
 bcs @para
 lda vxh           ; si se le viene encima, se planta con la mano en alto: hay que saltarlo
 bmi :+
 beq @corre
 lda po_ds
 bpl @corre
 bra @para
: inc
 beq @corre
 lda po_ds
 bpl @para
@corre: lda po_p
 beq :+
 dec po_p
 rts
: lda po_ds        ; frenazo y media vuelta
 cmp po_f
 beq :+
 sta po_f
 lda #6
 sta po_p
 rts
: lda po_d         ; cuanto mas lejos, mas corre: a 45 puntos iguala al patinador (hasta su velocidad de crucero); de cerca le falta fuelle
 cmp #120
 bcc :+
 lda #120
: sta t0
 lsr
 lsr
 eor #$FF
 sec
 adc t0            ; 3/4 de la distancia
 ldx vabs
 cpx vcru
 bcc :+
 ldx vcru
: stx t0
 clc
 adc t0
 cmp #56+34        ; 3,5 puntos por fotograma, como poco
 bcs :+
 lda #56+34
: sbc #34          ; C=1, o casi
 jsr po_anda
 bcc @r
@para: lda po_p
 bne :+
 lda #SFX_SILBATO
 jsr snd
: lda #8
 sta po_p
@r: rts

; ---- multa
po_multa: lda quien
 dec
 bne :+
 lda po_rec
 bne :+
 inc po_rec        ; Iago recurre la primera: ni puntos ni caida
 lda #SFX_COBRA
 jsr snd
 lda #3
 jsr po_di
 lda #POE_MUL
 sta po_e
 jmp po_fin
: stz especial     ; lo pierde al caer; asi, cobrar no saca el aviso de que esta lleno, que taparia el de la multa
 jsr cobra         ; lo que llevara a medias, para el
 jsr ob_cifras
 sed
 sec
 lda puntos+1
 sbc #$10
 sta puntos+1
 lda puntos+2
 sbc #0
 sta puntos+2
 cld
 bcs :+
 stz puntos
 stz puntos+1
 stz puntos+2
: lda po_mul
 cmp #9
 bcs :+
 inc po_mul
: ldx #M_MULTA
 jsr cae
 lda #8            ; caida corta
 sta stt
 lda #POE_MUL
 sta po_e
 lda #45
 sta po_t
 lda #PO_MULTA
 sta po_st
 lda po_ds         ; un paso atras, para escribir
 bmi :+
 dec po_c
 lda #<-7
 bra :++
: inc po_c
 lda #7
: ldx #po_x
 jmp adds

.segment "LC"
; ---- le toca salir: por el borde contrario a la marcha, con el patinador en pie, tiempo por delante y camino limpio hasta el
po_sale: lda t_min
 bne :+
 lda t_seg
 cmp #$24
 bcc @x
: lda msgp
 cmp #13
 bcs @x
 lda st
 cmp #S_BAIL
 beq @x
 lda enf
 ora parp
 bne @x
 ldx pxh           ; y sitio por delante: con el tubo del final encima lo tendria de cara nada mas salir
 lda cam
 bit face
 bmi :+
 cpx #6
 bcs @x
 sec
 sbc #2
 bcc @x
 stz po_f
 bra :++
@x: rts
: cpx #1
 bcc @x
 clc
 adc #40
 bcs @x
 ldx #$80
 stx po_f
: sta po_c
 stz po_s
 inc               ; centro = columna*7 + 7
 ldx #7
 jsr mul
 sta po_x+1
 lda ma
 sta po_x
 jsr po_mide
 lda po_d
 cmp #255
 beq @x
 lsr
 lsr
 tay
 ldx po_x+1        ; el de mas a la izquierda de los dos
 lda po_x
 bit po_f
 bpl :+
 ldx pxh
 lda pxl
: stx t1
 jsr celda2
: jsr po_paso
 bcs @x
 dey
 bpl :-
 lda #PO_CORRE
 sta po_st
 lda #150
 ldy quien         ; a Tony Jauks, la mitad: no se decide a creerse que sea el
 cpy #3
 bne :+
 lsr
: sta po_q
 stz po_p
 stz po_l
 stz po_b
 lda #30
 sta po_r          ; un segundo largo sin multar: que de tiempo a verla
 lda #0
 jsr po_anda       ; que pise el suelo
 lda #SFX_SIRENA
 jsr snd
 lda #0
 jmp po_di

; gamberrada de Odin: 500 puntos, algo de especial, y la patrulla se entera
po_gam: lda po_e
 sec
 sbc #POE_ROTO
 bcs :+
 lda #0
: sta po_e
po_500: sed
 clc
 lda puntos+1
 adc #5
 sta puntos+1
 lda puntos+2
 adc #0
 sta puntos+2
 cld
 bcc :+
 lda #$99
 sta puntos
 sta puntos+1
 sta puntos+2
: lda #12
 jmp mas_esp
po_r2: rts
; mensaje A (0-4), si no hay a la vista otro que mande mas
po_di: ldy msgp
 cpy #13
 bcs po_r2
 tax
 lda #30
 sta msgp
 lda po_ml,x
 ldy po_mh,x
 jmp ob_di2

; ¿pasa por la celda Y (de p0 y p1)? C=1: no, que es un foso, una cuesta de mas de 50 grados o un muro. Un bordillo de hasta 8 filas si lo sube
po_paso: lda (p0),y
 cmp #FOSO
 bcs @r
 lda (p1),y
 adc #10
 cmp #21
 bcc @r
 cmp #127+10
 bne @n
 iny
 lda (p0),y
 dey
 sec
 sbc (p0),y
 clc
 adc #8
 cmp #17
@r: rts
@n: sec
 rts

; anda A dieciseisavos de punto hacia donde mira. C=1: no puede (foso o pared) y no se ha movido
po_anda: sta t2
 sec
 lda po_x
 sbc #10
 tay
 lda po_x+1
 sbc #0
 sta t1
 tya
 jsr celda2
 ldy #5            ; lo que hay 10 puntos por delante de su centro
 ldx #0
 bit po_f
 bpl :+
 ldy #0
 dex
: jsr po_paso
 bcs @no
 lda t2
 adc po_h
 tay
 and #15
 sta po_h
 tya
 lsr
 lsr
 lsr
 lsr
 inx
 beq @iz
 clc
 pha
 adc po_x
 sta po_x
 bcc :+
 inc po_x+1
 clc
: pla
 adc po_s
@d: cmp #7
 bcc :+
 sbc #7
 inc po_c
 bra @d
: sta po_s
 ldy #3
 bra @y
@iz: eor #$FF
 sec
 pha
 adc po_x
 sta po_x
 bcs :+
 dec po_x+1
: sec
 pla
 adc po_s
 bpl :++
: dec po_c
 clc
 adc #7
 bmi :-
: sta po_s
 ldy #2
@y: lda (p0),y
 sta po_y
 clc
@no: rts

.segment "CODE"
; po_d = distancia, po_ds = lado
po_mide: stz po_ds
 sec
 lda pxl
 sbc po_x
 sta po_d
 lda pxh
 sbc po_x+1
 bcs :+
 ldx #$80
 stx po_ds
 eor #$FF
 tax
 lda po_d
 eor #$FF
 sta po_d
 txa
: beq :+
 lda #255
 sta po_d
: rts

.segment "LC"
; ---- dibujo: busto y piernas, dos columnas sin desplazar. En los bordes de la pantalla, solo la que se ve
po_dibuja: ldx po_st
 bne :+
@x: rts
: sec
 lda po_c
 sbc cam
 sta scol
 inc
 cmp #41
 bcs @x
 lda po_y
 and #$FE
 sbc #64           ; C=0: una menos, la ultima fila que mancha
 sta t3
 sbc #PO_AB+PO_AP-1
 sta t2
 lda page          ; manchar
 beq :+
 lda #40
: clc
 adc scol
 tay
 lda scol
 cmp #40
 bcs :+
 jsr ob_sucia
: iny
 lda scol
 cmp #39
 beq :+
 jsr ob_sucia
: cpx #PO_VA       ; ---- pose
 beq @anda
 cpx #PO_CORRE
 bne @quieto
 lda po_p
 beq @anda
@quieto: lda frame
 lsr
 lsr
 lsr
 txa
 rol
 tax
 ldy po_tp-2,x
 lda po_tb-2,x
 bra @pinta
@anda: lda po_s    ; paso: el de cada media columna
 cmp #4
 lda po_c
 rol
 and #3
 bit po_f
 bpl :+
 eor #7
: tay
 and #1
 cpy #4
 bcc @pinta
 ora #2
@pinta: phy
 pha
 lda pgx
 sta po_i1+1
 lda scol
 sta po_i2+1
 bmi @bi
 cmp #39
 bne @en
 ldy #po_i4-po_i3  ; por la derecha solo asoma la primera columna
 .byte $2C
@bi: ldy #0
 lda #$80          ; bra: saltarse la otra
 ldx #8
 jsr po_tapa
@en: plx
 ldy #PO_AB
 jsr po_trozo
 pla
 clc
 adc #PO_BUS
 tax
 ldy #PO_AP
 jsr po_trozo
 lda scol
 inc
 beq :+
 cmp #40
 bne :++
: lda #$B2         ; lda (d0)
 ldx #d0
 ldy #0
 jsr po_tapa
 lda #$B1          ; lda (d0),y
 ldx #d0
 ldy #po_i4-po_i3
 jsr po_tapa
: VPOLL
 rts
po_tapa: sta po_i3,y
 sta po_i5,y
 txa
 sta po_i3+1,y
 sta po_i5+1,y
 rts
; trozo X, de Y filas, desde la fila t2 (que avanza y es siempre par)
po_trozo: sty t4
 sec
 lda po_ol,x
 sbc t2
 tay
 sta po_m0+1
 sta po_n0+1
 lda po_oh,x
 sbc #0
 sta po_m0+2
 sta po_n0+2
 tax
 tya
 clc
 adc #<576
 sta po_o0+1
 sta po_q0+1
 txa
 adc #>576
 sta po_o0+2
 sta po_q0+2
 tya
 clc
 adc t4
 sta po_m1+1
 sta po_n1+1
 tay
 txa
 adc #0
 sta po_m1+2
 sta po_n1+2
 tax
 tya
 clc
 adc #<576
 sta po_o1+1
 sta po_q1+1
 txa
 adc #>576
 sta po_o1+2
 sta po_q1+2
 ldx t2
 txa
 clc
 adc t4
 sta t2
 sta po_i7+1
 ldy #1
 clc
po_i0: lda hloP,x   ; 109 ciclos cada dos filas. (d0) sin indice es la primera columna; con Y=1, la segunda
po_i2: adc #0
 sta d0
 lda hhiP,x
po_i1: eor #0
 sta d0+1
po_i3: lda (d0)
po_m0: and $FFFF,x
po_o0: ora $FFFF,x
 sta (d0)
po_i4: lda (d0),y
po_m1: and $FFFF,x
po_o1: ora $FFFF,x
 sta (d0),y
 inx               ; de una fila par a la siguiente solo hay 1 KB
 lda d0+1
 ora #4
 sta d0+1
po_i5: lda (d0)
po_n0: and $FFFF,x
po_q0: ora $FFFF,x
 sta (d0)
po_i6: lda (d0),y
po_n1: and $FFFF,x
po_q1: ora $FFFF,x
 sta (d0),y
 inx
po_i7: cpx #0
 bcc po_i0
 rts
.assert po_i4-po_i3=10 && po_i6-po_i5=10,error,"los saltos de po_tapa"
po_tb: .byte 4,4,5,6,7,8           ; busto y piernas de los estados quietos, dos dibujos que se turnan
po_tp: .byte 8,9,10,11,8,8
po_ol: .repeat PO_BUS,I
 .byte <(PO_M+I*PO_AB*2)
 .endrepeat
 .repeat PO_PIE,I
 .byte <(PO_M+PO_BUS*PO_AB*2+I*PO_AP*2)
 .endrepeat
po_oh: .repeat PO_BUS,I
 .byte >(PO_M+I*PO_AB*2)
 .endrepeat
 .repeat PO_PIE,I
 .byte >(PO_M+PO_BUS*PO_AB*2+I*PO_AP*2)
 .endrepeat
po_ml: .byte <po_t0,<po_t1,<po_t2,<po_t3,<po_t4
po_mh: .byte >po_t0,>po_t1,>po_t2,>po_t3,>po_t4
po_t0: .byte "{OJO, QUE VIENE LA LOCAL!",0
po_t1: .byte "LE DAS ESQUINAZO: +500",0
po_t2: .byte "{G.RICH PEGA UN GRITO!",0
po_t3: .byte "IAGO RECURRE LA MULTA",0
po_t4: .byte "}ERES Tu? ANDA, TIRA: +500",0
