; ===== PORTADA, MENUS Y FINAL DE PARTIDA =====
; portada    una vez al arrancar: la trae del disco, la enseña con su musica y vuelve cuando pulsan algo
; menu       maquina de estados: modo -> [clave | mandos] -> patinador (dos veces en el pique) -> parque. Vuelve con quien, parque y modo
; carga      trae del disco el patinador y el parque que falten (nada si ya estan)
; resumen    tras una partida que ha acabado (partida < 0). A = 0: hay que volver a `menu`; si no, otra partida o turno (pasar por `carga`)
; Se dibuja en la pagina que se ve. Los textos largos y las fotos vienen en el paquete MENUS (tools/portada.py), que ocupa el sitio del
; patinador y del mundo: por eso despues de un menu `carga` lo trae todo otra vez.
.ifndef P_MENUS   ; mientras recursos.py no traiga los paquetes de los menus, solo los huecos: asi el proyecto compila igual
.segment "CODE"
portada: rts
menu: rts
resumen: rts
pausa: rts
.else
E_MODO=0
E_CLAVE=1
E_PATIN=2
E_RIVAL=3
E_PARQUE=4
E_JUGAR=5
E_MANDOS=6
M_SI=$10          ; mev: ademas de 1 izquierda, 2 derecha, 4 arriba, 8 abajo
M_NO=$20
clave=h_com       ; 8: el marcador no la necesita mientras hay menus
kb=$00            ; 5: numero de 40 bits (volatil)
.segment "BSS"
m_ini:
hechos: .res 6    ; por parque, los objetivos cumplidos (bits de obj_hechos)
record: .res 18   ; por parque, 3 BCD
estado: .res 1
m_cover: .res 1   ; 1 = la portada esta a la vista
m_menu: .res 1    ; 1 = el paquete MENUS esta en memoria
pq_t: .res 1      ; pique: a quien le toca (0-1), letras de cada uno, patinadores y combo que hay que superar
pq_l: .res 2
pq_q: .res 2
pq_meta: .res 3
M_N=*-m_ini
c_quien: .res 1   ; lo que hay cargado ($FF nada)
c_par: .res 1
m_cur: .res 1     ; lista: opcion marcada, cuantas hay y donde estan
m_n: .res 1
m_lis: .res 2
mev: .res 1
m_dir: .res 1
m_rep: .res 1
m_fil: .res 1
m_lib: .res 1
m_sig: .res 1     ; parque que se ofrecera despues
m_pin: .res 1     ; patinador y parque: que toca pintar (0 = nada). Va a trozos, entre mirada y mirada al mando
m_mar: .res 1     ; resumen: 1 = marca nueva del parque
m_tec: .res 1     ; clave: 1 = la ultima letra vino del teclado; 2 = el aviso de error esta a la vista
.define SEG_MENUS "MENUC" ; "CODE" si se prefiere todo residente (1,9 KB mas en MAIN)
.include "menus.inc" ; MT_xxx y MI_xxx (tools/portada.py)
.ifdef P_ODIN
P_PATIN0=P_ODIN   ; paquetes seguidos: los cuatro patinadores y los seis parques
.endif
.ifdef P_MOLLABAO
P_PARQUE0=P_MOLLABAO
.endif
.macro TXT s
 lda #<(s)
 ldx #>(s)
 jsr txt
.endmacro
.segment "CODE"
; ---------------- piezas
; dos campos de TV (suena lo que toque) y a leer el mando
vuelta: lda #2
 sta stm
: jsr snd_idle
 VPOLL
 lda vcnt
 cmp stm
 bcc :-
 stz vcnt
 inc frame
 jmp input
; lo que ya venia apretado no cuenta hasta que se suelte
quieta: lda idir
 sta m_dir
 stz m_rep
 rts
; recien acabada la partida aun se esta saltando: no se atiende a nada hasta que lleve 0,9 s todo suelto (de 1 a 2,6 s en total)
calma: lda #65
 sta m_n
 stz m_cur
@l: jsr vuelta
 inc m_cur
 lda idir
 ora ibtn
 beq :+
 stz m_cur
: dec m_n
 beq quieta
 lda m_n
 cmp #41
 bcs @l
 lda m_cur
 cmp #22
 bcc @l
 bra quieta
; una vuelta y que piden -> mev y A
tic: jsr vuelta
 stz mev
 lda idir
 cmp m_dir
 beq @re
 tax
 eor m_dir
 and idir
 stx m_dir
 ldx #10
 bra @d
@re: dec m_rep
 bne @b
 ldx #4
@d: sta mev
 stx m_rep
@b: lda ibtp
 lsr
 bcs @s
 lsr
 bcs @n
 lda ikey
 cmp #$0D
 beq @s
 cmp #$1B
 bne @x
@n: lda #M_NO
 .byte $2C
@s: lda #M_SI
 tsb mev
@x: lda mev
 beq @r
 lda #SFX_MENU
 jsr snd
 lda mev
@r: rts

; pinta la cadena que sigue a la llamada
di: pla
 plx
 inc
 bne :+
 inx
: jsr txt
 jmp (ts)          ; txt deja ts detras del 0
; columna X, fila A
en: stx tcol
 sta tfil
 rts
; a escribir en la pagina que se ve
a_visible: lda #2
 sec
 sbc page
 sta tpag
 rts
.segment "LC"
; muele lo que se ve hasta borrarlo y deja a la vista la pagina 1, en negro
limpia: jsr a_visible
 ldx #2
@p: lda tpag
 asl
 asl
 asl
 asl
 asl
 sta p0+1          ; $20 o $40
 stz p0
 stz p1
 ldy #0
@y: txa            ; el grano: octetos del propio programa
 asl
 eor p0+1
 and #$0F
 ora #$E0
 sta p1+1
