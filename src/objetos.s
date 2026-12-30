; ===== OBJETOS Y OBJETIVOS: chapas, cosas que se rompen, el gato, las zonas y los 5 objetivos del parque =====
; Entradas: tabla del nivel en OBJS (tipo, x (2), base+64, dato, libre). Se usan hasta 42. ob_init la completa: bit 7 del tipo = ya recogido
; o roto; sexto octeto = columna del mundo; en lo que se rompe, 5 bits altos de la x = sitio de su copia. Los nombres de las zonas van detras
; del ultimo objeto, acabados en 0.
; Romper algo = cambiar las 7 filas de encima de la base y el TOP de cada columna por lo que hay en la auxiliar $BF00 (8 octetos por columna,
; 32 columnas en total): alli esperan los cascotes y alli se queda lo de antes. Repetir el cambio lo arregla, asi que ob_init sirve
; tanto con el parque recien cargado como para volver a empezar sin leer el disco.
; Para otros modulos: obj_hechos (ob_init lo borra; para no repetir avisos de otras partidas, ponerlo despues), ob_avisos (mismos bits:
; objetivos recien cumplidos; el marcador apaga con trb el que ya ha enseñado), ob_ml/ob_mh (textos; el nombre empieza en +12),
; ob_umb (cifras: por parque, PUNTOS y PUNTOS DE LOCOS, 3 octetos BCD cada una).
A_COPIA=$BF00
NCER=8            ; objetos a la vista a la vez
NTRO=3            ; trozos en el aire
.segment "BSS"
obv:
obj_hechos: .res 1
n_chapas: .res 1  ; seguidos: ob_cuenta los indexa
n_rotos: .res 1
ob_avisos: .res 1
ob_ncer: .res 1
ob_tv: .res NTRO  ; vida de cada trozo
OBV=*-obv
ob_cer: .res NCER ; desplazamientos en OBJS de los que estan cerca
ob_i: .res 1
ob_j: .res 1
ob_fin: .res 1    ; objetos*6
ob_zona: .res 1   ; ultima zona anunciada
ob_ts: .res 1     ; dibujo de los trozos
ob_tx: .res NTRO  ; columna del mundo
ob_tu: .res NTRO  ; punto dentro de la columna, 0-6
ob_ty: .res NTRO  ; fila de campo
ob_vx: .res NTRO
ob_vy: .res NTRO
.include "objetos.inc"    ; S_xxx, SO_xxx, ob_sl, ob_sh, ob_trz, ob_casc (tools/objetos_sprites.py)
.segment "DATA"
ob_neg: .byte 0   ; 1 = chapas y gato en negro (parques de dia)
ob_umb: .byte 0,$50,0, 0,$50,$04        ; 5.000 y 45.000
 .byte 0,0,$01, 0,0,$06                 ; 10.000 y 60.000
 .byte 0,$50,$01, 0,$50,$06             ; 15.000 y 65.000
 .byte 0,$50,$01, 0,0,$07               ; 15.000 y 70.000
 .byte 0,0,$02, 0,0,$09                 ; 20.000 y 90.000
 .byte 0,$50,$02, 0,0,$10               ; 25.000 y 100.000 (el jurado, en hud.s, tiene que quedar entre las dos)
ob_bit: .byte 1,2,4,8,16
ob_ml: .byte <ob_m0,<ob_m1,<ob_m2,<ob_m3,<ob_g0,<ob_g1,<ob_g2,<ob_g3,<ob_g4,<ob_g5   ; el gato, uno por parque
ob_mh: .byte >ob_m0,>ob_m1,>ob_m2,>ob_m3,>ob_g0,>ob_g1,>ob_g2,>ob_g3,>ob_g4,>ob_g5
ob_cl: .byte <ob_mc,<ob_mr,<ob_mo
ob_ch: .byte >ob_mc,>ob_mr,>ob_mo
ob_vxi: .byte <-3,0,3
ob_vyi: .byte <-5,<-7,<-6
ob_m0: .byte "CONSEGUIDO: PUNTOS",0
ob_m1: .byte "CONSEGUIDO: PUNTOS DE LOCOS",0
ob_m2: .byte "CONSEGUIDO: 5 CHAPAS",0
ob_m3: .byte "CONSEGUIDO: TODO ROTO",0
ob_mc: .byte "0 DE 5 CHAPAS",0
ob_mr: .byte "0 DE 5 A TROZOS",0
ob_mo: .byte "0 DE 5 GAMBERRADAS: +500",0   ; Odin
ob_g0: .byte "CONSEGUIDO: GATO LIMoN",0
ob_g1: .byte "CONSEGUIDO: GATA SARDINA",0
ob_g2: .byte "CONSEGUIDO: GATA MEIGA",0
ob_g3: .byte "CONSEGUIDO: GATA LAMPREA",0
ob_g4: .byte "CONSEGUIDO: GATO GRUMETE",0
ob_g5: .byte "CONSEGUIDO: GATO RAVACHOL",0

