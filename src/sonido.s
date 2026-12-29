; ===== SONIDO Y MUSICA ===== altavoz de 1 bit ($C030), sin interrupciones. Melodias, efectos y tablas: tools/musica.py
; Durante la partida solo se suena dentro de `flip`, con los ciclos que sobran hasta el retrazo: al fotograma no se le quita nada.
; Ofrece: snd_init | snd (A = SFX_xxx; conserva X e Y) | snd_idle (la llama flip) | mus_portada (bloqueante; vuelve con A = tecla, 0 = boton)
;         mus_ini / mus_fin: poner la base ritmica desde el primer compas / callarla y dejar la tecla M en paz (menus, claves)
.segment "BSS"
mus_on: .res 1    ; 1 = el jugador quiere base ritmica (tecla M)
mus_ac: .res 1    ; 1 = estamos donde toca que suene (mus_ini/mus_fin)
sfx_n: .res 1     ; efecto recien pedido
sfx_p: .res 1     ; prioridad del que suena (0 = ninguno)
sfx_a: .res 2     ; por donde va
sfx_g: .res 1     ; fotogramas que le quedan al roce del rail
sfx_s: .res 1     ; lo que se acorta el periodo: cada truco de un combo suena mas agudo que el anterior
m_or: .res 1      ; base ritmica: compas en la lista,
m_fr: .res 1      ; semicorchea (0-15)
m_tk: .res 1      ; campos de TV dentro de ella (0-3)
m_dv: .res 1      ; y campos que hay que sumarle
sem: .res 1       ; semilla del ruido
.segment "LC"
snd_init: stz sfx_p
 stz sfx_g
 stz sfx_n
 lda #1
 sta mus_on
 sta sem
mus_ini: stz m_or
 stz m_fr
 stz m_tk
 stz m_dv
 lda #1
 sta mus_ac
 rts
mus_fin: stz mus_ac
 rts
snd: phx
 tax
 cpx #SFX_GRIND
 beq @g
 lda sfxpr-1,x
 cmp sfx_p
 bcc @x            ; suena algo que importa mas
 sta sfx_p
 stx sfx_n
 lda #0
 cpx #SFX_TRUCO
 bne :++
 lda mult
 cmp #6
 bcc :+
 lda #6
: asl
: sta sfx_s
@x: plx
 rts
@g: lda #2
 sta sfx_g
 plx
 rts
snd_idle: bit $C08B  ; banco 1 de $D000 y vuelta
 bit $C08B
 jsr s1
 bra bco2
mus_portada: bit $C08B
 bit $C08B
 jsr portmus
bco2: bit $C083
 bit $C083
 rts

.segment "LCD1"
; ---------- PORTADA: dos voces y percusion ----------
; Cada voz es un acumulador de fase de 16 bits comparado con un ancho de pulso. El altavoz esta media vuelta del lazo al nivel de la voz 1
; y media al de la 2: su membrana hace la suma (portadora de 16 kHz). Hay dos copias del lazo, una por estado del altavoz, y todos los
; caminos tardan lo mismo: 63 ciclos. TF = 256 vueltas mas el papeleo (~16,3 ms); 5 TF = una semicorchea.
V1=$00            ; las dos voces, 16 octetos cada una
V2=$10
V_INC=2           ; +0 fase (2), +2 incremento (2), +4 ancho
V_DUTY=4
V_PTR=5           ; 2: por donde va su partitura
V_DUR=7           ; semicorcheas que le quedan a la nota
V_LEN=8           ; duracion en vigor
V_NOTE=9
V_ENV=$A          ; posicion en la envolvente
V_ARP=$B          ; y en el arpegio o vibrato
V_INS=$C
lev=$50           ; nivel del altavoz: 0/1
nh=$51            ; ruido de 16 bits (2)
dr=$53            ; percusion en curso
tcnt=$54
fcnt=$55
mor=$56           ; posicion en el orden
bst=$57           ; 3: hay que soltarlo todo antes; 2: suelto; 1: boton visto una vez
dptr=p0           ; 2: percusion del bloque
.macro VOZ v      ; 23 ciclos; C=0 -> nivel 1
 clc
 lda v
 adc v+V_INC
 sta v
 lda v+1
 adc v+V_INC+1
 sta v+1
 cmp v+V_DUTY