: lda (p0),y
 and (p1),y
 sta (p0),y
 iny
 bne :-
 inc p0+1
 lda p0+1
 and #$1F
 bne @y
 dex
 bne @p
 stz m_cover
 stz tcol
 stz tfil
 lda #1
 sta tpag
 sta page
 lda #$60
 sta pgx
 lda #0
 ldx #40
 ldy #192
 jsr trec
 lda $C054
 rts
; marco de X columnas por Y filas en tcol,tfil, vacio por dentro. Sin pintarlo antes de blanco: seria un fogonazo
caja: stx t0
 sty t1
 jsr @raya
 inc tfil
 inc tfil
 lda t1
 sec
 sbc #4
 sta t1
 tay
 ldx t0
 lda #0
 jsr trec
 lda #$03
 jsr @lado
 lda tcol
 pha
 clc
 adc t0
 dec
 sta tcol
 lda #$60
 jsr @lado
 pla
 sta tcol
 lda tfil
 clc
 adc t1
 sta tfil
@raya: lda #$7F
 ldx t0
 ldy #2
 jmp trec
@lado: ldx #1
 ldy t1
 jmp trec
.segment "CODE"
; lista de opciones: A/X = tabla de direcciones de cadenas con su sitio, Y = cuantas; m_cur, la marcada
lini: sta m_lis
 stx m_lis+1
 sty m_n
 jsr quieta
 dey
: phy
 jsr luna
 ply
 dey
 bpl :-
 rts
luna: lda #1
 sta tbor
 cpy m_cur
 bne :+
 lda #$7F
 sta tinv
: lda m_lis
 sta p1
 lda m_lis+1
 sta p1+1
 tya
 asl
 tay
; cadena Y/2 de la tabla p1
tpt: lda (p1),y
 pha
 iny
 lda (p1),y
 tax
 pla
 jmp txt
; un paso: mueve la marca. A = mev sin las direcciones (0 = nada; Z)
lpaso: jsr tic
 ldy m_cur
 and #5
 beq :+
 dey
 bpl @m
 ldy m_n
 dey
 bra @m
: lda mev
 and #10
 beq @x
 iny
 cpy m_n
 bcc @m
 ldy #0
@m: lda m_cur
 sty m_cur
 tay
 jsr luna
 ldy m_cur
 jsr luna
@x: lda mev
 and #M_SI+M_NO
 rts
; lista entera: C=0, A = la elegida; C=1, atras
lista: jsr lini
: jsr lpaso
 beq :-
 and #M_NO
 bne :+
 lda m_cur
 clc
 rts
: sec
 rts
pide_menus: lda m_menu
 bne :+
 lda m_cover
 bne @p
 jsr di            ; el titulo de la pantalla que venga lo tapa
 .byte 1,2,4,"UN CAFe Y VOLVEMOS...",0
@p: lda #P_MENUS
 jsr loadpkg
 lda #1
 sta m_menu
 lda #$FF
 sta c_quien
 sta c_par
: rts
; cuantos bits tiene A -> A
unos: ldx #$FF
@a: inx
@b: lsr
 bcs @a
 bne @b
 txa
 rts
; objetivos cumplidos -> t2; puntos de mejora sin gastar -> A, m_lib
libres: stz t2
 ldy #5
: lda hechos,y
 jsr unos
 clc
 adc t2
 sta t2
 dey
 bpl :-
 ldy #3
 sec
: sbc mejoras,y
 sec
 dey
 bpl :-
 sta m_lib
 tax               ; Z = no queda ninguno
 rts
; C=1 si el parque X esta abierto: el primero, los que siguen a uno con tres objetivos, y en el pique todos
abierto: lda modo
 cmp #2
 bcs @r
 txa
 beq @s
 lda hechos-1,x
 phx
 jsr unos
 plx
 cmp #3
@r: rts
@s: sec
 rts

; ---------------- portada
portada: ldx #M_N-1
: stz m_ini,x
 dex
 bpl :-
 ldx #6            ; y mejoras, quien, parque y modo, que van seguidas; y lo de texto.s, que tambien
: stz mejoras,x
 stz tcol,x
 dex
 bpl :-
 jsr cls
 jsr cubre
 jsr pide_menus
 TXT MT_PULSA
.ifdef mus_portada
 jmp mus_portada
.else
: jsr tic
 and #M_SI
 beq :-
 rts
.endif
; pone la portada a la vista
cubre: lda m_cover
 bne :+
 lda #P_PORTADA
 jsr loadpkg
 inc m_cover
 lda #1
 sta tpag
: rts

; ---------------- menu
menu:
.ifdef mus_fin
 jsr mus_fin
.endif
@l: lda estado     ; cada estado empieza con la pantalla molida, salvo el primero, que va encima de la portada
 bne :+
 lda m_cover
 bne @v
: jsr limpia
@v: jsr pide_menus
 jsr input         ; lo que se haya pulsado durante la carga no cuenta
 jsr quieta
 lda estado
 asl
 tax
 jsr @j
 sta estado
 cmp #E_JUGAR
 bne @l
 rts
@j: jmp (@t,x)
@t: .word e_modo,e_clave,e_patin,e_rival,e_parque,0,e_mandos

; direccion del record del parque A -> A/X
drec: sta t0
 asl
 adc t0
 adc #<record
 ldx #>record
 bcc :+
 inx
: rts

; ---------------- cargar
carga: lda quien
 eor c_quien
 sta t0
 lda parque
 eor c_par
 ora t0
 bne :+
 rts
: jsr limpia
 lda modo
 cmp #2
 bne :+
 jsr di
 .byte 1,15,60,"JUGADOR ",0
 lda pq_t
 clc
 adc #'1'
 jsr tput
