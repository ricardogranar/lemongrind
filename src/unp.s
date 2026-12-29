; ===== DESCOMPRESOR =====  Formato: tools/apreta.c. vec = origen (memoria principal, seguido).
; Lista de registros {banco 0/1, destino (2), flujo} acabada en $FF. Vive en la tarjeta de lenguaje.
us=vec
ud=vec+2
um=vec+4
ubb=vec+6
ubk=vec+7
.macro UBIT
 .local ok
 asl ubb
 bne ok
 jsr urel
ok:
.endmacro
.macro UGAM dentro
 .local otro,fin
.if .not dentro
 lda #1
 asl ubb
 bcs fin
.endif
otro: UBIT
 rol
 asl ubb
 bcc otro
fin:
.endmacro
.segment "LC"
unp: jsr uoct
 cmp #$FF
 beq @h
 sta ubk
 tax
 sta $C004,x        ; escribir en el banco de destino
 ora #$02
 sta ubd+1
 jsr uoct
 tay
 jsr uoct
 sta ud+1
 jsr utro
 bra unp
@h: sta $C002
 sta $C004
 rts
u_lp: inc us+1
 bra u_l1
u_ly: inc ud+1
 inc um+1
 bra u_l2
utro: stz ud
 lda #$FF
 sta um
 lda ud+1
 dec
 sta um+1
 jsr urel
u_lit: UGAM 0
 tax
u_l: lda (us)
 inc us
 beq u_lp
u_l1: sta (ud),y
 iny
 beq u_ly
u_l2: dex
 bne u_l
 UBIT
 bcs u_nue
 UGAM 0
 tax
u_cop:
ubd: sta $C002      ; leer del banco de destino (operando automodificado)
u_c: lda (um),y
 sta (ud),y
 iny
 beq u_cy
u_c1: dex
 bne u_c
 sta $C002
 UBIT
 bcc u_lit
u_nue: UGAM 0
 eor #$FF
 inc
 beq u_fin
 sec
 ror
 tax
 lda (us)
 inc us
 beq u_np
u_n1: ror
 sta um
 txa
 bcs u_dos
 adc ud+1
 sta um+1
 lda #1
 UGAM 1
 inc
 tax
 bra u_cop
u_dos: clc
 adc ud+1
 sta um+1
 ldx #2
 bra u_cop
u_cy: inc ud+1
 inc um+1
 bra u_c1
u_np: inc us+1
 bra u_n1
u_fin: rts
urel: tax
 lda (us)
 inc us
 bne :+
 inc us+1
: sec
 rol
 sta ubb
 txa
 rts
uoct: lda (us)
 inc us
 bne :+
 inc us+1
: rts
