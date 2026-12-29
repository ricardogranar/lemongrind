#!/usr/bin/env python3
"""Dibujos de pantalla completa y paquete de los menus. paquetes() lo llama tools/recursos.py.
Suelto deja laminas: tools/portada.py carpeta
  PORTADA  8 KB en $2000: logotipo de papel de lija sobre Puerto Lija de noche. Las filas 144-191 quedan negras para los menus.
  FINAL    8 KB en $2000: la verbena.
  MENUS    programa de los menus en $9800 (build/menuc.bin), textos en $A800 y, en la auxiliar $2000, retratos y postales (se pierden al cargar un parque)"""
import sys,os,math,importlib
import numpy as np
from PIL import Image,ImageDraw
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'niveles')]
import fuente
W,H=280,192
B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64+1/128
X,Y=np.meshgrid(np.arange(W),np.arange(H))
TR=np.tile(B8,(H//8+1,W//8+1))[:H,:W]
S=6
def masc(f):
    """f(dibujo): pinta en un lienzo S veces mayor con el pincel dado en coordenadas de pantalla -> mascara"""
    im=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(im); f(Pincel(d)); return np.array(im.resize((W,H),Image.BOX))>=128
class Pincel:
    def __init__(s,d): s.d=d
    def p(s,*P,c=255): s.d.polygon([(x*S,y*S) for x,y in P],fill=c)
    def e(s,x,y,a,b=None,c=255): b=b or a; s.d.ellipse(((x-a)*S,(y-b)*S,(x+a)*S,(y+b)*S),fill=c)
    def l(s,g,*P,c=255):
        s.d.line([(x*S,y*S) for x,y in P],fill=c,width=int(g*S),joint='curve')
        for x,y in P: s.e(x,y,g/2,c=c)
def poli(*P,hueco=()):
    def f(q):
        q.p(*P)
        for h in hueco: q.p(*h,c=0)
    return masc(f)
def engorda(m,n=1,diag=True):
    for k in range(n):
        q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]
        if diag and k&1: q[1:,1:]|=m[:-1,:-1]; q[:-1,:-1]|=m[1:,1:]; q[1:,:-1]|=m[:-1,1:]; q[:-1,1:]|=m[1:,:-1]
        m=q
    return m
def mueve(m,dx,dy):
    q=np.zeros_like(m); q[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=m[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]; return q
def arco(cx,cy,r,a0,a1,n=24,ry=None): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+(ry or r)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def texto(c,x,y,t,v=1,e=1):
    m=np.kron(fuente.linea(t),np.ones((e,e),bool)); h,w=m.shape; z=c[y:y+h,x:x+w]; z[m[:z.shape[0],:z.shape[1]]]=v
def patinador(q,x,y,k=1.0):
    """silueta propia: subiendo en un ollie, brazos abiertos, mirando a la derecha. (x,y) = cadera"""
    P=lambda a,b:(x+a*k,y+b*k)
    q.e(*P(5.4,-15.6),3.9*k,4.2*k); q.p(P(1.4,-16.4),P(2,-20.2),P(5.8,-21.2),P(9.4,-19.2),P(14.6,-17.8),P(14.2,-16.2),P(8,-16.2))      # cabeza y visera
    q.p(P(-4,1),P(-1.4,-11),P(6,-12),P(5,1),P(0,3))                                                # tronco
    q.l(2.7*k,P(0,-10),P(-7,-9.5),P(-13,-14.5)); q.l(2.7*k,P(4.6,-10),P(11,-8),P(17,-11.5))        # brazos
    q.l(4.2*k,P(2,0),P(11,-1.5),P(11.5,3.5)); q.l(4.2*k,P(-1,1),P(-5.5,7),P(-9.5,10))              # piernas
    q.l(3*k,P(12,4.6),P(15,3.6)); q.l(3*k,P(-10,12),P(-7,11.4))
    q.l(2.4*k,P(-18.5,12.6),P(-15,15.8),P(17,5.6),P(20,.4)); q.e(*P(-9.6,17.4),2.2*k); q.e(*P(12,10.4),2.2*k)
# ---------------------------------------------------------------- portada
YL0,YL1=6,92                                                                                  # alto de las letras
def _cur(P): return [(x+(YL1-y)*.10,y) for x,y in P]                                          # cursiva
LETRAS=[(_cur(P),tuple(_cur(h) for h in H_)) for P,H_ in (
 ([(8,6),(36,6),(36,58)]+arco(58,54,18,120,62,10)+[(78,38),(82,40),(80,92),(8,92)],()),       # el pie de la L es una rampa
 ([(90,56),(118,56),(118,92),(90,92)],()),
 ([(134,6),(182,6),(182,68)]+arco(158,68,24,0,90,12)+arco(152,68,24,90,180,12)+[(128,58),(152,58),(152,70),(154,71),(155,68),(155,26),(134,26)],()),
 ([(207,6),(238,6),(270,92),(240,92),(236,79),(212,79),(208,92),(184,92)],([(222,30),(231,60),(215,60)],)))]
def portada():
    c=np.zeros((H,W),np.uint8); r=np.random.RandomState(20)
    for _ in range(70):                                                                       # estrellas
        x,y=r.randint(0,W),int(r.randint(0,96)); c[y,x]=1
    for x,y in ((62,14),(203,18),(268,30),(131,30)): c[y-2:y+3,x]=1; c[y,x-2:x+3]=1
    # el faro barre el cielo por detras de las letras
    FX,FY=262,100
    ang=np.degrees(np.arctan2(FY-Y,FX-X)); d=np.hypot(X-FX,Y-FY)
    for a,b in ((2,6),(12,19),(34,40)):
        m=(ang>a)&(ang<b)&(X<FX)&(Y<FY); c[m&((.36-d*.0008)>TR)]=1
    # pueblo
    hor=129
    def bloque(x,w,h,vent=.45,tejado=0,g=0):
        y=hor-h; c[y:hor,x:x+w]=0
        if g: c[y:hor,x:x+w]=(TR[y:hor,x:x+w]<g)
        c[y,x:x+w]=1; c[y:hor,x]=1; c[y:hor,x+w-1]=1
        if tejado:
            for k in range(tejado): c[y-k,x+k*w//(2*tejado):x+w-k*w//(2*tejado)]=1 if k==0 or k%2 else c[y-k,x+k*w//(2*tejado):x+w-k*w//(2*tejado)]
        for yy in range(y+3,hor-3,5):
            for xx in range(x+3,x+w-3,4):
                if r.rand()<vent: c[yy:yy+2,xx:xx+2]=1
    x=0
    while x<236:
        w=int(r.randint(13,27)); bloque(x,w,int(r.randint(8,22)),tejado=int(r.choice([0,0,5,7]))); x+=w+int(r.randint(0,3))
    # campanario con su reloj, gruas del puerto
    bloque(84,11,30,0); c[hor-37:hor-30,89]=1; c[hor-31:hor-29,86:93]=1; c[hor-26:hor-19,86:93]=1; c[hor-24,89]=0; c[hor-23,89:91]=0
    for gx,s in ((28,1),(176,-1)):
        for k in range(28): c[hor-k,gx]=c[hor-k,gx+4]=1; c[hor-k,gx+(k%5 if k//5%2==0 else 4-k%5)]=1
        for k in range(26): c[hor-28,np.clip(gx+2+s*k,0,W-1)]=1; c[hor-26,np.clip(gx+2+s*k,0,W-1)]=k%3!=1
        for k in range(9): c[hor-26+k,gx+2+s*22]=1
        c[hor-18:hor-14,gx+s*22-1:gx+s*22+6]=1
    # faro
    f=masc(lambda q:(q.p((254,hor+2),(257,105),(267,105),(270,hor+2)),q.p((253,104),(271,104),(271,106),(253,106)),q.p((258,97),(266,97),(266,104),(258,104)),q.p((256,97),(262,92),(268,97))))
    c[engorda(f,2)]=0; c[f]=1
    for y in (110,119): c[y:y+4,250:274]=0; c[engorda(f,1)&~f&(abs(Y-y-2)<3)]=1
    c[98:103,260:264]=0; c[99:102,261:263]=1
    # mar con el reflejo de la luna, y el espigon
    c[hor:144]=0; c[hor]=1
    for y in range(hor+2,144,2):
        k=(y-hor)
        for _ in range(5+k//2): x=r.randint(0,W); c[y,x:x+r.randint(3,6+k)]=1
        w=5+k; x=112+int(r.randint(-3,4)); c[y,x-w:x+w]=1
    e=masc(lambda q:q.p((238,144),(246,131),(280,131),(280,144))); c[engorda(e,2)]=0; c[e&(TR>.35)]=1; c[131,246:]=1
    for bx,by in ((52,136),(196,134)):                                                         # barcas
        q=masc(lambda q:(q.p((bx-9,by),(bx+10,by),(bx+7,by+4),(bx-7,by+4)),q.l(1,(bx,by),(bx,by-11)),q.p((bx+1.5,by-10),(bx+1.5,by-2),(bx+7,by-2)))); c[engorda(q,1)]=0; c[q]=1
    # luna: es el punto de la I, y el que salta va por delante
    luna=masc(lambda q:q.e(110,28,22)); c[engorda(luna,4)]=0
    cr=masc(lambda q:(q.e(125,32,2.4,3),q.e(101,12,3.4,2),q.e(92,27,2,3),q.e(117,46,4,1.6)))
    c[luna]=1; c[cr&(TR<.4)]=0
    # letras: lija blanca con el grano saltado, borde roto y sombra
    LM=[]; g=r.rand(H,W); gr=np.minimum(g,np.minimum(np.roll(g,1,1),np.roll(g,1,0))*1.6)
    todo=np.zeros((H,W),bool)
    for P,h in LETRAS: LM.append(poli(*P,hueco=h)); todo|=LM[-1]
    ruido=r.rand(H,W); borde=todo&~(mueve(todo,1,0)&mueve(todo,-1,0)&mueve(todo,0,1)&mueve(todo,0,-1)); todo&=~(borde&(ruido<.30))
    s=todo.copy()
    for k in range(1,7): s|=mueve(todo,k,k)
    c[engorda(s,3)]=0
    c[s&~engorda(todo,1)&(((X+Y)%3)!=0)]=1                                                    # sombra rayada
    dens=np.clip(.04+(Y-14)/80*.33,.03,.36)                                                  # mas gastada hacia abajo
    dens=dens-.36*np.exp(-((X*.30+Y-84)/8.)**2)                                               # una pasada de lija ha dejado una banda limpia
    c[todo]=1; c[todo&(gr<dens*.62)]=0
    # esquina de la A levantada: el papel visto por detras
    pl=masc(lambda q:q.p((231,4),(250,4),(252,22))); c[pl]=0; v=masc(lambda q:q.p((232,6.5),(250,21.5),(236,23),(230,15))); c[engorda(v,1)]=0; c[v]=1
    # estela del salto, del pie de la L a la luna
    for i in range(0,20):
        t=i/19; x=84+(1-(1-t)**1.6)*8; y=40-t*18
        if i%4<2 and not luna[int(y),int(x)]: c[int(y),int(x)]=c[int(y),int(x)+1]=1
    p=masc(lambda q:patinador(q,109,30,1.0)); c[p&luna]=0; b=p&~luna; c[engorda(b,1)&~luna]=0; c[b]=1
    c[144:]=0; return c
def octetos(c): h,w=c.shape; return (c.reshape(h,w//7,7).astype(np.uint8)*(1<<np.arange(7))).sum(2).astype(np.uint8)
def hgr(c):
    o=bytearray(8192); b=octetos(c)
    for y in range(H): a=(y&7)*1024+(y//8&7)*128+y//64*40; o[a:a+40]=b[y].tobytes()
    return bytes(o)
def lamina(c,f,e=3): Image.fromarray((c*255).astype(np.uint8)).resize((c.shape[1]*e,c.shape[0]*e),0).save(f)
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
QUIEN=[('ELECTRICISTA.','SI SALTAN LOS PLOMOS,','SALTA ELLA DETRÁS.','CORTOCIRCUITO'),
 ('PANADERO. SE LEVANTA','A LAS CUATRO; HOY AÚN','NO SE HA ACOSTADO.','HORNADA'),
 ('NADIE LE HA VISTO LA','CARA. LE DEBE DINERO','A MEDIO BARRIO.','DESVANECE'),
 ('JUBILADO. EL BASTÓN','ES PARA QUE LE CEDAN','EL SITIO EN LA RAMPA.','LA SIESTA')]
# lo que se rompe y el gato de cada parque: tiene que casar con tools/niveles y con src/objetos.s
PARQUE=[('EL SOLAR','ROMPE CINCO TELEVISORES','SALUDA AL GATO TUERCA'),('EL MERCADO','ROMPE CINCO CAJAS DE FRUTA','SALUDA A LA GATA SARDINA'),
 ('EL BALNEARIO','REVIENTA CINCO PATOS DE GOMA','SALUDA AL GATO CLORO'),('LAS AZOTEAS','TUMBA CINCO ANTENAS','SALUDA A LA GATA TEJA'),
 ('EL METRO','CÁRGATE CINCO TORNOS','SALUDA AL GATO TORNO'),('LA VERBENA','DERRIBA CINCO TORRES DE LATAS','SALUDA A LA GATA CHURRA')]
CONSEJOS=['MANTÉN EL SALTO ANTES DE SOLTAR: SUBES MÁS','UN MANUAL ENTRE DOS TRUCOS NO CORTA EL COMBO','REPETIR EL MISMO TRUCO CADA VEZ VALE MENOS',
 'GIRAR EN EL AIRE SUMA AL MULTIPLICADOR','SUELTA EL AGARRE ANTES DE TOCAR EL SUELO','CON EL ESPECIAL LLENO: ARRIBA Y TRUCO','LOS GATOS NO SE ESCONDEN: TE EVITAN','ESC PARA EL RELOJ. EL AYUNTAMIENTO NO PARA']
MANDOS=[('LOS MANDOS',12,('MOVER','PALANCA O FLECHAS'),('SALTO','BOTÓN 0, ESPACIO, Z'),('','O LA MANZANA ABIERTA'),('TRUCO','BOTÓN 1, X'),('','O LA MANZANA CERRADA'),
  ('PAUSA','ESC, O LOS DOS BOTONES'),('','APRETADOS, EN EL SUELO'),('MÚSICA','M LA QUITA Y LA PONE'),
  ('SI JUEGAS CON FLECHAS, LAS MANZANAS',),('RESPONDEN MEJOR QUE EL ESPACIO Y LA X',)),
 ('LOS TRUCOS',11,(' EN EL SUELO ',),('SALTO','APRIETA Y SUELTA: OLLIE'),('','APRETADO MÁS RATO, MÁS ALTO'),('TRUCO','RODANDO: MANUAL'),
  (' EN EL AIRE ',),('LADOS','GIRAR. CAE RECTO O TE CAES'),('TRUCO','UN TOQUE: FLIP'),('','SIN SOLTAR: AGARRE'),('','CADA DIRECCIÓN, UNO DISTINTO'),('SALTO','SIN SOLTAR EN UN BORDE: GRIND'),
  (' PARA SUMAR ',),('ENLAZA SIN PARAR: TODO SE MULTIPLICA',),('CON EL ESPECIAL LLENO: ARRIBA Y TRUCO',))]
def mandos(t,paso,*L):
    """una lamina: que es cada boton, o que hace. (rotulo,texto), (frase,) o ( titulillo ,), este en inverso"""
    o=[1,2,0,4,t,5,1,0,15,6,40,'=']; f=24 if paso==11 else 34
    for l in L:
        if len(l)==2: assert len(l[1])<=29,l; o+=[1,2,f,l[0]]*bool(l[0])+[1,10,f,l[1]]
        else:
            z=l[0][0]==' '; f+=4*z+8*(l[0][:3]=='SI '); assert len(l[0])<=38,l; o+=[1,1 if z else 2,f]+[2]*z+[l[0]]+[2]*z
        f+=paso
    assert f<=180,f; return s(*o,1,2,182,'SALTO: SIGUE        TRUCO: VOLVER')
def dos(t,f):
    """parte un consejo en dos lineas centradas"""
    if len(t)<=34: return centro(f,t)
    p=t.split(' '); k=min(range(1,len(p)),key=lambda k:abs(len(' '.join(p[:k]))-len(' '.join(p[k:])))); return centro(f,' '.join(p[:k]))+centro(f+12,' '.join(p[k:]))
def textos():
    """-> lista (nombre, bytes o lista de bytes: esta va como tabla de direcciones)"""
    T=[('PULSA',s(*centro(150,'PULSA UNA TECLA O UN BOTÓN'),*centro(168,'RICARDO GRAÑA - G.RICH'),*centro(181,'PUERTO LIJA, TRES DE LA MAÑANA'))),
     ('AUTOR',s(*centro(183,'RICARDO GRAÑA - G.RICH'))),
     ('MODOS',[s(1,c,150,3,f' {t} ') for c,t in ((1,'BARRIO'),(9,'LIBRE'),(16,'PIQUE'),(23,'CLAVE'),(30,'MANDOS'))]),
     ('QUES',[s(1,2,170,t.center(36)) for t in ('SEIS PARQUES QUE SALVAR DEL CIERRE','SIN RELOJ Y SIN PRISA','DOS JUGADORES, TURNOS DE 20 SEGUNDOS','SEGUIR DONDE LO DEJASTE','QUÉ HACE CADA BOTÓN')]),
     ('PATIN',s(1,2,0,4,'¿QUIÉN BAJA?',5,1,0,15,6,40,'=',*[x for i,t in enumerate(('VELOCIDAD','SALTO','EQUILIBRIO','GIRO')) for x in en(17,84+12*i,t)],
        1,17,134,'PUNTOS LIBRES',1,2,155,'PALANCA O FLECHAS: ELEGIR Y CAMBIAR',1,2,167,'SALTO (BOTÓN 0 O ESPACIO): ADELANTE',1,2,179,'TRUCO (BOTÓN 1 O X): VOLVER')),
     ('MANDOS',[mandos(*q) for q in MANDOS]),
     ('JUG',s(1,29,8,'JUGADOR ')),
     ('QUIEN',[s(t) for q in QUIEN for t in q[:3]]),
     ('ESPE',[s(1,2,130,'ESPECIAL',1,2,140,e.ljust(13)) for *_,e in QUIEN]),
     ('PARQUE',s(1,2,0,4,'¿DÓNDE HOY?',5,1,0,15,6,40,'=',1,2,179)),
     ('PARS',[s(1,1,28+14*i,' '+n.ljust(12)) for i,(n,_,_) in enumerate(PARQUE)]),
     ('NADA',[s(t) for t in ('[ CERRADO POR ORDEN MUNICIPAL','CUMPLE TRES OBJETIVOS EN EL ANTERIOR','AQUÍ NO HAY OBJETIVOS NI RÉCORD.','SOLO EL PARQUE Y LO QUE SEPAS HACER.')]),
     ('OBJS',[s(t) for t in ('CONSIGUE','Y YA PUESTOS','RECOGE LAS CINCO CHAPAS')+tuple(t for q in PARQUE for t in q[1:])]),
     ('JURADO',s(1,2,167,'GANA AL JURADO ')),
     ('RECORD',s(1,25,167,'RÉCORD ')),
     ('CLAVE',s(1,2,0,4,'LA CLAVE',5,1,0,15,6,40,'=',1,2,150,'TECLÉALA, O ELIGE LETRA Y PULSA SALTO',1,2,162,'TRUCO: BORRAR       ESC: VOLVER')),
     ('MAL',s(1,8,176,2,' ESA CLAVE NO LIJA NADA ')),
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
    S['MI_RET']=RET; assert len(o)<=0xC000-BASE; return bytes(o),S
RET=0x2000; POS=RET+4*1152
# ---------------------------------------------------------------- retratos (84x96) y postales (140x80)
def suaviza2(a):
    """ampliacion x2 con las diagonales limpias (regla de vecinos)"""
    p=np.pad(a,1,mode='edge'); A,B,C,D,P=p[:-2,1:-1],p[1:-1,2:],p[1:-1,:-2],p[2:,1:-1],a; h,w=a.shape; o=np.zeros((2*h,2*w),a.dtype)
    o[0::2,0::2]=np.where((C==A)&(C!=D)&(A!=B),A,P); o[0::2,1::2]=np.where((A==B)&(A!=C)&(B!=D),B,P)
    o[1::2,0::2]=np.where((D==C)&(D!=B)&(C!=A),C,P); o[1::2,1::2]=np.where((B==D)&(B!=A)&(D!=C),D,P); return o
CLAVES=['CHISPA','TOCHO','NIEBLA','PACO']
def retratos():
    try:
        import patinadores as pa; return [suaviza2(np.array(pa.retrato(q)).astype(np.uint8)) for q in CLAVES]
    except Exception as e:
        print('  portada.py: sin retratos de patinadores.py:',e); return [np.kron(fuente.linea(str(i+1)),np.ones((12,12),np.uint8)).astype(np.uint8) for i in range(4)]
# parque -> (modulo, esquina de la foto: x en puntos, y en filas de campo)
FOTOS=[('solar',350,56),('mercado',385,58),('balneario',560,56),('azoteas',100,58),('metro',120,50),('verbena',750,56)]
def foto(mod,x,y):
    try: n=importlib.import_module(mod).crea()
    except Exception as e: print('  portada.py: sin postal de',mod,e); c=(TR[:80,:140]<.3).astype(np.uint8); return c
    m=n.b.copy(); v=np.zeros((144,140),np.uint8); d=n.datos(); top=np.frombuffer(d['top'],np.uint8)
    for i in range(140): X_=x+i; t=top[X_//7]; v[:t,i]=n.f[:t,70+i]; v[t:,i]=np.where(n.m[t:,X_],n.b[t:,X_],n.cielo)
    return v[y:y+80]
def postales(): return [foto(*f) for f in FOTOS]
def final():
    """La verbena de San Asfalto, ganada: los cuatro en el escenario"""
    c=np.zeros((H,W),np.uint8); r=np.random.RandomState(8)
    for _ in range(60): c[r.randint(0,100),r.randint(0,W)]=1
    for cx,cy,R,n in ((38,36,26,18),(243,30,24,16),(92,20,13,12),(196,18,12,12)):                     # cohetes
        for i in range(n):
            a=2*math.pi*i/n+.1
            for k in np.arange(R*.28,R,1.0):
                x,y=int(cx+math.cos(a)*k),int(cy+math.sin(a)*k*.92+k*k*.006)
                if 0<=x<W and 0<=y<H and (k<R*.62 or int(k)%3==0): c[y,x]=1
            x,y=int(cx+math.cos(a)*R),int(cy+math.sin(a)*R*.92+R*R*.006); c[max(0,y-1):y+2,x]=1; c[y,x-1:x+2]=1
    for x0,x1,y0,f in ((0,94,58,13),(94,186,58,10),(186,279,58,13)):                                    # guirnaldas con farolillos
        for x in range(x0,x1+1):
            u=(x-x0)/(x1-x0); y=int(y0+4*f*u*(1-u)); c[y,x]=1
            if (x-x0)%15==7: q=masc(lambda q:q.e(x,y+5,3.4,3.8)); c[engorda(q,1)]=0; c[q]=1; c[y+5,x-3:x+4]=0; c[y+1:y+2,x]=1
    for x in (93,185):                                                                                 # postes
        c[56:124,x-2:x+4]=0; c[54:124,x:x+2]=1; c[52:54,x-1:x+3]=1
    # escenario
    c[122:160]=0; c[122:125]=1; c[125,::2]=1
    for x in range(0,W,14): c[128:143,x:x+7]=1; c[143,x+1:x+6]=1; c[128:143,x+7:x+14]=TR[128:143,x+7:x+14]<.22
    c[127]=1
    bx,by=62,96                                                                                        # tarima
    c[by-1:122,bx-2:bx+158]=0; c[by+10:122,bx:bx+156]=1; c[by:122,bx+44:bx+112]=1
    for x in range(bx,bx+156):
        for y in range(by,122):
            if c[y,x] and y>by+(2 if bx+44<=x<bx+112 else 12) and (x+y)%4==0: c[y,x]=0
    c[by+4:by+22,bx+69:bx+87]=1; texto(c,bx+71,by+5,'1',0,2)
    try:
        import patinadores as pa
        for q,pose,x,y in (('CHISPA','FESTEJA1',bx+20,by+10),('NIEBLA','FESTEJA2',bx+136,by+10),('TOCHO','FESTEJA1',bx+61,by),('PACO','FESTEJA2',bx+96,by)):
            d=np.array(pa.cuerpo(q,pose)); j,i=np.where(d>0); d=suaviza2(d[j.min():j.max()+1,i.min():i.max()+1]); h,w=d.shape; z=c[y-h:y,x-w//2:x-w//2+w]
            m=np.pad(d>0,1); m=engorda(m)[1:-1,1:-1]; z[m]=0; z[d==2]=1
    except Exception as e: print('  portada.py: final sin patinadores:',e)
    # publico: cabezas y brazos en alto
    for f,(y0,paso) in enumerate(((150,15),(157,17))):
        g=masc(lambda q:[(q.e(x+r.randint(-3,4),y0+r.randint(-3,3),5.4,6),q.p((x-8,y0+14),(x-6,y0+5),(x+6,y0+5),(x+8,y0+14)),r.rand()<.4 and q.l(2.6,(x+6,y0+7),(x+8,y0-9))) for x in range(3+7*f,W+8,paso)])
        c[engorda(g,1)]=0; c[g]=0
        b=engorda(g,1)&~g; c[b]=1
    c[163:]=0; c[163]=1
    for y,m in ((168,'PUERTO LIJA NO SE CIERRA.'),(180,'EL ALCALDE HA PEDIDO UNA TABLA.')): m=s(m)[:-1].decode(); texto(c,(W-7*len(m))//2,y,m)
    return c
def paquetes():
    t,S=paquete_textos(); os.makedirs('build',exist_ok=True)
    open('build/menus.inc','w').write(''.join(f'{k}=${v:04X}\n' for k,v in S.items()))
    mc=open('build/menuc.bin','rb').read() if os.path.exists('build/menuc.bin') else b'\0'
    im=b''.join(octetos(c).tobytes() for c in retratos()+postales()); assert len(im)==4*1152+6*1600
    return [('PORTADA',[(0,0x2000,hgr(portada()))]),('MENUS',[(0,CODIGO,mc),(0,BASE,t),(1,RET,im)]),('FINAL',[(0,0x2000,hgr(final()))])]
if __name__=='__main__':
    D=sys.argv[1]; os.makedirs(D,exist_ok=True); lamina(portada(),D+'/portada.png'); lamina(final(),D+'/final.png')
    lamina(np.concatenate([np.pad(c,2) for c in retratos()],1),D+'/retratos.png'); q=[np.pad(c,2,constant_values=1) for c in postales()]
    lamina(np.concatenate([np.concatenate(q[:3],1),np.concatenate(q[3:],1)]),D+'/postales.png')
