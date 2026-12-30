; ===== SPRITES =====
; Formato: ancho en octetos (1..4), filas, ancla x (puntos desde el borde izquierdo hasta el centro), ancla y (filas hasta los pies),
;          y por fila, de izquierda a derecha, {mascara, dato} por octeto. Mascara: 1 = opaco. 7 puntos por octeto, bit 0 a la izquierda.
; Tablas de desplazamiento: SHT + s*256 (mira a la derecha) y SHT + (s+7)*256 (mira a la izquierda: octeto ya dado la vuelta)
;          primera mitad L[b] = (b<<s)&127; segunda R[b] = b>>(7-s)
SHT=$0C00
.segment "BSS"
div7: .res 7*4    ; (reserva)
.segment "LCBSS"
hloP: .res ROWS   ; octeto bajo de la fila de campo r
hhiP: .res ROWS   ; octeto alto en la pagina 1 (la 2 es +$20)

.segment "LC"
init_tables: lda #<SHT
 sta p0
 lda #>SHT
 sta p0+1
 stz t0            ; s = 0..13
@s: ldy #0
@b: tya
 ldx t0
 cpx #7
 bcc :+
 phy
 ldx #7            ; dar la vuelta a 7 bits
 sta t1
 lda #0
@r: lsr t1
 rol
 dex
 bne @r
 ply
 ldx t0
: cpx #7
 bcc :+
 pha
 txa
 sbc #7
 tax
 pla
: stx t2
 sta t1            ; valor b
@l: cpx #0
 beq @l1
 asl
 dex
 bra @l
@l1: and #$7F
 sta (p0),y
 lda #7
 sec
 sbc t2
 tax
 lda t1
@m: cpx #0
 beq @m1
 lsr
 dex
 bra @m
@m1: pha
 tya
 ora #$80
 tay
 pla
 sta (p0),y
 tya
 and #$7F
 tay
 iny
 bpl @b
 inc p0+1
 inc t0
 lda t0
 cmp #14
 bne @s
 ldx #0            ; direcciones de las filas de campo
@h: txa
 clc
 adc #TOPR
 jsr hgradr
 lda p0
 sta hloP,x
 lda p0+1
 sta hhiP,x
 inx
 cpx #ROWS
 bne @h
 rts
; A = fila de pantalla 0..191 -> p0 = direccion en la pagina 1. Conserva X
hgradr: sta t3
 and #$C0
 lsr
 lsr
 lsr
 sta t4            ; (y>>6)*8
 asl
 asl
 adc t4            ; *40
 sta p0
 lda t3
 and #$38
 lsr
 lsr
 lsr
 lsr
 php
 sta p0+1
 plp
 bcc :+
 lda p0
 ora #$80
 sta p0
: lda t3
 and #7
 asl
 asl
 ora p0+1
 ora #$20
 sta p0+1
 rts

; Dibuja el sprite A/X (bajo/alto) con el ancla en (sx,sy), en la pagina oculta. sx, sy con signo (sy/syh).
; Lo que quede fuera del campo se recorta.
sprite: sta sp
 stx sp+1
 lda (sp)
 sta sw
 asl
 sta sstr
 ldy #1
 lda (sp),y
 sta sh
 iny
 lda (sp),y        ; ancla x: si mira a la izquierda, ancho*7-1-ancla
 bit sflip
 bpl :+
 sta stm
 lda sw
 asl
 asl
 asl
 sec
 sbc sw
 clc
 sbc stm
: sta stm
 lda sx
 sec
 sbc stm
 sta sx
 bcs :+
 dec sx+1
: iny
 lda sy
 sec
 sbc (sp),y
 sta srow          ; primera fila, con signo
 lda syh
 sbc #0
 sta syh
 ; columna y desplazamiento: sx/7. sx entre -40 y 319
 lda sx
 clc
 adc #42
 sta stm
 lda sx+1
 adc #0
 bmi @out0         ; muy a la izquierda
 ldx #0
 lsr               ; C = bit 8
 bne @out0
 lda stm
 bcc :+
 ldx #36            ; 256 = 36*7+4
 adc #3             ; +4 (C=1)
 bcc :+
@out0: rts
: sta stm
 ; division por 7 de 0..255: q = (a + a/8 ...) aprox. Tabla corta: restas de 112,56,28,14,7
 stx scol
 ldx #0
 cmp #224
 bcc :+
 sbc #224
 ldx #32