: ldx parque       ; el sitio, centrado
 lda npl,x
 clc
 adc #21
 sec
 sbc npl+1,x
 tax
 lda #80
 jsr en
 lda parque
 jsr nompar
 lda m_menu
 beq :+
 ldx #10           ; su pueblo
 lda #100
 jsr en
 lda #<MT_LUGAR
 sta p1
 lda #>MT_LUGAR
 sta p1+1
 lda parque
 asl
 tay
 jsr tpt
 lda rnd           ; y un consejo mientras tanto: de 0 a MT_NCONS-1, todos con las mismas papeletas
 eor frame
 ldx #MT_NCONS
 jsr mul
 asl
 tay
 lda #<MT_CONS
 sta p1
 lda #>MT_CONS
 sta p1+1
 jsr tpt
: stz m_menu
 lda quien
 cmp c_quien
 beq :+
 sta c_quien
 clc
 adc #P_PATIN0
 jsr loadpkg
: lda parque
 cmp c_par
 beq :+
 sta c_par
 clc
 adc #P_PARQUE0
 jmp loadpkg
: rts
; nombre del parque A (en grande) o del patinador A
nompar: ldx #2
 stx tmod
 bra nom10
nompat: clc
 adc #6
nom10: tax
 lda npl,x
 clc
 adc #<nom_par
 ldx #>nom_par
 bcc :+
 inx
: jmp txt
.macro NOM s
 .ident(.sprintf("np%d",NN)): .byte s,0
 NN .set NN+1
.endmacro
NN .set 0
nom_par: NOM "MOLLABAO"
 NOM "EL PUERTO"
 NOM "PORTOCELO"
 NOM "EL LeREZ"
 NOM "LA ALAMEDA"
 NOM "LA PEREGRINA"
 NOM "ODiN"
 NOM "IAGO"
 NOM "G.RICH"
 NOM "TONY JAUKS"
npl: .repeat 10,I
 .byte .ident(.sprintf("np%d",I))-nom_par
 .endrepeat

; ---------------- pausa: deja p_sal = 0 seguir, 1 repetir, 2 salir. En el pique no se puede repetir: seria otro turno gratis
pausa: jsr mus_fin
 jsr a_visible
 ldx #11
 lda #48
 jsr en
 ldx #18
 ldy #74
 jsr caja
 jsr di
 .byte 1,16,56,4,"ALTO",0
: jsr vuelta       ; mientras quede una tecla apretada, el IIe repite ESC: se saldria sola
 lda $C010
 bmi :-
 stz m_cur
 ldy #3
 lda modo
 cmp #2
 lda #<l_pausa
 ldx #>l_pausa
 bcc :+
 dey
 lda #<l_pauq
 ldx #>l_pauq
: jsr lista
 bcs @si
 beq @p            ; A = opcion
 ldx m_n
 cpx #3
 beq @p
 inc
 .byte $2C
@si: lda #0
@p: sta p_sal
: jsr vuelta       ; que soltar el boton no cuente como un salto
 lda ibtn
 bne :-
 stz ibtr
 stz ikey
 inc mus_ac
 jmp redraw_all

; ---------------- resumen
resumen: jsr mus_fin
 stz m_lib         ; objetivos nuevos
 stz m_mar
 ldx parque
 stx m_sig
 stx m_fil         ; ¿estaba abierto el siguiente?
 inx
 jsr abierto
 rol m_fil
 lda modo
 bne @mod
 ldx parque        ; lo hecho se apunta tambien si se repite o se deja
 lda hechos,x
 eor #$FF
 and obj_hechos
 sta m_lib
 lda obj_hechos
 ora hechos,x
 sta hechos,x
 txa               ; y la marca
 jsr drec
 sta p2
 stx p2+1
 clc
 jsr pcm
 bcc :++
 ldy #2
: lda puntos,y
 sta (p2),y
 dey
 bpl :-
 inc m_mar
: lda m_lib        ; si hay algo que contar, se cuenta
 bne @res
@mod: ldx p_sal
 beq @t
 dex
 beq @otra
 ldx #E_MODO       ; dejarlo: el pique se acaba; en el barrio, a gastar los puntos que haya
 lda modo
 cmp #2
 beq @v
 lsr
 bcs @p
@g: jsr libres
 beq @p
 ldx #E_PATIN
 .byte $2C
@p: ldx #E_PARQUE
@v: jmp vuelve
@otra: jmp otravez
@t: lda modo       ; en el modo libre no se llega aqui
 beq @res
 jmp pique
@res: jsr a_visible
 stz tfil          ; el marcador, fuera: la caja lo cortaba a medias
 stz tcol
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
 ldx #2
 lda #4
 jsr en
 ldx #36
 ldy #184
 jsr caja
 ldx #4
 lda #12
 jsr en
 lda parque
 jsr nompar
 jsr di
 .byte 1,5,38,"PUNTOS",0
 lda #16           ; puntos, en grande
 sta tcol
 lda #34
 sta tfil
 lda #2
 sta tmod
 lda #<puntos
 ldx #>puntos
 jsr txtnum
 stz tmod
.ifdef mejor
 jsr di
 .byte 1,5,56,"MEJOR COMBO ",0
 lda #<mejor
 ldx #>mejor
 jsr txtnum
.endif
 lda m_mar
 beq @nr
 jsr di
 .byte 1,5,67,2," {MARCA DEL SITIO! ",0
 lda #SFX_ESPECIAL
 jsr snd
 bra @ob
@nr: jsr di
 .byte 1,5,67,"MARCA ",0
 lda parque
 jsr drec
 jsr txtnum
@ob: jsr di
 .byte 1,7,82,"PUNTOS",13,"PUNTOS DE LOCOS",13,"CINCO CHAPAS",13,"TODO ROTO",13,"EL GATO",0
 ldx parque
 lda hechos,x
 sta t5
 lda m_lib
 sta t2
 lda #82