.endmacro
.macro SISEO v    ; 22 ciclos; C al azar
 lsr nh
 ror nh+1
 lda #0
 bcc *+4
 lda #$B4
 eor nh
 sta nh
.endmacro
.macro LAZO UNO   ; X = vueltas. A la salida lev = nivel en que se queda
 .local a0,a1,b0,b1,qa0,qa1,qb0,qb1,f0,f1
 lda lev
 bne a1
a0: UNO V1
 bcs qa0
 sta $C030
b1: VOZ V2
 bcc qb1
 sta $C030
 dex
 bne a0
f0: stz lev
 rts
qa0: bra b0
qb1: bit lev
 dex
 bne a1
f1: lda #1
 sta lev
 rts
a1: UNO V1
 bcc qa1
 sta $C030
b0: VOZ V2
 bcs qb0
 sta $C030
 dex
 bne a1
 bra f1
qa1: bra b1
qb0: bit lev
 dex
 bne a0
 bra f0
.endmacro
lvoz: LAZO VOZ
lrui: LAZO SISEO
.assert >lvoz=>(*-1),lderror,"los lazos de la musica cruzan de pagina"

portmus: ldx #$1F
: stz 0,x
 dex
 bpl :-
 stz lev
 stz dr
 stz mor
 lda #1
 sta nh
 lda #3
 sta bst
 sta $C010
@bl: ldx mor       ; ---- bloque de 2 compases
 lda ord1,x
 bne :+            ; 0: vuelta a empezar (sin la entrada)
 ldx #ORD_BUCLE
 stx mor
 lda ord1,x
: tay
 lda patl,y
 sta V1+V_PTR
 lda path,y
 sta V1+V_PTR+1
 lda ord2,x
 tay
 lda patl,y
 sta V2+V_PTR
 lda path,y
 sta V2+V_PTR+1
 lda ordd,x
 tay
 lda patl,y
 sta dptr
 lda path,y
 sta dptr+1
 inc mor
 lda #1
 sta V1+V_DUR
 sta V2+V_DUR
 lda #32
 sta fcnt
@fi: ldx #V1       ; ---- semicorchea
 jsr evento
 ldx #V2
 jsr evento
 lda (dptr)
 tay
 lda fcnt
 lsr               ; par: nibble bajo
 tya
 bcc @lo
 lsr
 lsr
 lsr
 lsr
 inc dptr
 bne @lo
 inc dptr+1
@lo: and #$0F
 beq :+            ; sin golpe nuevo sigue la cola del anterior
 sta dr
: lda #5
 sta tcnt
@tf: ldx #V1       ; ---- TF: envolventes, arpegios y golpe
 jsr prepara
 ldx #V2
 jsr prepara
 ldx dr
 beq @nd
 lda dsig,x
 sta dr
 jsr @go
 bra @te
@go: lda dpar,x    ; bit 7: bombo o timbal (posicion en dkt); si no, vueltas de ruido (0 = las 256)
 bmi golpe
 pha
 cpx #D_CAJA
 bne :+
 lda #<CAJA_INC    ; la caja lleva cuerpo en la voz 2
 sta V2+V_INC
 lda #>CAJA_INC
 sta V2+V_INC+1
: pla
 tax
 pha
 jsr lrui
 pla
 beq @r
 eor #$FF          ; y el resto, voces
 inc
 tax
 jmp lvoz
@r: rts
@nd: ldx #0
 jsr lvoz
@te: lda $C000     ; ---- tecla o boton
 bmi @tec
 lda $C061
 ora $C062
 bmi @bo
 lda bst
 cmp #3
 bne :+
 lda $C010         ; tampoco vale una tecla que ya venia apretada
 bmi @no
: lda #2
 sta bst
@no: dec tcnt
 beq :+
 jmp @tf
: dec fcnt
 beq :+
 jmp @fi
: jmp @bl
@bo: lda bst
 cmp #3
 beq @no           ; ya venia apretado
 dec bst           ; dos veces seguidas, por si es un parasito
 bne @no
 lda #0
 bra pulsado
@tec: ldx bst
 cpx #3
 bne pulsado
 sta $C010         ; es su repeticion
 bra @no
golpe: and #$7F
 tay
 stz V1
 stz V1+1
 stz V2
 stz V2+1
 lda #$80
 sta V1+V_DUTY
 sta V2+V_DUTY
