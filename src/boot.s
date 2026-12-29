; ===== ARRANQUE: Disk II (rutina $Cn5C de su ROM) o dispositivo de bloques (A2Pico y similares) =====
; $0800-$09FF = bloque 0, lo unico que trae el firmware de bloques. En Disk II, la ROM trae el sector fisico 0 y luego se le piden
; el 1 (bloque 4, copia de la pagina $09), el 2 (bloque 0 otra vez: sobra, cae en $0A00) y el 3 (bloque 4, segunda mitad: $0B00).
; Pistas 1..NBLK, de 4 KB: el nucleo ($6000...) y la tarjeta de lenguaje. Se leen en $1000-$1FFF y se copian a su sitio.
; La A2Pico solo arranca si $0800 vale 1.
.setcpu "65C02"
.include "nblk.inc"      ; NNUC = pistas de la memoria principal
NBLK=NNUC+4
.segment "CODE"
.org $0800
 .byte $01
entry: jmp first
trk: .byte 1
sct: .byte 0
half: .byte 0
first: sei
 cld
 stx $2B
 txa
 lsr
 lsr
 lsr
 lsr
 ora #$C0
 sta $FF
 stz $03F4         ; Ctrl-Reset vuelve a arrancar
 sta $C000
 sta $C00C
 stz $FE
 ldy #$FF
 ldx #$FF
 txs
 lda ($FE),y
 beq floppy
 sta jblk+1
 lda $FF
 sta jblk+2
@t: lda #$10
 sta sct
@l: lda sct
 sta $45
 and #$0F
 lsr
 sta $46
 lda trk
 asl
 asl
 asl
 ora $46
 sta $46
 stz $47
 stz $44
 lda #1
 sta $42
 lda $2B
 sta $43
 jsr jblk
 bcs fail
 inc sct
 inc sct
 lda sct
 cmp #$20
 bne @l
 jsr dotrk
 bra @t
jblk: jmp $C700
fail: lda $C051
 lda $C054
 ldx #flee-tlee
: lda tlee-1,x
 ora #$80
 sta $07D0+3,x
 dex
 bne :-
: bra :-
floppy: lda #<fl2
 sta entry+1
 lda #4
 sta $0800
 lda #1
 sta $3D
 lda #9
 sta $27
 lda $FF
 pha
 lda #$5B
 pha
 ldx $2B
 rts
fl2: jmp floppy2
.assert >(*-1)=8,error,"esto se ejecuta antes de tener la segunda pagina"
dotrk: ldx trk
 lda pags-1,x
 ldy #$83
 lsr               ; bit 0: banco 1 de $D000
 bcc :+
 ldy #$8B
: asl
 sta @d+2
 lda $C000,y
 lda $C000,y
 lda #$10
 sta @s+2
 ldy #0
 ldx #16
@s: lda $1000,y
@d: sta $6000,y
 iny
 bne @s
 inc @s+2
 inc @d+2
 dex
 bne @s
 lda $C082         ; la ROM, visible para el firmware
 inc trk
 lda trk
 cmp #NBLK+1
 bcs go
 rts
go: ldx $2B
 lda $C088,x
 lda $C083
 lda $C083
 lda half          ; donde esta el cabezal
 ldx $FF           ; de que ranura venimos
 jmp $6000
pags: .repeat NNUC,I
 .byte $60+I*$10
 .endrepeat
 .byte $D0,$E0,$F0,$D1
tlee: .byte "ERROR AL LEER. PULSA CTRL-RESET"
flee:
.assert *<=$0A00,error,"el arranque no cabe en 512 bytes"
.res $0B00-*
floppy2: lda $FF
 sta jrom+2
 lda #<next
 sta entry+1
 lda #>next
 sta entry+2
 stz $0800
newtrk: jsr step
 jsr step
 stz sct
 lda trk
 sta $41
rdsec: lda sct
 asl
 cmp #16
 bcc :+
 sbc #15
: sta $3D
 stz $26
 lda sct
 ora #$10
 sta $27
 ldx $2B
jrom: jmp $C65C
next: inc sct
 lda sct
 cmp #16
 bne rdsec
 lda trk
 cmp #NBLK
 bne :+
 jsr phase
 lda $C080,x
: jsr dotrk
 bra newtrk
step: jsr phase
 lda $C080,x
 inc half
 jsr phase
 lda $C081,x
 ldy #20
@a: ldx #200
@b: dex
 bne @b
 dey
 bne @a
 rts
phase: lda half
 and #3
 asl
 ora $2B
 tax
 rts
.assert *<=$0C00,error,"la parte de Disk II no cabe en una pagina"
.res $0C00-*