: sta tfil
 lda #5
 sta tcol
 lda #$5C
 lsr t5
 bcc :+
 lda #']'
: jsr tput
 lsr t2
 bcc :+
 lda #24
 sta tcol
 jsr di
 .byte 2," NUEVO ",0
: lda tfil
 clc
 adc #10
 cmp #132
 bne :---
 lda m_lib
 beq @cl
 jsr unos
 pha
 jsr di
 .byte 1,5,135,"PUNTOS DE MEJORA: +",0
 pla
 ora #'0'
 jsr tput
@cl: jsr res_sig
 jsr res_alc
 jsr calma
 lda p_sal         ; SEGUIR, o lo que se hubiera pedido en la pausa
 eor #1
 beq :+
 lda #1
: sta m_cur
 lda #<l_res
 ldx #>l_res
 ldy #2
 jsr lista
 bcc :+
 lda #1            ; atras = seguir
: tax
 beq otravez
 lda parque
 cmp #5
 bne :+
 jsr jur_cmp       ; ¿ganada la Peregrina?
 bcs @fin
: lda m_sig
 sta parque
 jmp @g
@fin: jsr limpia   ; ---- final
 lda #P_FINAL
 jsr loadpkg
.ifdef mus_portada
 jsr mus_portada
.else
: jsr tic
 and #M_SI
 beq :-
.endif
 ldx #E_MODO
 bra vuelve
otravez: lda #1
 rts
; a `menu`, en el estado X
vuelve: stx estado
 lda #0
 rts
.segment "LC"
; resumen: lo que viene. El jurado, el parque que se abre o cuanto falta para abrirlo
res_sig: lda parque
 cmp #5
 bne @p
 jsr jur_cmp
 bcs @g
 jsr di
 .byte 1,5,146,"EL JURADO PIDE ",0
 lda #<jurado
 ldx #>jurado
 jmp txtnum
@g: jsr di
 .byte 1,5,146,2," EL JURADO SE RINDE ",0
 rts
@p: tax
 lda hechos,x
 jsr unos
 cmp #3
 bcs @a
 eor #3            ; 0, 1 o 2 -> 3, 2 o 1
 pha
 jsr di
 .byte 1,4,146,"PARA ABRIR ",0
 ldx parque
 inx
 txa
 jsr nom10
 jsr di
 .byte ": FALTA",0
 pla
 pha
 lsr
 beq :+
 lda #'N'
 jsr tput
: inc tcol
 pla
 ora #'0'
 jmp tput
@a: lda m_fil       ; ya estaba abierto
 lsr
 bcs @x
 jsr di
 .byte 1,5,146,2," SE ABRE ",2," ",0
 ldx parque
 inx
 stx m_sig
 txa
 jmp nom10
@x: rts
; y la patrulla: multas y esquinazos si los ha habido; si no, segun los puntos. Caben 32 letras: "LA LOCAL: 2 MULTAS, 3 ESQUINAZOS"
res_alc: jsr di
 .byte 1,5,157,"LA LOCAL",0
 lda po_mul
 ora po_esq
 beq @pts
 lda #':'
 jsr tput
 lda po_mul
 beq @esq
 jsr @num
 jsr di
 .byte " MULTA",0
 lda po_mul
 jsr @ese
 lda po_esq
 beq @sab
 lda #','
 jsr tput
@esq: lda po_esq
 jsr @num
 jsr di
 .byte " ESQUINAZO",0
 lda po_esq
 jsr @ese
 lda po_mul
 bne @r
 jsr di
 .byte ". {OLe!",0
@r: rts
@sab: jsr di
 .byte ". QUe SABLAZO.",0
 rts
@num: inc tcol
 ora #'0'
 jmp tput
@ese: cmp #2
 bcc @r
 lda #'S'
 jmp tput
@pts: inc tcol
 lda obj_hechos
 lsr
 lsr
 bcs @3            ; locos
 lda obj_hechos
 lsr
 bcs @2            ; puntos
 lda puntos+1
 cmp #$10
 lda puntos+2
 sbc #0
 bcs @1
 jsr di
 .byte "NI SE HA DESPERTADO.",0
 rts
@1: jsr di
 .byte "SE ASOMA A LA ESQUINA.",0
 rts
@2: jsr di
 .byte "HA PEDIDO TU NOMBRE.",0
 rts
@3: jsr di
 .byte "HA PEDIDO REFUERZOS.",0
 rts
.segment "CODE"
; ---------------- pique: turnos de 20 s; quien no supera el combo del otro se lleva una letra
.ifndef mejor
mejor=puntos
.endif
pique: jsr a_visible
 ldx #6
 lda #40
 jsr en
 ldx #28
 ldy #104
 jsr caja
 ldx pq_t
 lda #54
 jsr @linea
 lda #<mejor
 ldx #>mejor
 jsr txtnum
 lda pq_meta
 ora pq_meta+1
 ora pq_meta+2
 beq @abre
 ldx #0            ; ¿mejor > meta?
 ldy #3
 sec
: lda pq_meta,x
 sbc mejor,x
 inx
 dey
 bne :-
 bcs @letra
 jsr di
 .byte 1,9,68,"{LO SUPERA!",0
 bra @pon
@abre: jsr di
 .byte 1,9,68,"ABRE LA RONDA",0
@pon: ldx #2
: lda mejor,x
 sta pq_meta,x
 dex
 bpl :-
 jmp @sig
@letra: ldx pq_t
 inc pq_l,x
 stz pq_meta
 stz pq_meta+1
 stz pq_meta+2
 lda #SFX_CAIDA
 jsr snd
 jsr di
 .byte 1,9,68,"NO LLEGA. LETRA: ",0
 ldx pq_t
 lda pq_l,x
 sta t5
 ldx #0
