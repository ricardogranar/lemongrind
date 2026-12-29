; ===== CARGA EN MARCHA: Disk II o bloques =====
; loadpkg: A = paquete (P_xxx en build/dir.inc). Trae cada uno de sus trozos comprimidos a LBUF y los descomprime en su sitio.
; Pisa LBUF ($4000-$5FFF: la pagina 2 de graficos; mientras, hay que enseñar la 1), $26-$2B, $3C-$4F y $0300-$03FF.
; Tiene que vivir en la memoria principal: el firmware necesita la ROM visible en $D000-$FFFF.
; Vale para cualquier ranura: main.s deja en dran la ranura*16 y en dblkjmp+1 el octeto $CnFF (0 = es un Disk II).
LBUF=$4000
.segment "BSS"
dblk: .res 2      ; bloque de 512 octetos
dcnt: .res 1      ; bloques que faltan
dpag: .res 1      ; pagina de destino
dchk: .res 1
dend: .res 1
dsec: .res 1
dult: .res 1      ; pista+1 en la que se ha comprobado que esta el cabezal
dint: .res 1      ; intentos que quedan
.segment "CODE"
dran: .byte $60
loadpkg: tax
 lda pkg_n,x
 clc
 adc pkg_0,x
 sta dend
 lda pkg_0,x
 sta dchk
 jsr dmotor
@c: ldx dchk
 lda chk_l,x
 sta dblk
 lda chk_h,x
 sta dblk+1
 lda chk_n,x
 sta dcnt
 lda #>LBUF
 sta dpag
 lda $C082         ; ROM
@b: jsr dread
 lda dpag
 clc
 adc #2
 sta dpag
 inc dblk
 bne :+
 inc dblk+1
: dec dcnt
 bne @b
 lda $C083
 lda $C083
 lda #<LBUF
 sta vec
 lda #>LBUF
 sta vec+1
 jsr unp
 inc dchk
 lda dchk
 cmp dend
 bne @c
 lda dblkjmp+1
 bne :+
 ldx dran
 lda $C088,x       ; motor apagado
: lda $C083
 lda $C083
 rts
dmotor: stz dult
 lda dblkjmp+1
 bne :+
 ldx dran
 lda $C08A,x       ; unidad 1
 lda $C08E,x       ; lectura
 lda $C089,x       ; motor en marcha
: rts
; lee el bloque dblk (512 octetos) en la pagina dpag
dread: lda dblkjmp+1
 beq @fl
 lda #1
 sta $42
 lda dran
 sta $43
 stz $44
 lda dpag
 sta $45
 lda dblk
 sta $46
 lda dblk+1
 sta $47
 jsr dblkjmp
 bcs derr
 rts
@fl: lda dblk+1     ; pista = bloque/8
 lsr
 lda dblk
 ror
 lsr
 lsr
 sta $41
 jsr dseek
 jsr dpista
 lda dblk
 and #7
 asl
 asl                ; sector fisico = (i*4) con i<4; si no, (i-4)*4+1
 cmp #16
 bcc :+
 sbc #15
: sta dsec
 lda dpag
 jsr dsect
 inc dsec
 inc dsec
 lda dpag
 inc
dsect: sta $27      ; un sector con la rutina de la ROM, que vuelve saltando a $0801
 stz $26
 lda dsec
 sta $3D
 stz $0800
 lda #$4C
 sta $0801
 lda #<dvuel
 sta $0802
 lda #>dvuel
 sta $0803
 lda dblk+1
 lsr
 lda dblk
 ror
 lsr
 lsr
 sta $41
 ldx dran
 stx $2B
dromjmp: jmp $C65C ; lo ajusta main.s
dvuel: rts
derr: lda $C051
 lda $C054
 ldx #0
: lda @t,x
 beq :+
 ora #$80
 sta $07D0,x
 inx
 bra :-
: bra :-
@t: .byte "ERROR DE DISCO. PULSA CTRL-RESET",0
dblkjmp: jmp $C700  ; lo ajusta main.s con el octeto $CnFF
; mueve el cabezal a la pista $41 (dhalf = medias pistas)
dseek: lda $41
 asl
 cmp dhalf
 beq @f
 lda dhalf
 jsr @ph
 lda $C080,x        ; apaga la fase actual
 lda $41
 asl
 cmp dhalf
 bcc @dn
 inc dhalf
 bra @on
@dn: dec dhalf
@on: lda dhalf
 jsr @ph
 lda $C081,x
 ldy #18
@a: ldx #200
@b: dex
 bne @b
 dey
 bne @a
 bra dseek
@f: lda dhalf       ; llegado: esperar a que se asiente y apagar
 jsr @ph
 lda $C080,x
 rts
@ph: and #3
 asl
 ora dran
 tax
 rts
; La rutina de la ROM espera la pista pedida para siempre. Antes de llamarla se mira en que pista esta de verdad el cabezal: si no es la que se
; cree, se corrige; si no hay quien lea nada, vuelve a la 0 contra el tope; y al tercer fallo, el aviso
dpista: lda $41
 inc
 cmp dult
 beq @x
 lda #4
 sta dint
@o: jsr dlee
 bcs @no
 cmp $41
 beq @ok
 asl               ; se ha perdido: ya se sabe donde esta
 bra @va
@no: lda $27        ; no ha llegado ni un octeto: un emulador que no da los datos asi. Que se apañe la ROM
 beq @ok
 stz $41
 lda #84
@va: sta dhalf
 dec dint
 bne :+
 jmp derr
: jsr dseek
 lda dblk+1
 lsr
 lda dblk
 ror
 lsr
 lsr
 sta $41
 jsr dseek
 bra @o
@ok: lda $41
 inc
 sta dult
@x: rts
; lee la cabecera del primer sector que pase: A = pista. C=1 si en 1 s no ha pasado ninguna ($27 = 0 si ni siquiera llegan octetos)
dlee: ldx dran
 ldy #0
 stz $26
 stz $27
@d5: inc $26
 bne :+
 iny
 bne :+
 sec
 rts
: lda $C08C,x
 bpl @d5
 sta $27
@h: cmp #$D5
 bne @d5
@aa: lda $C08C,x
 bpl @aa
 cmp #$AA
 bne @h
@96: lda $C08C,x
 bpl @96
 cmp #$96
 bne @h
 ldy #2            ; el volumen, fuera
@v: lda $C08C,x
 bpl @v
 dey
 bne @v
@i: lda $C08C,x     ; la pista, en dos mitades
 bpl @i
 sec
 rol
 sta $27
@p: lda $C08C,x
 bpl @p
 and $27
 clc
 rts
