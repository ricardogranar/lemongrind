; ===== MARCADOR ===== hud_init (partida nueva, tras sk_init, tr_init y ob_init) | hud (cada fotograma, despues de dibujar)
; Solo se escribe lo que ha cambiado. Los fotogramas pares miran lo de arriba y los impares el combo; si sobra tiempo (hl), las dos cosas.
; El nombre del truco nunca se ve a medias: se escribe entero en la pagina oculta y, al fotograma siguiente, en la otra. Lo demas va a la vez en
; las dos, y las cifras que cambian juntas se pintan juntas.
; Arriba  (filas 0-14; la 15 queda negra): puntos 0-5 | lo que se persigue 8-14 | tiempo 18-21 | especial 24-33 | cinco objetivos 35-39
; Abajo   (filas 160-191): nombre del truco 1-27 | combo por multiplicador 29-38 | aguja y escala del equilibrio 9-31, solo cuando hace falta
; En el pique, SUPERA es el combo que hay que superar y a la derecha van las letras del que juega.
.ifndef P_MENUS   ; mientras recursos.py no traiga los paquetes de los menus, solo los huecos: asi el proyecto compila igual
.segment "CODE"
hud_init: rts
hud: rts
.else
E_ESC=9           ; columna de la escala
MAXN=27           ; letras del nombre
hb=$00            ; 10: cifras a punto de salir (volatil)
hl=$0D            ; 1 = este fotograma va sobrado
hf=$0E
.segment "BSS"
hvar:             ; empiezan a $FF: "nada pintado"
h_pun: .res 3
h_seg: .res 1
h_ev: .res 1
h_br: .res 1      ; destello del especial lleno
h_obj: .res 1
h_cha: .res 1
h_rot: .res 1
h_eq: .res 1      ; columna de la aguja
h_me: .res 1      ; meta a la vista
HV1=*-hvar
h_com: .res 10    ; combo: lo que hay pintado
HV2=*-hvar
h_esp: .res 1     ; barra: puntos llenos, los que tendria que haber, casilla del borde y puntos en ella
h_tar: .res 1
h_ec: .res 1
h_ef: .res 1
h_oi: .res 1      ; objetivos y cifras de la meta que faltan por pintar
h_mei: .res 1
h_mu: .res 1      ; habia combo
h_ct: .res 1      ; fotogramas que queda a la vista lo cobrado
h_np: .res 1      ; nombre: paginas en las que falta escribirlo,
h_ml: .res 1      ; hasta donde puede haber letras,
h_ln: .res 1      ; su largo
h_mt: .res 1      ; y fotogramas que le quedan
h_es: .res 1      ; escala del equilibrio: parejas de casillas a la vista, del centro hacia fuera
p_bo: .res 1      ; fotogramas en el suelo con los dos botones apretados: a los 35, pausa
HVN=*-hvar
h_msn: .res 1
h_mp: .res 2
h_pc: .res 3      ; puntos al empezar el combo
p_fr: .res 1      ; reloj: fotogramas del segundo
p_cta: .res 1     ; cuenta atras
p_sal: .res 1     ; por que se acaba: 0 tiempo, 1 repetir, 2 salir
p_ex: .res 1

; ---- casillas de 7x8 en las dos paginas: X = signo, Y = columna. Conservan X e Y. F = primera fila de pantalla; D = 1 si se salta la fila 0 de la
; fuente, que es aire: asi arriba quedan una fila negra entre renglones y otra entre las cifras y el cielo de los parques claros
.macro CAS nom,F,alto,D
nom:
.repeat 8-D,R
 lda FU0+(R+D)*NFU,x
 .repeat alto,K
 sta HR F+alto*R+K,$2000,y
 sta HR F+alto*R+K,$4000,y
 .endrepeat
.endrepeat
 rts
.endmacro
.segment "LC"
CAS h1p,0,1,1     ; filas 0-6
CAS h1a,8,1,1     ; filas 8-14
CAS h1e,184,1,0   ; filas 184-191
CAS h2a,1,2,1     ; filas 1-14
CAS h2b,160,2,0   ; filas 160-175
; dos cifras BCD (A) en alto doble arriba, columnas Y e Y+1
h2cif: pha
 lsr
 lsr
 lsr
 lsr
 ora #'0'
 tax
 jsr h2a
 iny
 pla
 and #15
 ora #'0'
 tax
 jmp h2a