@k: lda dkt,y
 sta V1+V_INC
 sta V2+V_INC
 lda dkt+1,y
 sta V1+V_INC+1
 sta V2+V_INC+1
 ldx #64
 jsr lvoz
 iny
 iny
 tya
 and #7
 bne @k
 rts
pulsado: and #$7F
 sta $C010
 pha
 lda $C061         ; que `input` no lo tome por recien apretado
 asl
 lda #0
 rol
 bit $C062
 bpl :+
 ora #2
: sta ibtn
 lda $C019
 and #$80
 sta vlast
 stz vcnt
 pla
 rts
; X = voz: siguiente nota si le toca. Partitura: 1-$7E nota, 0 silencio, $7F ligadura, $80+n duracion, $C0+i instrumento
evento: dec V_DUR,x
 bne @x
@l: lda (V_PTR,x)
 inc V_PTR,x
 bne :+
 inc V_PTR+1,x
: tay
 bmi @cm
 beq @si
 cmp #$7F
 beq @du
 sta V_NOTE,x
 ldy V_INS,x
 lda insa,y
 sta V_ARP,x
 lda inse,y
@si: sta V_ENV,x   ; la envolvente 0 es el silencio
@du: lda V_LEN,x
 sta V_DUR,x
@x: rts
@cm: cmp #$C0
 bcs :+
 and #$3F
 sta V_LEN,x
 bra @l
: and #$0F
 sta V_INS,x
 bra @l
; X = voz: ancho e incremento de este TF
prepara: ldy V_ENV,x
 lda envt,y
 sta V_DUTY,x
 lda envt+1,y
 cmp #$FF          ; se queda en el ultimo
 beq :+
 inc V_ENV,x
: ldy V_ARP,x
 lda arpn,y
 sta V_ARP,x
 lda arpd,y        ; desafinado del vibrato
 pha
 lda arpo,y
 clc
 adc V_NOTE,x
 tay
 pla
 adc ftl,y
 sta V_INC,x
 lda fth,y
 adc #0
 sta V_INC+1,x
 rts

; ---------- PARTIDA: lo que sobra de cada fotograma ----------
; Un programa es una ristra de pasos de 6 octetos {ancho, N, periodo (8.8), barrido por periodo (8.8)}. Ancho 0 = ruido, con el periodo
; bajo como mascara. N periodos (0 = hasta el retrazo). $FF = calla lo que quede de fotograma; $FE = fin del efecto.
q=$00             ; 2: programa
zW=$02
zN=$03
zP=$04            ; 2
zS=$06            ; 2
zF=$08
zL=$09
zM=$0A
n0=$0B
roz=$0C          ; hay roce en este fotograma
fil=$0D           ; fila de la base
zO=$0E            ; lo que se le quita al periodo
; Todas las cuentas se hacen al empezar, con tiempo de sobra; en cuanto llega el retrazo se vuelve a `flip` sin mas
s1: VPOLL
 lda vcnt
 cmp stm
 bcc :+
 jmp tarde         ; no sobra nada: el efecto espera a otro fotograma
: lda mus_ac
 beq @nm
 lda ikey
 cmp #'M'
 bne @nm
 stz ikey
 lda mus_on
 eor #1
 sta mus_on
@nm: lda m_dv      ; ---- la base cuenta campos de TV: no se atrasa aunque un fotograma se pase
 stz m_dv
 clc
 adc m_tk
@r: cmp #4
 bcc @g
 sbc #4
 inc m_fr
 ldx m_fr
 cpx #16
 bcc @r
 stz m_fr
 inc m_or
 ldx m_or
 ldy rorden,x
 iny
 bne @r            ; $FF: vuelta a empezar
 stz m_or
 bra @r
@g: sta m_tk
 stz zO
 lda sfx_g
 sta roz
 beq :+
 dec sfx_g
: ldx sfx_n
 beq :+
 stz sfx_n
 lda sfxl-1,x
 sta sfx_a
 lda sfxh-1,x
 sta sfx_a+1
: lda sfx_p
 beq @ri
 lda sfx_s
 sta zO
 lda sfx_a         ; ---- efecto: se apunta donde sigue en el fotograma que viene y se toca lo de este
 sta q
 pha
 lda sfx_a+1
 sta q+1
 pha
@s: lda (q)
 cmp #$FF
 beq @un
 ldy #1
 lda (q),y
 tax
 lda #6
 jsr qmas
 txa
 bne @s
 bra @fi
