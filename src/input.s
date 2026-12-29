; ===== MANDO: palanca y teclado a la vez =====
; Teclado: flechas, ESPACIO o Z o Manzana abierta = boton 0 (salto); X o Manzana cerrada = boton 1 (truco).
; El IIe solo dice la ultima tecla y si queda alguna apretada (y repite la ultima aunque la que siga apretada sea otra). Con una tecla se sabe
; cuando se suelta; con dos, no. Reglas:
; - La direccion se conserva mientras quede alguna.
; - Un boton que llega con otra tecla apretada (lo normal: la flecha puesta, y ESPACIO o X) es un TOQUE y se suelta solo: ESPACIO a los 6
;   fotogramas en el suelo (agacharse y saltar), X a los 3 (flip). En el aire y en un rail ESPACIO sigue apretado, para grindar, y otra pulsacion lo
;   suelta (saltar del rail). X sigue apretada mientras dure el manual, hasta otra pulsacion.
; - Las repeticiones automaticas no son pulsaciones: van seguidas, y la primera llega entre 12 y 22 fotogramas despues. En la duda se esperan 4
;   fotogramas: si no hay otra detras, era una pulsacion.
JLO=138           ; primera espera de la palanca, en vueltas de 5 ciclos: con lo que tarda el teclado, 1/3 del recorrido
.segment "BSS"
kbo: .res 2       ; 1 = apretado con el teclado: salto, truco
kcu: .res 2       ; fotogramas que le quedan si es un toque (0 = no lo es: dura mientras haya tecla)
kact: .res 1      ; $80 = en el fotograma anterior habia alguna tecla apretada
klast: .res 1     ; ultima tecla, si es un boton: 1 salto, 2 truco
kpas: .res 1      ; fotogramas desde que llego
kdud: .res 1      ; fotogramas que faltan para salir de dudas
kdc: .res 1       ; los que le quedan a una direccion, si es para equilibrarse con un boton apretado
.segment "LC"
input: lda $C070    ; los ejes empiezan a contar ya, y entretanto se mira el teclado
 inc kpas
 bne :+
 dec kpas
: stz t0            ; $80 si en este fotograma ha llegado una tecla
 ldx $C000
 lda $C010         ; bit 7: queda alguna tecla apretada. Seguidas: esta lectura da por vista la tecla, y la que llegara entre las dos se perderia
 and #$80
 sta t1
 txa
 bpl @nk
 sta t0
 and #$7F
 cmp #'a'
 bcc :+
 cmp #'z'+1
 bcs :+
 and #$DF
: sta ikey
 ldx #ktabn-1
: cmp ktab,x
 beq @hit
 dex
 bpl :-
 bmi @ak
@nk: stz ikey
@ak: jmp infin
@hit: lda ktdir,x
 beq @bot
 sta kdir
 stz kdc
 stz klast
 stz kdud
 lda kbo
 ora kbo+1
 beq @ak
 lda equi
 beq :+
 lda #5            ; equilibrandose, cada pulsacion es un empujoncito
 sta kdc
: jsr kamb
 bra @ak
@bot: lda ktbtn,x
 beq @ak
 cmp klast
 bne @nu
 tax
 lda kbo-1,x
 beq :+
 lda kcu-1,x
 beq @ak           ; ella sola y mantenida: es la repeticion
: lda kpas
 stz kpas
 cmp #4
 bcc @du
 cmp #12
 bcc @nx
 cmp #23
 bcs @nx
@du: lda #4
 sta kdud
 dex
 bne @ak
 lda st            ; mientras tanto, si va por el aire, que se enganche a los railes; al caer al suelo no cuenta
 cmp #S_AIR
 bne @ak
 lda kbo
 bne @ak
 inc kbo
 inc kcu
 bra @ak
@nu: sta klast
 stz kpas
 tax
@nx: jsr kpon
 bra @ak

; pulsacion del boton X (1 salto, 2 truco)
kpon: stz kdud
 lda kact
 bpl @so
 jsr kamb
 lda kbo-1,x
 beq @p
 cpx #2            ; ya estaba apretado: en un rail (salto) o en un manual (truco), se suelta
 lda man
 bcs :+
 lda st
 eor #S_GRIND
 beq @su
 bra @p
: bne @su
@p: lda ktoq-1,x
 .byte $2C
@so: lda #0
 sta kcu-1,x
 lda #1
 sta kbo-1,x
 rts
@su: stz kbo-1,x
 stz kcu-1,x
 rts
ktoq: .byte 6,3
; los botones que habia apretados pasan a ser toques. Conserva X
kamb: phx
 ldx #1
@l: lda kbo,x
 beq :+
 lda kcu,x
 bne :+
 lda ktoq,x
 sta kcu,x
: dex
 bpl @l
 plx
 rts

infin: lda t1
 sta kact
 ora t0            ; un toque mas corto que un fotograma tambien cuenta
 bmi :+
 stz kdir
 stz kbo
 stz kbo+1
 stz kcu
 stz kcu+1
 stz klast
 stz kdud
: lda kdc
 beq :+
 dec kdc
 bne :+
 stz kdir
: lda kdud
 beq :+
 dec kdud
 bne :+
 ldx klast
 jsr kpon
: lda kcu          ; ---- cuenta del salto
 beq @tr
 lda st
 beq @suelo
 cmp #S_GRIND
 beq @tr
 cmp #S_AIR
 bne @b0
 lda kcu           ; en el aire no se suelta, pero si es de hace rato, al caer no cuenta
 dec
 beq @tr
 sta kcu
 bra @tr
@suelo: lda kcu
 dec
 ora stt
 bne @b0
 inc               ; viene del aire: se olvida sin que haya un salto
 trb ibtn
 stz kcu
 bra @f0
@b0: dec kcu
 bne @tr
@f0: stz kbo
@tr: lda kcu+1      ; ---- y del truco
 beq @bt
 lda man
 bne @bt
 dec kcu+1
 bne @bt
 stz kbo+1
@bt: lda ibtn
 sta t0            ; los de antes
 lda kbo+1
 asl
 ora kbo
 bit $C061
 bpl :+
 ora #1
: bit $C062
 bpl :+
 ora #2
: sta ibtn
 eor t0
 pha
 and ibtn
 sta ibtp
 pla
 and t0
 sta ibtr
 lda kdir
 sta idir
 lda ijoy
 beq @x
 ldx #JLO          ; palanca: dos miradas, a 1/3 y a 2/3 del recorrido
: dex
 bne :-
 lda $C064
 bmi :+
 lda idir
 ora #1
 sta idir
: lda $C065
 bmi :+
 lda idir
 ora #4
 sta idir
: VPOLL
 ldx #200
: dex
 bne :-
 lda $C064
 bpl :+
 lda idir
 ora #2
 sta idir
: lda $C065
 bpl :+
 lda idir
 ora #8
 sta idir
: VPOLL
@x: rts
ktab: .byte $08,$15,$0B,$0A,' ','Z','X'
ktabn=*-ktab
ktdir: .byte 1,2,4,8,0,0,0
ktbtn: .byte 0,0,0,0,1,1,2
; hay palanca si los dos ejes acaban de contar
joydet: lda $C070
 ldx #0
 ldy #6
: dex
 bne :-
 dey
 bne :-
 stz ijoy
 lda $C064
 ora $C065
 bmi :+
 inc ijoy
: rts