; (p0) = 3 BCD -> hb..hb+6 = "123.456" con blancos delante. hf = $20 (blanco) hasta la primera cifra que no sea 0; luego $30
.macro CIF n,alta
.if alta
 lda (p0),y
 lsr
 lsr
 lsr
 lsr
.else
 lda (p0),y
 and #15
.endif
 beq *+4
 stx hf
 ora hf
 sta hb+n
.endmacro
hnumax: sta p0
 stx p0+1
hnum: lda #' '
 sta hf
 ldx #'0'
 ldy #2
 CIF 0,1
 CIF 1,0
 dey
 CIF 2,1
 cpx hf            ; '.' solo si ya han salido cifras
 beq *+5
 lda #' '
 .byte $2C
 lda #'.'
 sta hb+3
 CIF 4,0
 dey
 CIF 5,1
 stx hf            ; la ultima sale siempre
 CIF 6,0
 rts

; ---------------- aguja del equilibrio (filas 176-183): 5 filas y dos columnas, con las tablas de desplazamiento de los sprites
h_aguja: lda equi
 bne :+
 lda h_eq
 bmi @r
 jsr h_borra
 lda #$FF
 sta h_eq
@r: rts
: clc
 adc #100          ; 0-200 -> casilla y decimas
 ldx #$50+E_ESC-1
 sec
: inx
 sbc #10
 bcs :-
 adc #10
 tay
 lda @des,y
 clc
 adc #>SHT
 sta p0+1
 stz p0
 cpx h_eq
 beq :+
 jsr h_borra
 stx h_eq
:
.repeat 5,R
 ldy #.ident(.sprintf("AGU%d",R))
 lda (p0),y
 sta $2300+(R+1)*$400,x
 sta $4300+(R+1)*$400,x
 ldy #.ident(.sprintf("AGU%d",R))+$80
 lda (p0),y
 sta $2301+(R+1)*$400,x
 sta $4301+(R+1)*$400,x
.endrepeat
 rts
@des: .byte 0,1,1,2,3,3,4,5,5,6
h_borra: phx
 ldx h_eq
 bmi :+
.repeat 5,R
 stz $2300+(R+1)*$400,x
 stz $4300+(R+1)*$400,x
 stz $2301+(R+1)*$400,x
 stz $4301+(R+1)*$400,x
.endrepeat
: plx
 rts
AGU0=$7F
AGU1=$3E
AGU2=$3E
AGU3=$1C
AGU4=$08
; la escala se abre desde el centro al empezar a equilibrarse y se recoge al acabar: tres parejas por fotograma
h_escala: ldx h_es
 lda equi
 beq :+
 cpx #12
 bcs @r
 bra :++
: txa
 beq @r
: jsr @u
 jsr @u
@u: ldx h_es
 lda equi
 beq @q
 cpx #12
 bcs @r
 inc h_es
 lda #'='          ; centro, rayado y topes
 cpx #3
 bcc @p
 lda #'`'
 cpx #10
 bcc @p
 lda #'#'
 bra @p
@q: dex
 bmi @r
 stx h_es
 lda #' '
@p: stx t0
 tax
 lda #E_ESC+11
 clc
 adc t0
 tay
 jsr h1e
 lda #E_ESC+11
 sec
 sbc t0
 tay
 jmp h1e
@r: rts

; ---------------- nombre del truco. Vuelve con Z=0 si ha escrito
.macro NOMB nom,base ; casillas Y..0 en una pagina, unos 130 ciclos cada una
nom: ldx #' '
 cpy h_ln
 bcs :+
 lda (p0),y
 tax
:
.repeat 8,R
 lda FU0+R*NFU,x
 sta HR 160+2*R,base+1,y
 sta HR 161+2*R,base+1,y
.endrepeat
 dey
 bpl nom
 rts
.endmacro
NOMB nomb0,$2000
NOMB nomb1,$4000
h_nom: lda msgn
 cmp h_msn
 beq @s
 sta h_msn         ; nuevo
 lda msg
 sta h_mp
 lda msg+1
 sta h_mp+1
 jsr @p0
 ldy #0
: lda (p0),y
 beq :+
 iny
 cpy #MAXN
 bcc :-
: sty h_ln
 lda #60           ; 2,4 s
 sta h_mt
@dos: lda #2
 sta h_np