.segment "LC"
; cambia una columna: p0 = primera fila en el mundo, p1 = copia (avanza 8). Devuelve en A el TOP que tenia
ob_cambia: sta $C003
 sta $C005
 ldx #7
@l: lda (p0)
 tay
 lda (p1)
 sta (p0)
 tya
 sta (p1)
 inc p1
 inc p0+1
 dex
 bmi @x
 bne @l
 lda #>A_TOP       ; la octava vuelta es el TOP
 sta p0+1
 bra @l
@x: sta $C002
 sta $C004
 rts
ob_top: sta $C003  ; TOP de la columna Y
 lda A_TOP,y
 sta $C002
 rts
; de noche, chapas y gato son blancos con filo negro; con el cielo claro, al reves (dato = dato EOR opaco). ob_neg dice como estan.
; El patinador y la patrulla no cambian: su filo ya los recorta sobre blanco, y asi las caras son claras y la gorra de G.RICH, negra tambien de dia
ob_tono: lda LVO+5
 cmp ob_neg
 beq @x
 sta ob_neg
 ldx #162-2
@n: .repeat 2,I    ; 324 octetos seguidos: tres chapas y tres gatos
 lda S_CHAPA1+I*162,x
 eor #$7F
 eor S_CHAPA1+I*162+1,x
 sta S_CHAPA1+I*162+1,x
 .endrepeat
 dex
 dex
 cpx #<-2
 bne @n
@x: rts
.assert S_GATO3+64=S_CHAPA1+324,lderror,"ob_tono cuenta con que los dibujos vayan seguidos"

.segment "CODE"
ob_init: ldx #OBV-1      ; todo a cero, tambien la lista de la partida anterior
: stz obv,x
 dex
 bpl :-
 stx ob_zona
 jsr ob_tono
 lda LVO+1
 cmp #43
 bcc :+
 lda #42
: asl
 sta t0
 asl
 adc t0
 sta ob_fin
 bne :+
 rts
: stz t4            ; sitio en la copia
 stz t5            ; por donde va el dibujo de los cascotes
 ldx #0
@l: stx ob_i
 lda OBJS+4,x      ; sexto octeto = columna del centro (con ancho par, la de la izquierda)
 lsr
 lda #3
 bcc :+
 lda #0
: sta t1
 sec
 lda OBJS+1,x
 sbc t1
 sta t0
 lda OBJS+2,x
 and #7
 sbc #0
 ldy #8            ; A:t0 / 7 -> t0
@d: asl t0
 rol
 cmp #7
 bcc :+
 sbc #7
 inc t0
: dey
 bne @d
 lda t0
 sta OBJS+5,x
 lda OBJS,x
 cmp #$82          ; se rompio en la partida de antes: arreglarlo
 bne :+
 jsr ob_parche
 ldx ob_i
: lda OBJS,x
 and #$7F
 cmp #2
 beq :+
 ldy modo          ; en el pique no hay chapas, gato ni zonas
 cpy #2
 bne :+
 ora #$80
: sta OBJS,x
 cmp #2
 bne @s
 lda OBJS+2,x      ; se rompe: dejar sus cascotes en la copia
 and #7
 ora t4            ; sitio*8 + x alta
 sta OBJS+2,x
 lda t4
 sta p1
 lda #>A_COPIA
 sta p1+1
 lda OBJS+3,x
 sec
 sbc #64+7
 sta t1            ; TOP cuando este roto
 lda LVO+5
 beq :+
 lda #$7F
: sta t2
 ldy OBJS+4,x
 ldx t5
 sta $C005         ; desde aqui solo se escribe en la auxiliar y en pagina cero
@k: lda #7
 sta t0
