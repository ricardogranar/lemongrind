; LEMONGRIND - juego de patinar para Apple IIe Enhanced (128 KB). Mapa y normas: docs/ARQUITECTURA.md
.setcpu "65C02"
.feature string_escapes
.include "zp.inc"
.include "dir.inc"       ; paquetes del disco (tools/construye.py)
.segment "CODE"
start: jmp entrada
.include "render.s"
.include "sprite.s"
.include "unp.s"
.include "disk.s"
.include "input.s"
.include "juego.inc"
.include "poses.inc"
.include "skater.s"
.include "trucos.s"
.include "objetos.s"
.include "policia.s"
.include "texto.s"
.include "hud.s"
.include "sonido.s"
.include "menus.s"
.segment "CODE"
entrada: ldy $C083        ; tarjeta de lenguaje: leer y escribir
 ldy $C083
 sta dhalf
 stx dslot
 ldx #$FF
 txs
 stz $FE
 lda dslot
 sta $FF
 ldy #$FF
 lda ($FE),y
 sta dblkjmp+1
 lda dslot
 sta dblkjmp+2
 sta dromjmp+2
 asl
 asl
 asl
 asl
 sta dran
 sta $C002
 sta $C004
 jsr cls           ; antes de encender los graficos: al arrancar, la RAM trae basura
 sta $C050
 sta $C052
 sta $C054
 sta $C057
 stz page
 stz pgx
 stz vcnt
 lda $C019
 and #$80
 sta vlast
 ldx #0
: stz $0804,x       ; las variables, a cero: al encender la RAM trae basura
 stz $0900,x
 stz $0A00,x
 stz $0AFC,x
 inx
 bne :-
 jsr init_tables
 jsr joydet
 jsr snd_init
 jsr portada
juego: jsr menu
turno: jsr carga
.ifdef mus_ini
 jsr mus_ini
.endif
 jsr cls
 jsr sk_init
 jsr tr_init
 jsr ob_init
 jsr po_init
 jsr hud_init
 jsr redraw_all
 lda #1
 sta page
 lda #$60
 sta pgx
 stz vcnt
bucle: jsr input
 jsr partida       ; A: 0 se juega, 1 cuenta atras, negativo se acabo
 bmi fin
 bne quieto
 jsr skater
 jsr trucos
 jsr objetos
 jsr policia
quieto: jsr camera
 VPOLL
 jsr render
 VPOLL
 jsr ob_dibuja
 jsr po_dibuja
 jsr dibuja
 jsr hud
 inc frame
 lda #2
 jsr flip
 bra bucle
fin: stz st         ; en los menus, el teclado no tiene que creer que aun va por el aire o por un rail
 jsr resumen
 beq juego
 bra turno
cls: ldx #0
 lda #0
 ldy #$20
: sty @a+2
@a: sta $2000,x
 inx
 bne @a
 iny
 cpy #$60
 bne :-
 rts
.include "sprites_prueba.inc"
.segment "VEC"
 .word start,start,start