@s: lda h_np
 beq @cad
 jsr @p0
 ldy h_ln
 cpy h_ml          ; h_ml no baja hasta que las dos paginas estan al dia
 bcc :+
 sty h_ml
: ldy h_ml
 dey
 bmi :++
 lda page
 bne :+
 jsr nomb0
 bra :++
: jsr nomb1
: dec h_np
 bne :+
 lda h_ln
 sta h_ml
: lda #1
 rts
@cad: lda mult      ; caduca si no hay combo en marcha
 bne @no
 lda h_ml
 beq @no
 dec h_mt
 bne @no
 stz h_ln
 bra @dos
@no: lda #0
 rts
@p0: lda h_mp
 sta p0
 lda h_mp+1
 sta p0+1
 rts

.segment "CODE"
hud: VPOLL
 ldx #0            ; el segundo campo empieza por el retrazo: si aun no ha acabado, quedan mas de 12.000 ciclos
 lda vcnt
 beq :+
 dec
 bne :++
 lda vlast
 bmi :++
: inx
: stx hl
 lda p_cta
 beq :+
 jsr h_cuenta
 stz hl
: jsr h_aguja
 jsr h_nom
 beq :+
 lda hl            ; un fotograma justo con nombre nuevo: lo demas, luego
 bne :+
 rts
: jsr h_escala
 lda hl
 bne :+
 lda frame
 lsr
 bcc h_arr
 jmp h_mar
: jsr h_arr
 jmp h_mar

; ---------------- arriba: puntos, tiempo, especial, objetivos y meta; en cuanto algo cambia, lo demas espera
h_arr: ldx #2      ; puntos, las seis cifras de una vez
 stz hf
@p: lda puntos,x
 cmp h_pun,x
 beq :+
 sta h_pun,x
 inc hf
 ldy @col,x
 phx
 jsr h2cif
 plx
: dex
 bpl @p
 lda hf
 bne @x
 lda modo          ; ---- tiempo
 cmp #1
 beq h_esb
 lda t_seg
 ldy t_min
 bne @v
 cmp #$11
 bcs @v
 ldy p_fr          ; los diez ultimos, parpadeando
 cpy #8
 bcs @v
 lda #$FF
@v: cmp h_seg
 beq h_esb
 sta h_seg
 ldy #20
 cmp #$FF
 bne :+
 ldx #' '
 jsr h2a
 iny
 jmp h2a
: jsr h2cif
 lda t_min
 ldy #18
 ora #'0'
 tax
 jmp h2a
@x: rts
@col: .byte 4,2,0

h_esb: lda especial ; ---- barra del especial: crece o mengua una casilla cada vez
 cmp h_ev
 beq :+
 sta h_ev
 ldx #180
 jsr mul
 sta h_tar         ; 0-70
: lda h_tar
 cmp #70
 beq :+
 ldx h_br          ; ya no esta lleno: quitar el destello
 bmi :+
 lda #$FF
 sta h_br
 lda #7
 jsr h_bar
 lda h_tar
: cmp h_esp
 beq @q
 ldx h_ec
 bcs @s
 lda h_esp         ; baja
 sbc h_tar         ; C=0: uno menos
 inc
 sta t0
 lda h_ef
 bne :+
 dex
 lda #7
: sta h_ef
 cmp t0
 bcc :+
 lda t0
: eor #$FF
 inc
 bra @m
@s: sbc h_esp      ; sube
 sta t0
 lda h_ef
 cmp #7
 bne :+
 inx
 lda #0
: sta h_ef
 eor #7
 cmp t0
 bcc @m
 lda t0
@m: stx h_ec
 pha
 clc
 adc h_ef
 sta h_ef
 pla
 clc
 adc h_esp
 sta h_esp
 lda h_ef
 bra h_bar
@q: cmp #70        ; lleno: un destello la recorre
 bne h_obs
 ldx h_br
 bmi :+
 lda #7
 jsr h_bar
: ldx h_br
 inx
 cpx #10
 bcc :+
 ldx #0
: stx h_br
 lda #2
; casilla X de la barra con A puntos
h_bar: pha
 txa
 clc
 adc #24
 tay
 pla
 ora #$18
 tax
 jmp h1a

