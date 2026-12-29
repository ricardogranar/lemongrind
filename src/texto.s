; ===== TEXTO ===== fuente propia de 7x8 (tools/fuente.py; alli esta la lista de signos)
; txt    A/X = cadena acabada en 0. Se pinta en la columna tcol (0-39) y la fila de pantalla tfil (0-184, cualquiera), en las paginas de tpag
;        (1, 2 o 3 = las dos). tcol queda detras de lo escrito. tinv = $7F: en negro sobre blanco; tmod: 0 normal, 1 alto doble, 2 grande (2x2);
;        al terminar los deja a 0.
; txtnum A/X = 3 octetos BCD (bajo primero): "12.500", sin ceros delante
; tput   un signo (A) | trec  rectangulo de X columnas por Y filas desde tcol,tfil relleno con A | timg  imagen de X por Y en la auxiliar, en ts
; Letras con tilde: a e i o u n y (minusculas) = las vocales, la N con virgulilla y la U con dieresis; { } abren admiracion y pregunta.
; Dentro de la cadena: 1,col,fila situarse | 2 inverso si/no | 3 alto doble | 4 grande | 5 normal | 6,n,signo repetir | 13 linea nueva (10 filas)
; Pisa $07-$1A, p0, t3 y t4. Unos 800 ciclos por signo: para menus. El marcador lleva sus propias rutinas (hud.s).
.ifndef P_MENUS   ; mientras recursos.py no traiga los paquetes de los menus, solo los huecos: asi el proyecto compila igual
.segment "BSS"
tcol: .res 1
tfil: .res 1
tpag: .res 1
.segment "LC"
txt: rts
txtnum: rts
.else
.include "fuente.inc"
.segment "BSS"
tcol: .res 1
tfil: .res 1
tpag: .res 1
tinv: .res 1
tmod: .res 1
tmsk: .res 1      ; timg: $7F entera; $55 a medias (algo cerrado)
tbor: .res 1      ; 1 = una fila mas debajo del signo, del color del fondo: sin ella lo escrito en inverso queda cortado
.segment "LC"
ts=d3             ; cadena o imagen
tb=d2             ; 2: lo que se pinta
tm1=sp            ; paginas: 0 o $60
tm2=sp+1
tw=sw
tn=sh
tini=scol
tt=rcol          ; 2
tmt: .byte 0,$60,0,0,$60,$60
tmt3: .byte 1,2,0
; situa p0 en tcol,tfil. Conserva X
tpos: lda tfil
 jsr hgradr
 lda p0
 clc
 adc tcol
 sta p0
 ldy tpag
 lda tmt-1,y
 sta tm1
 lda tmt+2,y
 sta tm2
 bra tpon
; baja una fila
tsig: lda p0+1
 clc
 adc #4
 cmp #$40
 bcc @a
 sbc #$20
 sta p0+1
 lda p0
 adc #$7F
 sta p0
 lda p0+1
 bcc @a
 inc
 cmp #$24
 bne @a
 lda p0
 adc #$27
 sta p0
 lda #$20
@a: sta p0+1
tpon: lda p0
 sta d0
 sta d1
 lda p0+1
 eor tm1
 sta d0+1
 lda p0+1
 eor tm2
 sta d1+1
 rts
tput: tax
 jsr tpos
 lda #<FU0
 sta tfu+1
 sta tfr+1
 lda #>FU0
 sta tfu+2
 sta tfr+2
 lda #8
 sta tn
 ldy tmod
 bne tfu
 ldy tinv
 sty tb
tfr: lda FU0,x     ; lo normal, deprisa
 eor tb
 sta (d0)
 sta (d1)
 lda p0+1
 clc
 adc #4
 cmp #$40
 bcs tf3
 sta p0+1
 eor tm1
 sta d0+1
 lda p0+1
 eor tm2
 sta d1+1
tf2: lda tfr+1
 clc
 adc #NFU
 sta tfr+1
 bcc :+
 inc tfr+2