@f: lda ob_casc,x
 eor t2
 sta (p1)
 inc p1
 inx
 cpx #28
 bcc :+
 ldx #0
: dec t0
 bne @f
 lda t1
 sta (p1)
 inc p1
 dey
 bne @k
 sta $C004
 stx t5
 lda p1
 sta t4
@s: lda ob_i
 clc
 adc #6
 tax
 cpx ob_fin
 bcs @x
 jmp @l
@x: rts

; cambia las columnas del objeto X = ob_i y las mancha en las dos paginas (con una de mas a cada lado, por si la camara va y vuelve)
ob_parche: lda OBJS+4,x
 sta p2
 dec
 lsr
 sta p0
 sec
 lda OBJS+5,x
 sbc p0
 sta p0            ; primera columna
 clc
 sbc cam
 sta p2+1          ; primera columna de pantalla que manchar
 lda OBJS+2,x
 and #$F8
 sta p1
 lda #>A_COPIA
 sta p1+1
 lda OBJS+3,x
 sec
 sbc #64
 sta t3            ; fila de la base
 sta t2            ; fila mas alta que cambia
@c: lda t3
 clc
 adc #$20-7
 sta p0+1
 jsr ob_cambia
 cmp t2
 bcs :+
 sta t2
: inc p0
 dec p2
 bne @c
 ldx ob_i
 lda OBJS+4,x
 inc
 inc
 tax
 ldy p2+1
@m: phy
 cpy #40
 bcs @s
@p: jsr ob_sucia
 tya
 clc
 adc #40
 tay
 cpy #80
 bcc @p
@s: ply
 iny
 dex
 bne @m
 VPOLL
 rts
; mancha las filas t2..t3 de la columna Y (0-39 pagina 1, 40-79 pagina 2)
ob_sucia: lda dmax,y
 beq :+
 lda dmin,y
 cmp t2
 bcc :++
: lda t2
 sta dmin,y
: lda dmax,y
 cmp t3
 bcs :+
 lda t3
 sta dmax,y
: rts

; ---- cada fotograma: que hay cerca y que toca el patinador
objetos: VPOLL
 lda frame         ; un fotograma se busca en toda la tabla; al otro vale la misma lista, que lleva margen
 lsr
 bcs @lis
 stz ob_ncer
 sec
 lda cam           ; cerca = de 4 columnas antes de la pantalla a 4 despues
 sbc #4
 sta t0
 lda ob_fin
 sec
 sbc #6
 bcc @fin
@l: tax            ; 22 ciclos por cada uno que esta lejos
 lda OBJS+5,x
 sec
 sbc t0
 cmp #48
 bcc @si
@nx: txa
 sbc #6            ; C=1
 bcs @l
@lis: ldy ob_ncer
@p: dey
 bmi @fin
 ldx ob_cer,y
 lda OBJS,x
 bmi @p
 sec               ; t0 = distancia al patinador
 lda OBJS+1,x
 sbc pxl
 sta t0
 lda OBJS+2,x
 and #7
 sbc pxh
 beq :+
 inc
 bne @p
 lda t0
 eor #$FF
 sta t0
: sty ob_j
 stx ob_i
 jsr ob_toca
 ldy ob_j
 bra @p
@fin: jmp ob_cifras
@si: lda OBJS,x
 bmi :+
 ldy ob_ncer
 cpy #NCER
 bcs :+
 txa
 sta ob_cer,y
 inc ob_ncer
: sec
 bra @nx

ob_toca: lda OBJS,x
 cmp #2
 bcc @c
 bne :+
 jmp ob_rompe
: cmp #3
 bne :+
 jmp ob_gato
: jmp ob_zon
@c: lda #14         ; ---- chapa
 jsr ob_alt
 bcc ob_r
 jsr ob_usa
 lda #8
 jsr ob_suelta
 ldx #2
; uno mas: X = 2 chapas, 3 cosas rotas
ob_cuenta: inc n_chapas-2,x
 phx
 txa
 clc
 adc #SFX_CHAPA-2
 jsr snd
 plx
 cpx #3
 bne :+
 lda quien         ; Odin, el gamberro: cobra por romper y la patrulla se entera
 bne :+
 phx
 jsr po_gam
 plx
: lda n_chapas-2,x
 cmp #5
 bcc :+
 jsr ob_meta
 bcs ob_r
 lda #5