h_obs: lda modo    ; ---- objetivos: una casilla cada vez
 bne h_met
 lda obj_hechos
 eor h_obj
 sta t0
 lda n_chapas
 eor h_cha
 tsb t0
 lda n_rotos
 eor h_rot
 ora t0
 beq :+
 lda obj_hechos
 sta h_obj
 lda n_chapas
 sta h_cha
 lda n_rotos
 sta h_rot
 lda #5
 sta h_oi
: ldy h_oi
 beq h_met
 dec h_oi
 dey
 lda obj_hechos
 and hbit,y
 beq :+
 ldx #']'
 bra @p
: ldx #$5C
 cpy #2
 bcc @p
 cpy #4
 beq @p
 lda n_chapas-2,y  ; n_chapas y n_rotos van seguidas
 ora #'0'
 tax
@p: tya
 clc
 adc #35
 tay
 jmp h1a
hbit: .byte 1,2,4,8,16

h_met: lda modo
 cmp #1            ; en el modo libre no se persigue nada
 beq @x
 lda h_me          ; ---- que se persigue: 0 puntos, 1 locos, 2 jurado, 3 record, 4 (pique) el combo del otro, 5 nada
 bmi @c            ; el primer fotograma
 lda frame
 and #14
 bne @d
@c: jsr h_cual
 cmp h_me
 beq @d
 sta h_me
 lda #7
 sta h_mei
@d: ldy h_mei      ; una letra y una cifra cada vez
 beq @x
 dec h_mei
 lda h_me
 cmp #5
 bcs @b
 jsr h_cifra
 jsr hnumax
 ldy h_mei
 ldx hb,y
 .byte $2C
@b: ldx #' '
 lda h_mei
 clc
 adc #8
 tay
 jsr h1a
 lda h_me          ; *7
 asl
 asl
 asl
 sec
 sbc h_me
 clc
 adc h_mei
 tax
 lda h_pal,x
 tax
 jmp h1p
@x: rts
h_pal: .byte "META   LOCOS  JURADO ReCORD SUPERA        "

; ---------------- combo por multiplicador; al acabar, lo cobrado un rato
h_mar: lda mult
 beq @no
 ldx h_mu
 bne :+            ; empieza: con cuantos puntos
 sta h_mu
 lda #45           ; lo cobrado se vera 3,6 s
 sta h_ct
 ldx #2
@g: lda puntos,x
 sta h_pc,x
 dex
 bpl @g
: lda #<combo
 ldx #>combo
 jsr hnumax
 lda #'^'
 sta hb+7
 lda mult
 lsr
 lsr
 lsr
 lsr
 beq :+
 ora #'0'
 sta hb+8
 lda mult
 and #15
 ora #'0'
 bra @u
: lda mult
 ora #'0'
 sta hb+8
 lda #' '
@u: sta hb+9
@cmp: ldx #9       ; todo lo que haya cambiado, de una vez: a medias se leen cifras que no son
@l: lda hb,x
 cmp h_com,x
 beq :+
 sta h_com,x
 stx t1
 ldy h_col,x
 tax
 jsr h2b
 ldx t1
: dex
 bpl @l
 rts
@no: lda h_mu      ; se acaba de terminar: ¿cobrado o perdido?
 beq :+
 stz h_mu
 lda puntos
 eor h_pc
 bne :+
 lda puntos+1
 eor h_pc+1
 bne :+
 lda puntos+2
 eor h_pc+2
 bne :+
 stz h_ct
: lda h_ct
 beq @v
 lda frame
 lsr
 bcc :+
 dec h_ct
:
.ifdef ultimo
 lda #<ultimo
 ldx #>ultimo
.else
 lda #<puntos
 ldx #>puntos
.endif
 jsr hnumax
 lda #']'
 sta hb+7
 lda #' '
 sta hb+8
 bra @u
@v: lda h_com      ; ¿ya esta todo en blanco?
 ldx #9
: ora h_com,x
 dex
 bne :-
 eor #' '
 beq @y
 ldx #9
 lda #' '
: sta hb,x
 dex
 bpl :-
 jmp @cmp
@y: rts
h_col: .byte 29,30,31,32,33,34,35,36,37,38

; que se persigue -> A
h_cual: lda modo
 beq :+
 lda pq_meta       ; el que abre la ronda no persigue nada
 ora pq_meta+1
 ora pq_meta+2
 beq @n
 lda #4
 rts