: cmp #112
 bcc :+
 sbc #112
 sta stm
 txa
 ora #16
 tax
 lda stm
: cmp #56
 bcc :+
 sbc #56
 sta stm
 txa
 ora #8
 tax
 lda stm
: cmp #28
 bcc :+
 sbc #28
 inx
 inx
 inx
 inx
: cmp #14
 bcc :+
 sbc #14
 inx
 inx
: cmp #7
 bcc :+
 sbc #7
 inx
: tay               ; Y = desplazamiento 0..6
 txa
 clc
 adc scol
 sec
 sbc #6
 sta scol          ; columna de pantalla, con signo
 tya
 bit sflip
 bpl :+
 clc
 adc #7
: clc
 adc #>SHT
 sta ssh
 ; recorte vertical
 lda syh
 beq @vin
 cmp #$FF
 bne @out
 lda srow          ; empieza por encima: saltarse filas
 eor #$FF
 inc
 cmp sh
 bcs @out
 sta stm           ; filas que sobran
 lda sh
 sec
 sbc stm
 sta sh
 ldx stm
 lda sp
@sk: clc
 adc sstr
 bcc :+
 inc sp+1
: dex
 bne @sk
 sta sp
 stz srow
 bra @v2
@out: rts
@vin: lda srow
 cmp #ROWS
 bcs @out
 adc sh
 bcs @v1
 cmp #ROWS+1
 bcc @v2
@v1: lda #ROWS
 sec
 sbc srow
 sta sh
@v2: ; recorte horizontal
 lda scol
 clc
 adc sw
 bmi @out
 cmp #40
 bcc :+
 lda scol
 bmi :+
 cmp #40
 bcs @out
: ; manchar columnas scol..scol+sw
 lda srow
 sta ra
 clc
 adc sh
 dec
 bne :+
 inc               ; dmax=0 quiere decir limpia
: sta rb
 lda sw
 inc
 sta stm
 lda scol
 tax
 lda page
 beq :+
 txa
 clc
 adc #40
 tax
: ldy scol
@d: cpy #40
 bcs @dn
 lda dmax,x
 bne @d1
 lda rb
 sta dmax,x
 lda ra
 sta dmin,x
 bra @dn
@d1: cmp rb
 bcs :+
 lda rb
 sta dmax,x
: lda ra
 cmp dmin,x
 bcs @dn
 sta dmin,x
@dn: inx
 iny
 dec stm
 bne @d
 lda sp            ; los datos empiezan tras la cabecera
 clc
 adc #4
 sta sp
 bcc :+
 inc sp+1
: lda scol          ; ¿cabe entero? por el camino rapido
 bmi @slow
 clc
 adc sw
 cmp #40
 bcs @slow
 lda sw
 cmp #1
 beq @f1
 cmp #2
 beq @f2
 cmp #3
 beq @f3
 cmp #4
 beq @f4
@slow: jmp spslow
@f1: jmp spf1
@f2: jmp spf2
@f3: jmp spf3
@f4: jmp spf4

; ---- camino rapido: W octetos de origen, W+1 de destino. Y recorre el origen, X indexa las tablas
; Sitios que se parchean: direccion de cada octeto de origen y pagina de las tablas
.macro SRC lb,k,W,o   ; parchea el operando de "ldx abs,y" en lb con sp + (k o W-1-k)*2 + o
 .local n
 bit sflip
 bmi n
 lda #k*2+o
 .byte $2C
n: lda #(W-1-k)*2+o
 clc
 adc sp
 sta lb+1
 lda sp+1
 adc #0
 sta lb+2
.endmacro
.macro SPF W
 .local row,n0,nk,nl,m0,d0a,x1,x2,x3,x4
 ; paginas de tablas
 lda ssh
 .repeat W,K
 sta .ident(.sprintf("sf%d_ml%d",W,K))+2
 sta .ident(.sprintf("sf%d_dl%d",W,K))+2
 sta .ident(.sprintf("sf%d_mr%d",W,K))+2
 sta .ident(.sprintf("sf%d_dr%d",W,K))+2
 .endrepeat
 .repeat W,K
 SRC .ident(.sprintf("sf%d_a%d",W,K)),K,W,0
 sta .ident(.sprintf("sf%d_c%d",W,K))+2
 lda .ident(.sprintf("sf%d_a%d",W,K))+1
 sta .ident(.sprintf("sf%d_c%d",W,K))+1
 SRC .ident(.sprintf("sf%d_b%d",W,K)),K,W,1
 sta .ident(.sprintf("sf%d_e%d",W,K))+2
 lda .ident(.sprintf("sf%d_b%d",W,K))+1
 sta .ident(.sprintf("sf%d_e%d",W,K))+1
 .endrepeat
 .if W>2
 VPOLL             ; los cuerpos anchos son lo mas largo que se pinta de un tiron: que no quepa un retrazo entero sin verlo
 .endif
 ldy #0