: lda letras,x
 phx
 jsr tput
 plx
 inx
 cpx t5
 bne :-
 cpx #5
 bne @sig
 lda pq_t          ; ---- se acabo. En dos renglones: detras de TONY JAUKS no cabe
 eor #1
 sta pq_t
 lda #110
 jsr @linea
 jsr di
 .byte 1,9,98,2," GANA EL PIQUE ",0
 ldx #9
 lda #122
 jsr en
 stz pq_l
 stz pq_l+1
 lda #SFX_ESPECIAL
 jsr snd
 jsr @boton
 ldx #E_MODO
 jmp vuelve
@sig: lda pq_t
 eor #1
 sta pq_t
 tax
 lda pq_q,x
 sta quien
 lda #110
 jsr @linea
 jsr di
 .byte 1,9,122,"TE TOCA. ",0
@boton: jsr calma   ; y detras de lo que haya
 jsr di
 .byte "PULSA SALTO",0
: jsr tic
 and #M_SI
 beq :-
 lda #1
 rts
; en la fila A: "1 G.RICH "
@linea: ldx #9
 jsr en
 lda pq_t
 clc
 adc #'1'
 jsr tput
 inc tcol
 ldx pq_t
 lda pq_q,x
 jsr nompat
 inc tcol
 rts

l_pausa: .word @a,@b,@c
@a: .byte 1,13,80," SEGUIR ",0
@b: .byte 1,13,92," REPETIR ",0
@c: .byte 1,13,104," DEJARLO ",0
l_pauq: .word @a,@d
@a: .byte 1,13,82," SEGUIR ",0
@d: .byte 1,13,98," DEJARLO ",0
l_res: .word @a,@b
@a: .byte 1,7,172," OTRA VEZ ",0
@b: .byte 1,23,172," SEGUIR ",0

; ===== Lo que solo hace falta en los menus: viaja en el paquete MENUS y se ejecuta en $9800, el sitio del patinador =====
.segment SEG_MENUS
e_modo: jsr cubre
 lda #148
 sta tfil
 stz tcol
 lda #0
 ldx #40
 ldy #44
 jsr trec
 TXT MT_AUTOR
 lda modo
 sta m_cur
 lda #<MT_MODOS
 ldx #>MT_MODOS
 ldy #5
 jsr lini
@v: lda #<MT_QUES   ; lo que es cada modo
 sta p1
 lda #>MT_QUES
 sta p1+1
 lda m_cur
 sta m_fil
 asl
 tay
 jsr tpt
@e: jsr lpaso
 and #M_SI
 bne @s
 lda m_cur
 cmp m_fil
 beq @e
 bra @v
@s: lda m_cur
 cmp #3
 beq @c
 bcs @m
 sta modo
 stz pq_t
 stz pq_l
 stz pq_l+1
 stz pq_meta
 stz pq_meta+1
 stz pq_meta+2
 lda #E_PATIN
 rts
@c: lda #E_CLAVE
 rts
@m: lda #E_MANDOS
 rts

; ---------------- mandos: tres laminas; SALTO pasa a la siguiente y TRUCO vuelve
e_mandos: stz m_cur
@l: lda #<MT_MANDOS
 sta p1
 lda #>MT_MANDOS
 sta p1+1
 lda m_cur
 asl
 tay
 jsr tpt
: jsr tic
 and #M_SI+M_NO
 beq :-
 and #M_NO
 bne @x
 lda m_cur
 cmp #2
 bcs @x
 inc m_cur
 jsr limpia
 bra @l
@x: lda #E_MODO
 rts

; ---------------- patinador: arriba/abajo eligen renglon; izquierda/derecha cambian de patinador o quitan y ponen mejoras
; Al moverse solo se pinta el nombre. Lo demas va detras, a trozos de menos de 40 ms (m_pin), y entre uno y otro se mira el mando: si no, se
; pierden los toques rapidos. Cada renglon se escribe encima del anterior y se borra lo que sobre a su derecha: ni parpadea ni deja restos
e_rival: lda #1
 bra :+
e_patin: lda #0
: sta pq_t
 TXT MT_PATIN
 lda modo
 cmp #2
 bne :+
 TXT MT_JUG
 lda pq_t
 clc
 adc #'1'
 jsr tput
: stz m_fil
 ldx pq_t
 lda pq_q,x
 sta quien
@todo: lda #0      ; el nombre entero
 ldy #16
 jsr ficha
 ldx #34           ; cual de los cuatro es
 lda #8
 jsr en
 lda quien
 clc
 adc #'1'
 jsr tput
 lda modo          ; y de donde sale: Tony Jauks (3) no es de Lemonglade. En el pique, ahi pone que jugador elige
 cmp #2
 beq :+
 lda #<MT_CASA
 sta p1
 lda #>MT_CASA
 sta p1+1
 lda quien         ; 0-2 -> 0; 3 -> 2
 inc
 lsr
 and #2
 tay
 jsr tpt
:
 lda #1
 sta m_pin
@cur: lda #'f'      ; ---- marca del renglon
 jsr @marca
@e: jsr tic
 bne @ev
 lda m_pin
 beq @e
 jsr @pinta
 bra @e
@ev: lda #' '
 jsr @marca
 lda mev
 bit #M_SI+M_NO
 bne @va
 bit #4
 bne @ar
 bit #8
 bne @ab
 ldx m_fil
 bne @mej
 lsr               ; otro patinador
 lda quien
 bcc :+
 dec
 bpl :++
 lda #3
 bra :++
: inc
 cmp #4
 bcc :+
 lda #0
: sta quien
 bra @todo
@va: and #M_SI
 bne @si
 jmp @no
@ar: dec m_fil
 bpl @cur
 lda #4
 bra :+
@ab: lda m_fil
 inc
 cmp #5
 bcc :+
 lda #0