: lda obj_hechos
 lsr
 lda #0
 bcc @r
 lda parque        ; en la verbena, entre medias esta el jurado
 cmp #5
 bne :+
 jsr jur_cmp
 lda #2
 bcc @r
: lda obj_hechos
 and #2
 beq @l
 lda parque        ; todo hecho: la marca del parque, mientras vaya por delante
 jsr drec
 jsr pcmp
 lda #3
 bcc @r
@n: lda #5
@r: rts
@l: inc
 rts
; C=1 si puntos >= jurado, o que los 3 BCD de A/X (pcm con C=0: si son mas)
jur_cmp: lda #<jurado
 ldx #>jurado
pcmp: sec
pcm: sta p0
 stx p0+1
 ldy #0
 ldx #3
: lda puntos,y
 sbc (p0),y
 iny
 dex
 bne :-
 rts
jurado: .byte 0,0,$04
; direccion de la cifra que se persigue, A -> A/X
h_cifra: cmp #2
 bcs @j
 lsr               ; ob_umb + parque*6 + 3 si es la de locos
 lda parque
 rol
 sta t0
 asl
 adc t0
 adc #<ob_umb
 ldx #>ob_umb
 bcc :+
 inx
: rts
@j: bne @q
 lda #<jurado
 ldx #>jurado
 rts
@q: cmp #4
 beq :+
 lda parque
 jmp drec
: lda #<pq_meta
 ldx #>pq_meta
 rts
.ifndef ob_umb
ob_umb: .byte 0,$50,0,0,0,2,0,$80,0,0,0,3,0,$20,1,0,$50,4,0,$80,1,0,$50,6,0,$50,2,0,0,9,0,0,4,0,0,$15
.endif

; partida o turno nuevos
hud_init: lda $C054 ; main.s empieza a dibujar en la 2: que se vea la 1
 lda #3
 sta tpag
 stz tcol
 stz tfil
 lda #0
 ldx #40
 ldy #16
 jsr trec
 lda #160
 sta tfil
 lda #0
 ldx #40
 ldy #32
 jsr trec
 ldx #HVN-1
: lda #0
 cpx #HV2
 bcs :+
 lda #' '
 cpx #HV1
 bcs :+
 lda #$FF
: sta hvar,x
 dex
 bpl :--
 stz p_sal
 lda #250
 sta p_ex
 lda #25
 sta p_fr
 lda #64           ; tres, dos, uno y ya: 32 fotogramas
 sta p_cta
 lda #<hs_fijo
 ldx #>hs_fijo
 jsr txt
 ldx modo
 lda @min,x
 sta t_min
 lda @seg,x
 sta t_seg
 lda msgn          ; durante la cuenta atras, un recordatorio
 inc
 sta h_msn
 lda #<hs_mando
 ldy #>hs_mando
 cpx #1
 bne :+
 lda #<hs_salir
 ldy #>hs_salir
: sta msg
 sty msg+1
 lda modo
 dec
 beq @r
 ldx #':'
 ldy #19
 jsr h2a
 lda modo
 beq @b
 ldx pq_t          ; pique: las letras del que juega
 lda pq_l,x
 sta t0
 ldx #3
: phx
 cpx t0
 lda lija,x
 bcc :+
 lda #'-'
: pha
 txa
 clc
 adc #35
 tay
 plx
 jsr h1p
 plx
 dex
 bpl :--
 ldx #'J'
 iny
 jsr h1a
 lda pq_t
 clc
 adc #'1'
 tax
 iny
 jmp h1a
@r: ldx #4         ; libre
: phx
 lda @lib,x
 pha
 txa
 clc
 adc #17
 tay
 plx
 jsr h2a
 plx
 dex
 bpl :-
 lda #<hs_lib
 ldx #>hs_lib
 jmp txt
@lib: .byte "LIBRE"
@b: lda #<hs_bar
 ldx #>hs_bar
 jsr txt
 ldx parque        ; lo que ya se cumplio otro dia no se vuelve a anunciar
 lda hechos,x
 sta obj_hechos
 rts
@min: .byte 2,0,0
@seg: .byte 0,0,$20
lija: .byte "LIJA"
hs_fijo: .byte 1,24,7,6,10,$18,1,24,0,"ESPECIAL",0 ; la barra antes: su fila de aire pisa la ultima del rotulo
hs_bar: .byte 1,35,0,"$%&*@",0
hs_lib: .byte 1,7,4,"ESC:PAUSA",0
hs_mando: .byte "SALTO: ESPACIO  TRUCO: X",0
hs_ult: .byte "{uLTIMO COMBO!",0
hs_salir: .byte "ESC O DOS BOTONES: PAUSA",0