@un: lda #1
 jsr qmas
@fi: lda (q)
 cmp #$FE
 bne :+
 stz sfx_p
: lda q
 sta sfx_a
 lda q+1
 sta sfx_a+1
 plx
 pla
 bra @to
@ri: lda mus_on    ; ---- base ritmica
 and mus_ac
 beq @gr
 ldx m_or
 lda rorden,x
 ora m_fr
 tay
 lda rfilas,y      ; bits 7-6 golpe, 5-0 nota
 beq @gr
 sta fil
 asl
 rol
 rol
 and #3
 tay               ; golpe
 lda m_tk
 cmp #2
 bcs @co
 tya
 beq :+
 lda rgl-1,y
 ldx rgh-1,y
 jsr prog
 bcs tarde
: lda roz          ; el roce del rail deja sonar los golpes, no las notas
 bne @gr
 lda fil
 and #$3F
 beq calla
 ldy #0
 bra @no
@co: lda roz       ; segundo fotograma de la nota: su cola, o entera si el golpe le quito sitio
 bne @gr
 lda fil
 and #$3F
 beq calla
 cmp #NACORDE      ; los rasgueos no tienen cola
 bcs calla
 cpy #1
 ldy #0
 bcs @no
 ldy #6
@no: tax
 tya
 clc
 adc rnl-1,x
 ldy rnh-1,x
 bcc :+
 iny
: phy
 plx
 bra @to
@gr: lda roz
 beq calla
 lda frame
 lsr
 and #3
 tay
 lda roce_l,y
 ldx roce_h,y
@to: jsr prog
 bcs tarde
calla: VPOLL
 lda vcnt
 cmp stm
 bcc calla
tarde: lda vcnt
 clc
 adc m_dv
 bmi :+            ; mas de 2,5 s sin un hueco: da igual ya
 sta m_dv
: rts
qmas: clc
 adc q
 sta q
 bcc :+
 inc q+1
: rts
; toca el programa A/X. Vuelve con C=1 si se ha acabado el tiempo, C=0 si se ha acabado el programa
prog: sta q
 stx q+1
@p: lda (q)
 cmp #$FE
 bcs @na
 ldy #5
: lda (q),y
 sta zW,y
 dey
 bpl :-
 lda zN
 sta n0
 stz zF
 lda zW
 beq @ru
 lda zP+1
 sec
 sbc zO
 sta zP+1
@t: jsr tono
 bcs @v
 lda n0
 beq @t
@sg: lda #6
 jsr qmas
 bra @p
@ru: lda zP
 sta zM
 stz zP
 lda sem
 and #$7F
 ora #1
 sta zL
@r: jsr ruido
 bcs @v
 lda n0
 beq @r
 bra @sg
@na: clc
@v: rts
; onda de zW*14+18 ciclos arriba y zP*20+37 abajo (la fraccion de zP se reparte entre periodos, asi que la media es exacta)
tono: sta $C030
 ldx zW
@a: lda $C019
 eor vlast
 bmi @ea
@ar: dex
 bne @a
 sta $C030
 clc
 lda zP
 adc zS
 sta zP
 lda zP+1
 adc zS+1
 sta zP+1
 clc
 lda zF
 adc zP
 sta zF
 lda zP+1
 adc #0
 tax
@b: lda $C019
 eor vlast
 bmi @eb
@br: nop
 nop
 nop
 dex
 bne @b
 dec zN
 bne tono
 clc
 rts
@ea: jsr vedge
 lda vcnt
 cmp stm
 bcc @ar
 sta $C030
 rts
@eb: jsr vedge
 lda vcnt
 cmp stm
 bcc @br
 rts
.assert >tono=>(*-1),lderror,"tono cruza de pagina: desafina"
ruido: lda zL
 lsr
 bcc :+
 eor zM
 sta $C030
: sta zL
 clc
 lda zP
 adc zS
 sta zP
 lda zP+1
 adc zS+1
 sta zP+1
 tax
@w: lda $C019
 eor vlast
 bmi @e
@wr: dex
 bne @w
 dec zN
 bne ruido
 lda zL
 sta sem
 clc
 rts
@e: jsr vedge
 lda vcnt
 cmp stm
 bcc @wr
 lda zL
 sta sem
 rts
.include "musica.inc"
