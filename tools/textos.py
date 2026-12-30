"""Textos de los menus y sus direcciones ($A800, en el paquete MENUS). Lo usa tools/portada.py; los simbolos MT_xxx y MI_xxx llegan a src/menus.s por build/menus.inc."""
# ---------------------------------------------------------------- textos de los menus
TILDES=dict(zip('ÁÉÍÓÚÑÜ¡¿×','aeiouny{}^'))
def s(*P):
    """trozos: enteros (codigos de txt, ver src/texto.s) y texto"""
    o=bytearray()
    for p in P:
        if isinstance(p,int): o.append(p)
        else: o+=bytes(ord(TILDES.get(c,c)) for c in p)
    return bytes(o)+b'\0'
def en(c,f,*P): return (1,c,f)+P
def centro(f,t,*mod): return en((40-len(t))//2,f,*mod,t)
# la ficha de cada uno: nombre entero (12 en grande), tres renglones de presentacion (24), especial, habilidad y que hace (26)
# y su historia, tres renglones de 38 que acaban explicando en que es fuerte (src/skater.s, `fuerte`)
FICHA=[('ODÍN DEL RÍO','SKATER DE MARÍN. HOY ES','INGENIERO WEB EN DUBÁI,','DONDE CASI NUNCA LLUEVE.','SOL Y CAÑA: A LA BARTOLA','GAMBERRO','SI ROMPE ALGO, 500 PUNTOS',
  'LE PIERDEN EL SOL, LAS CAÑAS, LOS','PECHOS Y HACER EL GAMBERRO. PATINA CON','LA CERVEZA EN LA MANO Y NO TIRA GOTA.'),
 ('IAGO LASTRA','PROGRAMADOR WEB DE','PONTEVEDRA, LIBERAL Y','CERVECERO.','MANO INVISIBLE DEL MERCADO','RECURRE LA MULTA','LA PRIMERA NO LA PAGA',
  'CERVEZA, POLÍTICA Y LIBRE MERCADO.','LLÉVALE LA CONTRARIA Y SALTA A LA','MÍNIMA: POR ESO NADIE SALTA MÁS.'),
 ('G.RICH','PROGRAMADOR WEB Y DJ.','DE MARÍN. CAFETERO, PERO','DE ESPECIALIDAD.','SCRATCH CON LA TABLA','PEGA UN GRITO','DEJA CLAVADA A LA LOCAL',
  'MUELE EL CAFÉ, PINCHA Y GRITA, TODO A','LA VEZ. LLEVA CINCO EXPRESOS ENCIMA:','POR ESO NADIE CORRE MÁS.'),
 ('TONY JAUKS','VINO DE CALIFORNIA A UN','CAMPEONATO EN MARÍN Y SE','QUEDÓ POR EL PULPO.','900 Y PICO: ES UNA PEONZA','¿ERES TÚ?','LA LOCAL TE DEJA ANTES',
  'TODOS DICEN QUE SE PARECE A ALGUIEN.','ÉL LO NIEGA, DA MEDIA VUELTA Y SE VA.','O DOS Y MEDIA: POR ESO NADIE GIRA MÁS.')]
SITIO_FICHA=((15,24,12),(15,43,24),(15,52,24),(15,61,24),(13,124,26),(13,134,26),(13,143,26),(1,155,38),(1,164,38),(1,173,38))    # columna, fila y letras que caben
def ficha(q):
    o=[]
    for i,((c,f,n),t) in enumerate(zip(SITIO_FICHA,q)): assert len(t)<=n,t; o.append(s(1,c,f,*[4]*(i==0),t))
    return o
# de donde es cada sitio, como es (38), lo que se rompe y su gato: tiene que casar con tools/niveles y con src/objetos.s
PARQUE=[('MOLLABAO','PONTEVEDRA','BAJO LA AUTOPISTA: AQUÍ NUNCA LLUEVE.','ROMPE CINCO LITRONAS','SALUDA AL GATO LIMÓN'),
 ('EL PUERTO','MARÍN','LONJA, GRÚAS Y PESQUEROS, AL AMANECER.','ROMPE CINCO CAJAS DE PESCADO','SALUDA A LA GATA SARDINA'),
 ('PORTOCELO','MARÍN','NOCHE DE SAN XOÁN: SALTA LAS HOGUERAS.','REVIENTA CINCO NEVERAS','SALUDA A LA GATA MEIGA'),
 ('EL LÉREZ','PONTEVEDRA','DE PUENTE A PUENTE. SI CAES, TE MOJAS.','TUMBA CINCO VALLAS DE OBRA','SALUDA A LA GATA LAMPREA'),
 ('LA ALAMEDA','MARÍN','FAROLAS, BANCOS Y LA ESCUELA NAVAL.','VUELCA CINCO PAPELERAS','SALUDA AL GATO GRUMETE'),
 ('LA PEREGRINA','PONTEVEDRA','LA PLAZA EN FIESTAS. Y HAY JURADO.','DERRIBA CINCO TORRES DE LATAS','SALUDA AL GATO RAVACHOL')]
# `carga` saca uno al azar, sean los que sean (MT_NCONS). En dos renglones de 38 como mucho (dos)
CONSEJOS=['MANTÉN EL SALTO ANTES DE SOLTAR: SUBES MÁS','UN MANUAL ENTRE DOS TRUCOS NO CORTA EL COMBO','REPETIR EL MISMO TRUCO CADA VEZ VALE MENOS',
 'GIRAR EN EL AIRE SUMA AL MULTIPLICADOR','SUELTA EL AGARRE ANTES DE CAER. O NO, Y NOS REÍMOS','CON EL ESPECIAL LLENO: ARRIBA Y TRUCO','LOS GATOS NO SE ESCONDEN: TE EVITAN',
 '¿TE HAS CAÍDO? ARRIBA. MALO SERÁ',
 'ODÍN ROMPE UNA PAPELERA Y SUMA 500. DICE QUE YA ESTABA ASÍ','ODÍN PATINA CON LA CAÑA EN LA MANO. DERRAMAR ES DE COBARDES',
 'NO LE HABLES A IAGO DE IMPUESTOS: SALTA SOLO','IAGO RECURRE LA PRIMERA MULTA. LA SEGUNDA LA PAGA COMO TODOS',
 'G.RICH SOLO TOMA CAFÉ DE ESPECIALIDAD. LITRO Y MEDIO','CUANDO G.RICH PEGA UN GRITO, SE OYE EN BUEU',
 'LA LOCAL DEJA ANTES A TONY JAUKS. NO VAYA A SER ÉL','TONY JAUKS PIDE EL PULPO EN INGLÉS. SE LO TRAEN EN GALLEGO',
 'LA LOCAL NO SABE SUBIR PAREDES. TÚ, SÍ','SALTAR POR ENCIMA DE LA LOCAL PUNTÚA. Y ESCUECE']
MANDOS=[('LOS MANDOS',12,('MOVER','PALANCA O FLECHAS'),('SALTO','BOTÓN 0, ESPACIO, Z'),('','O LA MANZANA ABIERTA'),('TRUCO','BOTÓN 1, X'),('','O LA MANZANA CERRADA'),
  ('PAUSA','ESC, O LOS DOS BOTONES'),('','APRETADOS, EN EL SUELO'),('MÚSICA','M LA QUITA Y LA PONE'),
  ('SI JUEGAS CON FLECHAS, LAS MANZANAS',),('RESPONDEN MEJOR QUE EL ESPACIO Y LA X',)),
 ('LOS TRUCOS',11,(' EN EL SUELO ',),('SALTO','APRIETA Y SUELTA: OLLIE'),('','APRETADO MÁS RATO, MÁS ALTO'),('TRUCO','RODANDO: MANUAL'),
  (' EN EL AIRE ',),('LADOS','GIRAR. CAE RECTO O TE CAES'),('TRUCO','UN TOQUE: FLIP'),('','SIN SOLTAR: AGARRE'),('','CADA DIRECCIÓN, UNO DISTINTO'),('SALTO','SIN SOLTAR EN UN BORDE: GRIND'),
  (' PARA SUMAR ',),('ENLAZA SIN PARAR: TODO SE MULTIPLICA',),('CON EL ESPECIAL LLENO: ARRIBA Y TRUCO',)),
 ('LA LOCAL',10,('EN BARRIO, LA PATRULLA SALE POR DETRÁS',),
  (' SI TE PILLA ',),('MULTA','1.000 PUNTOS, Y AL SUELO'),
  (' CÓMO TE ESCAPAS ',),('RUEDA','LANZADO CORRES MÁS QUE ELLA'),('SUBE','A PAREDES Y RAÍLES: NO LLEGA'),('SALTA','POR ENCIMA: SUMA AL COMBO'),('AGUANTA','Y LE DAS ESQUINAZO: +500'),
  (' CADA UNO, LO SUYO ',),('ODÍN','AL ROMPER, +500. PERO LA ATRAE'),('IAGO','RECURRE LA PRIMERA MULTA'),('G.RICH','DE UN GRITO, LA DEJA CLAVADA'),('TONY','¿SERÁ ÉL? LO DEJA A LA MITAD'))]
def pie(t): assert len(t)==40; return 1,0,183,2,t                                               # la ayuda, en una franja blanca de lado a lado
def titulo(t,*mas): return (1,0,15,6,40,'=',1,1,0,4,t,5)+mas                              # la raya antes: su aire pisa la ultima fila del rotulo
def mandos(k,t,paso,*L):
    """una lamina: que es cada boton, o que hace. (rotulo,texto), (frase,) o ( titulillo ,), este en inverso"""
    o=[*titulo(t,1,36,5,f'{k+1}/{len(MANDOS)}')]; f=34 if paso==12 else 24+3*(len(L[0][0])>30)      # si empieza con una frase, algo mas abajo
    for l in L:
        if len(l)==2: assert len(l[1])<=30,l; o+=[1,1,f,l[0]]*bool(l[0])+[1,9,f,l[1]]
        else:
            z=l[0][0]==' '; f+=(4+2*(paso==10))*z+8*(l[0][:3]=='SI '); assert len(l[0])<=38,l; o+=[1,1,f]+[2]*z+[l[0]]+[2]*z
        f+=paso
    assert f<=180,(t,f); return s(*o,*pie(' SALTO: SIGUE'+'TRUCO: VOLVER '.rjust(27)))
def dos(t,f):
    """parte un consejo en dos lineas centradas de 38 como mucho, mejor detras de un punto o una coma que por la mitad, y nunca detras de una palabra corta"""
    if len(t)<=34: return centro(f,t)
    p=t.split(' '); L=[(' '.join(p[:k]),' '.join(p[k:])) for k in range(1,len(p))]; a,b=min((q for q in L if max(map(len,q))<=38),key=lambda q:abs(len(q[0])-len(q[1]))-30*(q[0][-1] in '.:,')+60*(len(q[0].split(' ')[-1])<4))
    return centro(f,a)+centro(f+12,b)
def textos():
    """-> lista (nombre, bytes o lista de bytes: esta va como tabla de direcciones)"""
    T=[('PULSA',s(*centro(150,'PULSA UNA TECLA O UN BOTÓN'),*centro(168,'POR RICARDOSTUDIO.COM'),*centro(181,'MARÍN - PONTEVEDRA'))),
     ('AUTOR',s(*centro(183,'POR RICARDOSTUDIO.COM'))),
     ('MODOS',[s(1,c,150,3,f' {t} ') for c,t in ((1,'BARRIO'),(9,'LIBRE'),(16,'PIQUE'),(23,'CLAVE'),(30,'MANDOS'))]),
     ('QUES',[s(1,2,170,t.center(36)) for t in ('DE LEMONGLADE A LA PEREGRINA','SIN RELOJ Y SIN PRISA','DOS JUGADORES, TURNOS DE 20 SEGUNDOS','SEGUIR DONDE LO DEJASTE','QUÉ HACE CADA BOTÓN')]),
     ('PATIN',s(*titulo('¿QUIÉN BAJA?',1,32,8,f'g  /{len(FICHA)} f'),*[x for i,t in enumerate(('VELOCIDAD','SALTO','EQUILIBRIO','GIRO')) for x in en(15,73+10*i,t)],
        1,1,124,2,' ESPECIAL  ',1,1,134,' HABILIDAD ',2,*pie(' SALTO/ESPACIO: SIGUE   TRUCO/X: VOLVER '))),
     ('LIBRES',s(1,15,113,'PUNTOS LIBRES ')),
     ('MANDOS',[mandos(k,*q) for k,q in enumerate(MANDOS)]),
     ('JUG',s(1,26,0,'    JUGADOR ')),
     ('CASA',[s(1,26,0,t.rjust(13)) for t in ('DE LEMONGLADE','EL FICHAJE')]),                # la cabecera: de donde sale cada uno. Igual de largas: una borra la otra
     ('FICHA',[x for q in FICHA for x in ficha(q)]),
     ('PARQUE',s(*titulo('¿DÓNDE HOY?',1,1,183))),
     ('PARS',[s(1,1,28+14*i,' '+q[0].ljust(12)) for i,q in enumerate(PARQUE)]),
     ('LUGAR',[s(2,q[1].center(20)) for q in PARQUE]),
     ('COMO',[s(1,1,116,q[2].ljust(39)) for q in PARQUE]),
     ('NADA',[s(t) for t in ('[ PRECINTADO POR LA LOCAL','EN BARRIO: 3 OBJETIVOS EN EL ANTERIOR','AQUÍ NO HAY OBJETIVOS NI MARCA.','SOLO LA TABLA Y LO QUE SEPAS.')]),
     ('OBJS',[s(t) for t in ('PUNTOS','PUNTOS DE LOCOS','RECOGE LAS CINCO CHAPAS')+tuple(t for q in PARQUE for t in q[3:])]),
     ('JURADO',s(1,3,172,'Y GANA AL JURADO   ')),
     ('RECORD',s(1,24,183,'MARCA ')),
     ('CLAVE',s(*titulo('LA CLAVE'),1,2,150,'TECLÉALA, O ELIGE LETRA Y PULSA SALTO',*pie(' TRUCO: BORRAR'+'ESC: VOLVER '.rjust(26)))),
     ('MAL',s(1,10,165,2,' ESA CLAVE NO RUEDA ')),
     ('CONS',[s(*dos(c,120)) for c in CONSEJOS])]
    return T
CODIGO,BASE=0x9800,0xA800                                                                  # programa de los menus (segmento MENUC) y textos
def paquete_textos():
    """-> (datos, simbolos)"""
    o=bytearray(); S={}
    for n,v in textos():
        S['MT_'+n]=BASE+len(o)
        if isinstance(v,list):
            a=BASE+len(o)+2*len(v)
            for q in v: o+=bytes([a&255,a>>8]); a+=len(q)
            for q in v: o+=q
        else: o+=v
    P=[POS+i*1600 for i in range(6)]; S['MT_POSL']=BASE+len(o); o+=bytes(p&255 for p in P); S['MT_POSH']=BASE+len(o); o+=bytes(p>>8 for p in P)
    S['MI_RET']=RET; S['MT_NCONS']=len(CONSEJOS); assert len(o)<=0xC000-BASE; return bytes(o),S
NPAT=4; RET=0x2000; POS=RET+NPAT*1152                                                     # en la auxiliar: retratos (84x96) y postales (140x80)