: sta m_fil
 bra @cur
@mej: lsr
 bcc @mas
 lda mejoras-1,x
 beq @cur
 dec mejoras-1,x
 bra @med
@mas: jsr libres
 beq @cur1
 ldx m_fil
 lda mejoras-1,x
 cmp #10
 bcs @cur1
 inc mejoras-1,x
@med: lda m_pin     ; las barras, otra vez; si faltaba algo de antes, tambien
 beq :+
 cmp #5
 bcc :++
: lda #5
 sta m_pin
:
@cur1: jmp @cur
@si: ldx pq_t
 lda quien
 sta pq_q,x
 lda modo
 cmp #2
 bne :+
 txa
 bne @j1
 lda #E_RIVAL
 rts
@j1: stz pq_t       ; abre la ronda el primero
 lda pq_q
 sta quien
: lda #E_PARQUE
 rts
@no: lda pq_t
 beq :+
 lda #E_PATIN
 rts
: lda #E_MODO
 rts
@marca: pha
 lda #13
 sta tcol
 lda m_fil
 dec
 jsr @fila
 pla
 jmp tput
@fila: bmi :+       ; renglon A (0-3; -1 = el nombre) -> tfil
 sta tfil
 asl
 asl
 adc tfil
 asl
 adc #73
 sta tfil
 rts
: lda #28
 sta tfil
 rts
; ---- lo que va detras: 1 retrato; 2-4 quien es; 5-8 las barras; 9-14 especial, habilidad, que hace y su historia
@pinta: ldx m_pin
 inc m_pin
 dex
 beq @ret
 cpx #4
 bcc @lin
 cpx #8
 bcc @bar
 cpx #13
 bne :+
 stz m_pin
: dex
 dex
 dex
 dex
@lin: txa
 ldy #8
 jmp ficha
@ret: ldx #1
 lda #24
 jsr en
 stz ts
 lda quien         ; $1200/4 = $480 cada uno
 asl
 asl
 asl
 adc quien
 lsr
 ror ts
 clc
 adc #>MI_RET
 sta ts+1
 lda #$7F
 sta tmsk
 ldx #12
 ldy #96
 jmp timg
@bar: txa           ; lo propio, rayado; lo ganado, macizo
 sbc #3            ; C=0: menos 4
 sta t5
 bne :++
 lda #1
 sta tbor
 jsr libres
 beq :+
 lda #$7F          ; si queda alguno, que se vea
 sta tinv
: TXT MT_LIBRES
 lda m_lib
 jsr n99
: lda #26
 sta tcol
 lda t5
 jsr @fila
 lda t5
 ldy quien
 cmp fuer,y
 beq :+
 lda #0
 .byte $2C
: lda #3
 ldy #'`'
 jsr rep
 ldx t5
 lda mejoras,x
 ldy #'#'
 jsr rep
: lda #'_'
 ldx tcol
 cpx #39
 bcs :+
 jsr tput
 bra :-
: rts
fuer=fuerte
; cadena A (0-9) de su ficha, y en negro lo que quede a la derecha en Y filas
ficha: phy
 asl
 ldy quien         ; veinte octetos por patinador
 beq :++
: clc
 adc #20
 dey
 bne :-
: tay
 lda #<MT_FICHA
 sta p1
 lda #>MT_FICHA
 sta p1+1
 jsr tpt
 ply
borde: lda #40
 sec
 sbc tcol
 beq :+
 tax
 lda #0
 jmp trec
: rts
; A veces el signo Y
rep: tax
 beq @r
: phx
 phy
 tya
 jsr tput
 ply
 plx
 dex
 bne :-
@r: rts
; numero A (0-99)
n99: ldx #'0'-1
 sec
: inx
 sbc #10
 bcs :-
 adc #10+'0'
 pha
 txa
 cmp #'0'
 bne :+
 lda #' '
: jsr tput
 pla
 jmp tput

; ---------------- parque
e_parque: TXT MT_PARQUE
 lda modo
 bne :+
 jsr pon_clave
: ldx #5           ; a la derecha de cada nombre, como va
@s: stx t5
 lda #15
 sta tcol
 txa
 jsr @fila
 jsr abierto
 bcs :+
 lda #'['
 jsr tput
 bra :++
: lda modo
 bne :+
 lda hechos,x
 jsr unos
 ora #'0'
 jsr tput
: ldx t5
 dex
 bpl @s
 lda parque
 sta m_cur
 lda #<MT_PARS
 ldx #>MT_PARS
 ldy #6
 jsr lini
@v: lda m_cur      ; al moverse, solo la marca: lo demas va detras, a trozos, como en el patinador
 sta m_fil
 lda #1
 sta m_pin
@e: jsr lpaso
 bne @p
 lda m_cur
 cmp m_fil
 bne @v
 lda m_pin
 beq @e
 jsr @pinta
 bra @e
@p: and #M_NO
 beq @si
 lda modo
 cmp #2
 bne :+
 lda #E_RIVAL
 rts
: lda #E_PATIN
 rts
@si: ldx m_cur
 jsr abierto
 bcs :+
 lda #SFX_CAIDA
 jsr snd
 bra @e
: stx parque
 lda #E_JUGAR
 rts
@fila: sta tfil     ; renglon A del parque -> tfil
 asl
 asl
 asl
 sec
 sbc tfil
 asl
 adc #28
 sta tfil
 rts
; ---- 1 y 2, la postal, rayada si esta cerrado; 3, el pueblo; 4, como es; 5-9, los objetivos; 10, el record; 11, el jurado
@pinta: ldx m_pin
 inc m_pin
 cpx #3
 bcc @post
 beq @lug
 cpx #4
 bne @txt
 lda #<MT_COMO
 ldx #>MT_COMO
 bra :+