row: ldx srow
 inc srow
 lda hloP,x
 clc
 adc scol
 sta d0
 .repeat W,K
 inc
 sta d1+K*2
 .endrepeat
 lda hhiP,x
 eor pgx           ; $60 pasa de la pagina 1 a la 2
 sta d0+1
 .repeat W,K
 sta d1+K*2+1
 .endrepeat
 .repeat W+1,K
 .if K=0
.ident(.sprintf("sf%d_a0",W)): ldx $FFFF,y
.ident(.sprintf("sf%d_ml0",W)): lda SHT,x
 beq :+
 eor #$FF
 and (d0)
 sta stm
.ident(.sprintf("sf%d_b0",W)): ldx $FFFF,y
.ident(.sprintf("sf%d_dl0",W)): lda SHT,x
 ora stm
 sta (d0)
:
 .elseif K=W
.ident(.sprintf("sf%d_c%d",W,K-1)): ldx $FFFF,y
.ident(.sprintf("sf%d_mr%d",W,K-1)): lda SHT+128,x
 beq :+
 eor #$FF
 and (d0+K*2)
 sta stm
.ident(.sprintf("sf%d_e%d",W,K-1)): ldx $FFFF,y
.ident(.sprintf("sf%d_dr%d",W,K-1)): lda SHT+128,x
 ora stm
 sta (d0+K*2)
:
 .else
.ident(.sprintf("sf%d_c%d",W,K-1)): ldx $FFFF,y
.ident(.sprintf("sf%d_mr%d",W,K-1)): lda SHT+128,x
.ident(.sprintf("sf%d_a%d",W,K)): ldx $FFFF,y
.ident(.sprintf("sf%d_ml%d",W,K)): ora SHT,x
 beq :+
 eor #$FF
 and (d0+K*2)
 sta stm
.ident(.sprintf("sf%d_e%d",W,K-1)): ldx $FFFF,y
.ident(.sprintf("sf%d_dr%d",W,K-1)): lda SHT+128,x
.ident(.sprintf("sf%d_b%d",W,K)): ldx $FFFF,y
.ident(.sprintf("sf%d_dl%d",W,K)): ora SHT,x
 ora stm
 sta (d0+K*2)
:
 .endif
 .endrepeat
 dec sh
 beq :+
 tya
 clc
 adc #W*2
 tay
 jmp row
: VPOLL
 rts
.endmacro
spf1: SPF 1
spf2: SPF 2
spf3: SPF 3
spf4: SPF 4

; ---- camino lento: cualquier ancho y recorte lateral. Octeto a octeto
spslow: lda ssh
 sta sl1+2
 sta sl2+2
 sta sl3+2
 sta sl4+2
sps_row: ldx srow
 inc srow
 lda hloP,x
 sta d0
 lda hhiP,x
 eor pgx
 sta d0+1
 stz d1            ; restos (mascara, dato) del octeto anterior
 stz d1+1
 lda scol
 sta d2            ; columna
 lda sw
 sta d2+1
 ldy #0
 bit sflip
 bpl :+
 lda sstr
 dec
 dec
 tay
: 
sps_col: lda (sp),y
 tax
sl1: lda SHT,x
 ora d1
 sta d3            ; mascara
sl2: lda SHT+128,x
 sta d1
 iny
 lda (sp),y
 tax
sl3: lda SHT,x
 ora d1+1
 sta d3+1
sl4: lda SHT+128,x
 sta d1+1
 iny
 bit sflip
 bpl :+
 dey
 dey
 dey
 dey
: jsr sps_put
 dec d2+1
 bne sps_col
 lda d1
 sta d3
 lda d1+1
 sta d3+1
 jsr sps_put
 lda sp
 clc
 adc sstr
 sta sp
 bcc :+
 inc sp+1
: VPOLL
 dec sh
 bne sps_row
 rts
sps_put: ldx d2
 inc d2
 cpx #40
 bcs :+
 phy
 txa
 tay
 lda d3
 eor #$FF
 and (d0),y
 ora d3+1
 sta (d0),y
 ply
: rts