: ora #'0'
 sta ob_mc
 sta ob_mr
 sta ob_mo
 cpx #3
 bne :+
 ldy quien
 bne :+
 inx
: ldy ob_ch-2,x
 lda ob_cl-2,x
; mensaje A/Y para el marcador: se ve medio segundo como poco, y no tapa al de un objetivo
ob_di: ldx msgp
 cpx #13
 bcs ob_r
 pha
 lda #12
 sta msgp
 pla
ob_di2: sta msg
 sty msg+1
 inc msgn
ob_r: rts
; ¿a menos de A puntos y a la altura del cuerpo? C=1 si
ob_alt: cmp t0
 bcc ob_r
 lda OBJS+3,x
 adc #33
 cmp pyl
 bcc ob_r
 lda pyl
 adc #11
 cmp OBJS+3,x
 rts
ob_usa: lda OBJS,x
 ora #$80
 sta OBJS,x
 rts
; objetivo X (0-4) cumplido: C=1 si es nuevo. En los modos sin objetivos solo queda apuntado
ob_meta: lda ob_bit,x
 tsb obj_hechos
 bne @no
 ldy modo
 bne @no
 tsb ob_avisos
 lda #SFX_ESPECIAL
 jsr snd
 cpx #4
 bcc :+
 txa
 adc parque        ; C=1: el nombre del gato
 dec
 tax
: lda #50           ; dos segundos a la vista, pase lo que pase
 sta msgp
 ldy ob_mh,x
 lda ob_ml,x
 jsr ob_di2
 sec
 rts
@no: clc
ob_r1: rts

ob_rompe: lda OBJS+4,x    ; ---- cosa que se rompe: medio ancho + 6
 asl
 asl
 adc #6
 cmp t0
 bcc ob_r1
 lda OBJS+3,x
 adc #33
 cmp pyl
 bcc ob_r1
 ldy OBJS+5,x
 jsr ob_top
 clc
 adc #63
 cmp pyl
 bcs ob_r1
 jsr ob_usa
 jsr ob_parche
 lda #0
 jsr ob_suelta
 ldx #3
 jmp ob_cuenta

ob_gato: lda obj_hechos   ; ---- el gato
 and #16
 bne ob_r1
 lda #17
 jsr ob_alt
 bcc ob_r1
 lda #8
 jsr ob_suelta
 ldx #4
 jsr ob_meta
 bcs :+            ; en el modo libre solo se le saluda, sin el "CONSEGUIDO: "
 ldx parque
 lda ob_ml+4,x
 ldy ob_mh+4,x
 adc #12
 bcc *+3
 iny
 jsr ob_di
: lda #SFX_GATO
 jmp snd

ob_zon: lda combo    ; ---- zona: se anuncia al pasar por ella sin combo a medias ni otro mensaje que leer
 ora msgp
 ora combo+1
 ora combo+2
 bne ob_r2
 lda #32
 cmp t0
 bcc ob_r2
 lda OBJS+4,x
 cmp ob_zona
 beq ob_r2
 sta ob_zona
 tax
 lda #<OBJS
 clc
 adc ob_fin
 sta p0
 lda #>OBJS
 adc #0
 sta p0+1
@s: dex
 bmi @ya
@c: lda (p0)
 tay
 inc p0
 bne :+
 inc p0+1
: tya
 bne @c
 bra @s
@ya: lda (p0)
 beq ob_r2
 lda p0
 ldy p0+1
 jmp ob_di
ob_r2: rts

; las dos cifras de puntos, siempre las dos: la partida puede acabar en el fotograma siguiente al ultimo cobro
ob_cifras: lda modo
 bne ob_r2
 lda parque
 asl
 sta t0
 asl
 adc t0
 tay
 ldx #0
@c: lda puntos
 cmp ob_umb,y
 lda puntos+1
 sbc ob_umb+1,y
 lda puntos+2
 sbc ob_umb+2,y
 bcc ob_r2         ; la de locos es la mas alta: si no llega a esta, tampoco a la otra
 phy
 jsr ob_meta
 ply
 iny
 iny
 iny
 inx
 cpx #2
 bcc @c
 rts

; tres trozos (dibujo A) saltan del objeto ob_i, con algo del impulso del patinador
ob_suelta: sta ob_ts
 ldy ob_i
 ldx #NTRO-1