@lug: ldx #19
 lda #104
 jsr en
 lda #<MT_LUGAR
 ldx #>MT_LUGAR
: sta p1
 stx p1+1
 lda m_cur
 asl
 tay
 jmp tpt
@post: stx t5
 ldx m_cur
 ldy #$7F
 jsr abierto
 bcs :+
 ldy #$55
: sty tmsk
 lda MT_POSL,x
 sta ts
 lda MT_POSH,x
 sta ts+1
 lda #24
 lsr t5
 bcs :+
 lda ts            ; la segunda mitad
 adc #<800
 sta ts
 lda ts+1
 adc #>800
 sta ts+1
 lda #64
: ldx #19
 jsr en
 ldx #20
 ldy #40
 jmp timg
@txt: cpx #10
 bcc :+
 jmp @fin
:
 txa               ; renglon 0-4
 sbc #4            ; C=0: menos 5
 sta t5
 asl
 asl
 asl
 adc t5
 adc #127
 ldx #0
 jsr en
 lda #0
 ldx #40
 ldy #8
 jsr trec
 ldx m_cur
 jsr abierto
 lda #<MT_NADA      ; cerrado, o en libre y pique: dos frases y nada mas
 sta p1
 lda #>MT_NADA
 sta p1+1
 lda #0
 bcc :+
 lda modo
 beq @obj
 lda #2
: ldx t5
 beq @r
 cpx #3
 bcs @r
 dex
 beq :+
 inc
: ldx #1
 stx tcol
 asl
 tay
 jmp tpt
@obj: lda #1        ; su marca, lo que hay que hacer y, en los dos primeros, la cifra
 sta tcol
 ldy t5
 ldx m_cur
 lda hechos,x
 and hbit,y
 beq :+
 lda #']'
 .byte $2C
: lda #$5C
 jsr tput
 inc tcol
 lda #<MT_OBJS
 sta p1
 lda #>MT_OBJS
 sta p1+1
 lda t5
 cmp #3
 bcc :+
 adc m_cur         ; C=1: los dos de cada parque van detras de los tres comunes
 adc m_cur
 dec
: asl
 tay
 jsr tpt
 lda t5
 cmp #2
 bcs @r
 ldx #22
 stx tcol
 ldx parque        ; h_cifra mira el parque
 phx
 ldx m_cur
 stx parque
 jsr h_cifra
 jsr txtnum
 pla
 sta parque
@r: rts
@fin: bne @jur
 ldx #20           ; el record, a la derecha de la clave
 lda #183
 jsr @bor
 ldx m_cur
 jsr abierto
 bcc @r
 lda modo
 bne @r
 TXT MT_RECORD
 lda m_cur
 jsr drec
 jmp txtnum
@jur: stz m_pin
 ldx #0
 lda #172
 jsr @bor
 lda modo
 bne @r
 ldx m_cur
 cpx #5
 bne @r
 jsr abierto
 bcc @r
 TXT MT_JURADO
 lda #<jurado
 ldx #>jurado
 jmp txtnum
@bor: jsr en        ; de la columna X al borde, en la fila A
 ldy #8
 jmp borde
; ---- teclearla, o elegir letras con la palanca
e_clave: TXT MT_CLAVE
 ldx #31
: phx
 lda #0
 jsr @letra
 plx
 dex
 bpl :-
 stz m_cur
 stz m_tec
 ldx #7
 lda #'_'
: sta clave,x
 dex
 bpl :-
 stz m_n           ; letras puestas
@v: jsr @ver
@c: ldx m_cur
 lda #$7F
 jsr @letra
@e: jsr tic
 ldy ikey
 bne :+
 tax
 beq @e
: lda m_tec         ; a la primera pulsacion se quita el aviso de error
 lsr
 beq :+
 stz m_tec
 stz tcol
 lda #165
 sta tfil
 lda #0
 ldx #40
 ldy #9
 jsr trec
: lda mev
 ldy ikey
 bne @t
 bit #M_SI
 beq :+
 jmp @pon
: bit #M_NO
 beq :+
 jmp @qui
:
@mu: stz m_tec     ; mover
 pha
 ldx m_cur
 lda #0
 jsr @letra
 pla
 ldx m_cur
 lsr
 bcc :+
 dex
: lsr
 bcc :+
 inx
: lsr
 bcc :+
 pha
 txa
 sbc #8
 tax
 pla
: lsr
 bcc :+
 txa
 adc #7
 tax
: txa
 and #31
 sta m_cur
 bra @c
@t: cpy #$1B       ; tecla
 bne :+
 lda #E_MODO
 rts
: cpy #$7F
 bne :+
 jmp @qui
:
 cpy #$0D
 beq @pon
 cpy #' '
 bne :+
 lda m_tec         ; el hueco de en medio, si se esta tecleando, no es la letra marcada
 beq @pon
 jmp @e
: ldx #31
 tya
: cmp kabc,x
 beq @tec
 dex
 bpl :-
 lda mev
 and #15
 beq :+
 jmp @mu
: jmp @e
@tec: lda #1       ; una letra tecleada; si ya estaban las ocho, empieza otra clave
 sta m_tec
 lda m_n
 cmp #8
 bcc @le
 phx
 ldx #7
 lda #'_'
: sta clave,x
 dex
 bpl :-
 stz m_n
 plx
 bra @le
@pon: ldx m_cur
 lda m_n           ; con las ocho puestas, se vuelve a probar
 cmp #8
 bcs @prue
@le: lda kabc,x
 ldx m_n
 sta clave,x
 inc m_n
 cpx #7
 beq @prue
 jmp @v
@prue: jsr @ver
 jsr miraclave
 lda #SFX_ESPECIAL
 bcc @si
 lda #SFX_CAIDA    ; mala: se queda puesta, para poder corregirla
 jsr snd
 lda #2
 sta m_tec
 TXT MT_MAL
 jmp @c