: dec tn
 bne tfr
 lda tbor
 beq :+
 lda tb
 sta (d0)
 sta (d1)
: inc tcol
 rts
tf3: jsr tsig
 bra tf2
tfu: lda FU0,x
 eor tinv
 sta tb
 ldy tmod
 cpy #2
 bne @s
 sta tt
 ldy #7            ; grande: cada punto, dos. Los 14 entran por arriba de tb+1:tb
@e: lsr tt
 php
 ror tb+1
 ror tb
 plp
 ror tb+1
 ror tb
 dey
 bne @e
 lsr tb+1
 ror tb
 lsr tb
@s: jsr @fila
 lda tmod
 beq :+
 jsr @fila
: lda tfu+1
 clc
 adc #NFU
 sta tfu+1
 bcc :+
 inc tfu+2
: dec tn
 bne tfu
 lda tbor
 beq :+
 lda tinv
 sta tb
 sta tb+1
 jsr @fila
: inc tcol
 lda tmod
 cmp #2
 bne @x
 inc tcol
@x: rts
@fila: lda tb
 sta (d0)
 sta (d1)
 lda tmod
 cmp #2
 bne :+
 lda tb+1
 ldy #1
 sta (d0),y
 sta (d1),y
: jmp tsig

txt: sta ts
 stx ts+1
 lda tcol
 sta tini
@l: jsr @lee
 beq @x
 cmp #$18
 bcs @p
 cmp #6
 bcs @s
 cmp #2
 bcs @m
 jsr @lee          ; 1: situarse
 sta tcol
 sta tini
 jsr @lee
 sta tfil
 bra @l
@m: bne @t         ; 2: inverso
 lda tinv
 eor #$7F
 sta tinv
 lda #1
 sta tbor
 bra @l
@t: tax            ; 3, 4, 5 -> 1, 2, 0
 lda tmt3-3,x
 sta tmod
 bra @l
@s: bne @n
 jsr @lee          ; 6: repetir
 sta tt+1
 jsr @lee
: pha
 jsr tput
 pla
 dec tt+1
 bne :-
 bra @l
@n: lda tini       ; 13: linea nueva
 sta tcol
 lda tfil
 clc
 adc #10
 sta tfil
 bra @l
@p: jsr tput
 bra @l
@x: stz tinv
 stz tmod
 stz tbor
 rts
@lee: lda (ts)
 inc ts
 bne :+
 inc ts+1
: ora #0
 rts

txtnum: sta ts
 stx ts+1
 stz tini          ; 0 = todavia no ha salido ninguna cifra
 lda #5
 sta tw
@l: lda tw
 cmp #2
 bne :+
 lda tini
 beq :+
 lda #'.'
 jsr tput
: lda tw
 lsr
 tay
 lda (ts),y
 bcc :+
 lsr
 lsr
 lsr
 lsr
: and #15
 bne :+
 ldx tini
 bne :+
 ldx tw            ; la ultima sale siempre
 bne @n
: inc tini
 ora #'0'
 jsr tput
@n: dec tw
 bpl @l
 rts

trec: sta tb
 stx tw
 sty tn
 jsr tpos
@f: ldy tw
 dey
 lda tb
: sta (d0),y
 sta (d1),y
 dey
 bpl :-
 jsr tsig
 dec tn
 bne @f
 rts

timg: stx tw
 sty tn
 jsr tpos
 lda tmsk          ; en la pagina cero: con RAMRD no se ve la BSS
 sta tb
@f: ldy tw
 dey
 sta $C003         ; leer de la auxiliar
: lda (ts),y
 and tb
 sta (d0),y
 dey
 bpl :-
 sta $C002
 lda ts
 clc
 adc tw
 sta ts
 bcc :+
 inc ts+1
: lda tb
 cmp #$7F
 beq :+
 eor #$7F
 sta tb
: jsr tsig
 dec tn
 bne @f
 rts
.endif