; ---- cuenta atras: 3, 2, 1 y YA sobre el campo, en la pagina oculta (como un sprite: deja manchadas sus columnas)
h_cuenta: lsr
 lsr
 lsr
 lsr
 beq :+
 ora #'0'
 tax
 lda #16
 bra gordo
: ldx #'Y'
 lda #13
 jsr gordo
 ldx #'A'
 lda #20
; signo X, siete veces mayor, en la columna A del campo, con su cerco negro
gordo: dec
 sta scol
 ldy page
 beq :+
 clc
 adc #40
: tay
 txa
 clc
 adc #<FU0
 sta p1
 lda #>FU0
 adc #0
 sta p1+1
 ldx #8
@d: lda #0
 sta dmin,y
 lda #108
 cmp dmax,y
 bcc :+
 sta dmax,y
: iny
 dex
 bne @d
 stz hb
 lda #56
 sta srow
@f: lda (p1)       ; una fila de la letra -> 7 octetos
 ldx #6
 bra :+
@pie: lda #0       ; y cuatro negras debajo
 ldx #4
: stx sh
 ldx #1
@e: lsr
 tay
 lda #0
 bcc :+
 lda #$7F
: sta hb,x
 tya
 inx
 cpx #8
 bne @e
@g: ldx srow
 inc srow
 lda hloP,x
 clc
 adc scol
 sta d3
 lda hhiP,x
 eor pgx
 sta d3+1
 ldy #7
: lda hb,y
 sta (d3),y
 dey
 bpl :-
 dec sh
 bne @g
 lda p1
 clc
 adc #NFU
 sta p1
 bcc :+
 inc p1+1
: VPOLL
 lda srow
 cmp #104
 bcc @f
 beq @pie
 rts

; ---- cada fotograma, tras `input`. A: 0 = se juega; 1 = todo quieto (cuenta atras); negativo = se acabo (llamar a `resumen`)
partida: lda ikey
 cmp #$1B
 beq @pau
 lda ibtn          ; en el suelo y sin nada a medias (como mucho, el manual que sale solo), los dos botones un rato: pausa sin soltar la palanca
 cmp #3
 bne @no
 lda mult
 cmp #2
 bcs @no
 lda st            ; S_ROLL = 0
 bne @no
 inc p_bo
 lda p_bo
 cmp #35
 bcc @sig
@pau: jsr pausa
 lda p_sal
 beq @no
 lda #$80
 rts
@no: stz p_bo
@sig: lda p_cta
 beq @jue
 dec
 dec
 sta p_cta
 and #15
 cmp #14
 bne :+
 lda p_cta
 cmp #15
 lda #SFX_TIEMPO
 bcs @s
 lda #SFX_COBRA
@s: jsr snd
: lda #1
 rts
@jue: lda modo
 cmp #1
 beq @si           ; libre: sin reloj
 lda t_seg
 ora t_min
 beq @ago
 dec p_fr
 bne @si
 lda #25
 sta p_fr
 sed
 lda t_seg
 sec
 sbc #1
 cld
 bcs :+
 dec t_min
 lda #$59
: sta t_seg
 ldx t_min
 bne @si
 cmp #$11
 bcs @si
 tax               ; 0:00 con un combo en marcha
 bne :+
 lda mult
 beq :+
 lda #<hs_ult
 sta msg
 lda #>hs_ult
 sta msg+1
 inc msgn
: lda #SFX_TIEMPO
 jsr snd
@si: lda #0
 rts
@ago: lda p_ex     ; a cero: se deja acabar el combo que este en marcha (10 s como mucho), con el reloj parpadeando
 beq @cob
 dec p_ex
 and #15
 sta p_fr
 lda st
 cmp #S_ROLL
 bne @si
 lda mult
 bne @si
@cob: jsr cobra    ; lo que quede a medias se cobra (nada, si se ha caido), y se miran las dos cifras: `objetos` mira una por fotograma
 jsr ob_cifras
 inc frame
 jsr ob_cifras
@fin: lda #$80
 rts
.endif