@qui: ldx m_n
 beq @no
 dex
 stx m_n
 lda #'_'
 sta clave,x
 jmp @v
@ver: ldx #13
 lda #44
 jsr en
 lda #1
 sta tmod
 jsr verclave
 stz tmod
 rts
@no: lda #E_MODO
 rts
@si: jsr snd
 stz modo
 ldx #5            ; al ultimo parque abierto
: jsr abierto
 dex
 bcc :-
 inx
 stx parque
 lda #E_PATIN
 rts
@letra: sta tinv
 lda #1
 sta tbor
 stx t5
 txa
 and #7
 sta t0
 asl
 adc t0
 adc #7
 sta tcol
 txa
 and #$18
 sta t0
 asl
 adc t0
 lsr
 adc #76
 sta tfil
 lda #' '
 jsr tput
 ldx t5
 lda kabc,x
 jsr tput
 lda #' '
 jsr tput
 stz tinv
 stz tbor
 rts

; clave -> hechos y mejoras. C=1 si esta mal (y no toca nada)
miraclave: ldx #4
: stz kb,x
 dex
 bpl :-
 ldx #7
@c: stx t5
 lda #13
 cpx #0
 beq :+
 lda clave-1,x
 jsr @num
: sta t4
 lda clave,x
 jsr @num
 sec
 sbc t4
 sec
 sbc #11
 and #31
 ldx #32
 jsr kma
 ldx t5
 dex
 bpl @c
 ldx #19
 jsr kdm
 cmp #7
 beq :+
 jmp @mal
:
 ldx #2
 jsr kdm
 pha               ; 1 = quedaban puntos sueltos
 ldx #2
: phx
 ldx #11
 jsr kdm
 plx
 sta hb+8,x
 dex
 bpl :-
 ldx #7
 jsr kdm
 sta t5
 stz t4
 ldx #5
@p: phx
 ldx #12
 jsr kdm
 plx
 cpx t5
 bcc :+            ; completo
 beq @i
 tay               ; los que aun no se han abierto, a cero
 bne @mal1
@i: clc
 adc #12
: tay
 lda ktab12,y
 sta h_mej,x
 phx
 jsr unos
 plx
 clc
 adc t4
 sta t4
 dex
 bpl @p
 lda kb
 ora kb+1
 ora kb+2
 ora kb+3
 ora kb+4
 bne @mal1
 lda t4            ; lo que queda para GIRO
 ldx #2
 sec
: sbc hb+8,x
 bcc @mal1
 dex
 bpl :-
 plx
 beq :+
 lda #0
: cmp #11
 bcs @mal
 sta mejoras+3
 ldx #2
: lda hb+8,x
 sta mejoras,x
 dex
 bpl :-
 ldx #5
: lda h_mej,x
 sta hechos,x
 dex
 bpl :-
 clc
 rts
@mal1: pla
@mal: sec
 rts
@num: ldy #31      ; letra -> 0-31
: cmp kabc,y
 beq :+
 dey
 bne :-
: tya
 rts
h_mej=h_pun       ; 6, prestados del marcador
; ---------------- clave: 8 signos de 5 bits. Lleva, en base mixta, los objetivos (cada parque abierto ha pasado por tres del anterior: 12
; casos por parque), en que se han gastado las mejoras y una comprobacion
; kb = kb*X + A
kma: sta t0
 stx t1
 ldx #0
@l: phx
 lda kb,x
 ldx t1
 jsr mul
 tay
 plx
 lda ma
 clc
 adc t0
 sta kb,x
 tya
 adc #0
 sta t0
 inx
 cpx #5
 bne @l
 rts
; kb = kb/X, A = resto
kdm: stx t1
 lda #0
 ldy #40
@l: asl kb
 rol kb+1
 rol kb+2
 rol kb+3
 rol kb+4
 rol
 cmp t1
 bcc :+
 sbc t1
 inc kb
: dey
 bne @l
 rts
ktab12: .byte 28,13,21,25,29,7,11,19,15,23,27,31, 0,4,8,16,12,20,24,1,5,9,17,3   ; con tres o mas objetivos; con menos
kabc: .byte "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
hazclave: ldx #4
: stz kb,x
 dex
 bpl :-
 stz t5            ; parques con tres o mas
 ldy #0
@p: lda hechos,y
 bit #2            ; locos lleva dentro puntos
 beq :+
 ora #1
: ldx #23
: cmp ktab12,x
 beq :+
 dex
 bpl :-
: txa
 cpx #12
 bcs :+
 inc t5
: ldx #0
@r: cmp #12
 bcc :+
 sbc #12
: ldx #12
 phy
 jsr kma
 ply
 iny
 cpy #6
 bne @p
 lda t5
 ldx #7
 jsr kma
 ldy #0
: lda mejoras,y
 ldx #11
 phy
 jsr kma
 ply
 iny
 cpy #3
 bne :-
 jsr libres        ; si quedan puntos sin gastar, los de GIRO se devuelven
 cmp #1
 lda #0
 rol
 ldx #2
 jsr kma
 lda #7
 ldx #19
 jsr kma
 ldx #0            ; a letras: cada una depende de la anterior
 lda #13
 sta t5
@c: phx
 ldx #32
 jsr kdm
 plx
 clc               ; cada letra depende de la anterior
 adc t5
 adc #11
 and #31
 sta t5
 tay
 lda kabc,y
 sta clave,x
 inx
 cpx #8
 bne @c
 rts
; escribe la clave en tcol,tfil
pon_clave: jsr di
 .byte "CLAVE ",0
 jsr hazclave
verclave: ldx #0
: lda clave,x
 phx
 jsr tput
 plx
 inx
 cpx #4
 bne :+
 inc tcol
: cpx #8
 bne :--
 rts
.endif
