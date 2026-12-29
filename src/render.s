; ===== DIBUJO DEL CAMPO: scroll por columnas con fondo lejano fijo =====
; El mundo son 256 columnas de 7 puntos x 144 filas, ya dibujado en la memoria auxiliar:
;   aux $2000+fila*256+columna          mundo
;   aux $0800+(fila/6)*256+(fila%6)*40  fondo lejano (40 columnas, no se mueve)
;   aux $B000/$B100/$B200 + columna     TOP: primera fila que es mundo; BOT: ultima que cambia; CID: identidad de la columna
; Por encima de TOP se ve el fondo lejano. Dos columnas con el mismo CID son iguales y no se vuelven a pintar.
; Cada pagina recuerda que columna enseña y que filas le han manchado los sprites (dmin/dmax).
; Todo va en la tarjeta de lenguaje porque se ejecuta con RAMRD=auxiliar.
ROWS=144
TOPR=16           ; fila de pantalla en que empieza el campo
A_TOP=$B000
A_BOT=$B100
A_CID=$B200
.define HR(fi,ba) ba+(((fi)&7)*$400)+((((fi)/8)&7)*$80)+(((fi)/64)*40)
.macro VPOLL      ; vigila el retrazo vertical. Hay que pasar por aqui al menos cada 4500 ciclos. Usa A
 lda $C019
 eor vlast
 bpl *+5           ; sin etiquetas: asi no corta el ambito de las @
 jsr vedge
.endmacro

.segment "LCD2"   ; $D000-$DFFF, banco 2: las cuatro ristras desenrolladas
.macro WBLK base
 .repeat ROWS,R
 lda $2000+R*256,x
 sta HR R+TOPR,base,y
 .endrepeat
 .byte $BD
.endmacro
.macro BBLK base
 .repeat ROWS,R
 lda $0800+(R/6)*256+(R .mod 6)*40,y
 sta HR R+TOPR,base,y
 .endrepeat
 .byte $B9
.endmacro
wc1: WBLK $2000
.assert wc1=$D000,lderror,"wc1 tiene que estar en $D000"
e_lo: .repeat ROWS+1,R
 .byte <(R*6)
 .endrepeat
 .res $400-(*-wc1)
wc2: WBLK $4000
e_hi: .repeat ROWS+1,R
 .byte >(R*6)
 .endrepeat
 .res $800-(*-wc1)
bc1: BBLK $2000
 .res $C00-(*-wc1)
bc2: BBLK $4000

.segment "LCBSS"
shid: .res 80     ; por pagina y columna: CID, TOP y BOT de lo que hay pintado
shtop: .res 80
shbot: .res 80
dmin: .res 80     ; filas manchadas por sprites; dmax=0 = limpia
dmax: .res 80

.segment "LC"
vedge:             ; cambio de estado del retrazo: cuenta los campos
 lda vlast
 eor #$80
 sta vlast
 bmi :+
 inc vcnt          ; bit 7 a 0 = acaba de empezar el retrazo (IIe)
: rts

.macro REND pg,WC,BC
 .local lp,same,draw,wor,next,c0,c1,c2,c3,c4,c5,c6,c7,c8,jb,jw,fin,fuera
 ldy #39
lp: VPOLL
 tya
 clc
 adc cam
 tax
 lda A_CID,x
 cmp shid+pg*40,y
 beq same
 sta shid+pg*40,y
 lda A_TOP,x
 sta rt
 cmp shtop+pg*40,y ; lo mas corriente es que coincida con lo que habia
 beq c1
 bcc c0
 lda shtop+pg*40,y
 sta ra
 lda rt
 sta shtop+pg*40,y
 bra c5
c0: sta shtop+pg*40,y
c1: sta ra
c5: lda A_BOT,x
 cmp shbot+pg*40,y
 beq c2
 bcs c6
 lda shbot+pg*40,y
 sta rb
 lda A_BOT,x
 sta shbot+pg*40,y
 bra c7
c6: sta shbot+pg*40,y
c2: sta rb
c7: lda dmax+pg*40,y
 beq draw
 cmp rb
 bcc c3
 sta rb
c3: lda dmin+pg*40,y
 cmp ra
 bcs c8
 sta ra
 bra c8
same: lda dmax+pg*40,y
 bne :+
 jmp next
: sta rb
 lda dmin+pg*40,y
 sta ra
 lda A_TOP,x
 sta rt
c8: lda #0
 sta dmax+pg*40,y
draw: stx xn
 inc rb            ; a partir de aqui, primera fila que ya no
 ldx ra
 cpx rt
 bcs wor
 lda e_lo,x        ; ---- fondo: filas ra..min(rt,rb)-1
 sta jb+1
 lda e_hi,x
 ora #>BC
 sta jb+2
 ldx rt
 cpx rb
 bcc c4
 ldx rb
c4: lda e_lo,x
 sta rp
 lda e_hi,x
 ora #>BC
 sta rp+1
 lda #$60
 sta (rp)
jb: jsr BC
 lda #$B9
 sta (rp)
 ldx rt
wor: cpx rb        ; ---- mundo: filas max(ra,rt)..rb-1
 bcs fin
 lda e_lo,x
 sta jw+1
 lda e_hi,x
 ora #>WC
 sta jw+2
 ldx rb
 lda e_lo,x
 sta rp
 lda e_hi,x
 ora #>WC
 sta rp+1
 lda #$60
 sta (rp)
 ldx xn
jw: jsr WC
 lda #$BD
 sta (rp)
fin:
next: dey
 bmi fuera
 jmp lp
fuera:
.endmacro

; pinta en la pagina oculta lo que haya cambiado
render: sta $C003   ; leer de la auxiliar
 lda page
 beq rend0
 jmp rend1
rend0: REND 0,wc1,bc1
 jmp rfin
rend1: REND 1,wc2,bc2
rfin: sta $C002
 rts

; obliga a repintarlo todo en las dos paginas
redraw_all: ldx #79
: lda #ROWS-1
 sta dmax,x
 sta shbot,x
 stz dmin,x
 stz shtop,x
 dex
 bpl :-
 rts
; espera a que hayan pasado A campos desde el ultimo cambio y enseña la pagina recien dibujada
flip: sta stm
: jsr snd_idle
 VPOLL
 lda vcnt
 cmp stm
 bcc :-
 stz vcnt
 ldx page
 lda $C054,x
 txa
 eor #1
 sta page
 beq :+
 lda #$60
: sta pgx
 rts