@l: lda OBJS+5,y
 sta ob_tx,x
 lda #6
 sta ob_tu,x
 lda OBJS+3,y
 sec
 sbc #64+14
 sta ob_ty,x
 lda vxh
 cmp #$80
 ror
 clc
 adc ob_vxi,x
 sta ob_vx,x
 lda ob_vyi,x
 sta ob_vy,x
 lda #22
 sta ob_tv,x
 dex
 bpl @l
 rts

; ---- dibujo: lo que objetos ha visto cerca, y los trozos
; La camara va por columnas enteras: chapas y gato se ajustan a una columna y se pintan sin desplazar, mucho mas deprisa que con `sprite`
ob_dibuja: lda page
 beq :+
 lda #40
: sta t5            ; para ob_sucia
 stz t4            ; dibujos hechos
 ldy ob_ncer
 beq @tr
@l: dey
 sty ob_i
 ldx ob_cer,y
 lda OBJS,x
 cmp #3
 beq @g
 dec
 bne @s
 txa               ; chapa: de frente, de lado, de canto, de lado
 clc
 adc frame
 lsr
 lsr
 and #3
 tay
 lda #11
 bra @p
@g: ldy #SO_GATO1
 lda obj_hechos
 and #16
 bne @h
 lda frame         ; de vez en cuando levanta el rabo y cierra los ojos
 and #$30
 bne @q
 iny
 bra @q
@h: lda frame       ; ya nos conocemos: saluda
 and #8
 beq @q
 ldy #SO_GATO3
@q: lda #16
@p: jsr ob_pon
@s: ldy ob_i
 bne @l
 VPOLL
@tr: ldx #0          ; con la pantalla cargada, o si el fotograma ya va justo, un solo trozo
 lda t4
 cmp #3
 bcs @t
 cmp #2
 bcc :+
 lda vcnt
 bne @t
: ldx #NTRO-1
@t: lda ob_tv,x
 beq @n
 dec ob_tv,x
 stx ob_i
 jsr ob_trozo
 ldx ob_i
@n: dex
 bpl @t
 rts
; dibujo Y, de A filas y 14 puntos, en el sitio del objeto X
ob_pon: sta sh
 lda ob_sl,y
 sta sp
 lda ob_sh,y
 sta sp+1
 lda OBJS+3,x
 sec
 sbc #64
 sta t3
 sbc sh
 sta t2
 lda OBJS+5,x
 sec
 sbc cam
 cmp #39           ; solo si cabe entero
 bcs @x
 inc t4
 sta scol
 adc t5
 tay
 jsr ob_sucia
 iny
 jsr ob_sucia
 ldx t2
 ldy #0
 clc
@f: lda hloP,x
 adc scol
 sta d0
 lda hhiP,x
 eor pgx
 sta d0+1
 lda (d0)
 and (sp),y
 iny
 ora (sp),y
 sta (d0)
 iny
 inc d0
 lda (d0)
 and (sp),y
 iny
 ora (sp),y
 sta (d0)
 iny
 inx
 cpx t3
 bcc @f
@x: rts
; mueve y pinta el trozo X (3 puntos de ancho, en EOR; no se parte entre columnas)
ob_trozo: lda ob_tu,x
 clc
 adc ob_vx,x
@a: bpl @b
 dec ob_tx,x
 clc
 adc #7
 bra @a
@b: cmp #7
 bcc :+
 sbc #7
 inc ob_tx,x
 bra @b
: sta ob_tu,x
 cmp #4
 bcc :+
 lda #4
: clc
 adc #>SHT
 sta p1+1
 stz p1
 lda frame
 lsr
 lda ob_vy,x
 adc #0
 sta ob_vy,x
 clc
 adc ob_ty,x
 sta ob_ty,x
 cmp #ROWS-4
 bcs @x
 sta t2
 adc #4
 sta t3
 lda ob_tx,x
 sec
 sbc cam
 cmp #40
 bcs @x
 sta scol
 adc t5
 tay
 jsr ob_sucia
 lda ob_tv,x       ; los trozos dan vueltas y los destellos parpadean
 and #4
 ora ob_ts
 tay
 ldx t2
@f: lda hloP,x
 clc
 adc scol
 sta d0
 lda hhiP,x
 eor pgx
 sta d0+1
 phy
 lda ob_trz,y
 tay
 lda (p1),y
 eor (d0)
 sta (d0)
 ply
 iny
 inx
 cpx t3
 bcc @f
@x: rts
