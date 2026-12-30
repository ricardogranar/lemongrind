"""Los cuatro patinadores y su tabla: esqueleto articulado -> dibujo de 1 bit con mascara -> paquete de $9800.

Coordenadas del cuerpo: x hacia delante (mira a la derecha) desde el ancla, h hacia arriba desde la suela apoyada en la tabla llana.
Lienzo: 0 transparente, 1 negro, 2 blanco. Cada pieza se pinta de atras adelante con su filo negro de un punto: el filo separa brazos,
piernas y ropa, y hace que la figura se lea igual sobre negro que sobre blanco. Tela gris = ajedrez.

Como se colocan (sitio() lo da por pose, y trucos.s hace lo mismo), con la tabla en (sx,sy) y sy = fila del suelo:
  llano, aire y rail: cuerpo en (sx, sy-5)
  cuestas, paso k=1..5 de 15 grados: cuerpo en (sx-k, sy-6+k) si sube hacia la derecha, (sx+k, sy-6+k) si baja
  CAE1-4 y LEVANTA1-2: cuerpo en (sx, sy), por el suelo
Que tabla acompana a cada pose: PAREJA. La cache de lo dibujado queda en build/pat_*.bin (se rehace sola al tocar este archivo o poses.py).
"""
import glob,hashlib,math,os
import numpy as np
from poses import CUERPO,TABLA,POSES
CW,CH,CX,CY=49,60,24,42
MAXP=9088                            # el resto del paquete de 10 KB es de tools/policia.py
CLAVES=('ODIN','IAGO','GRICH','JAUKS')
SS=5
def _area(x0,x1,h0,h1,f):
    """Mascara de los puntos del rectangulo (x0..x1, h0..h1) cuya superficie cumple f(x,h) en la mitad o mas"""
    c0,c1=max(0,int(x0+CX-1)),min(CW,int(x1+CX+3)); r0,r1=max(0,int(CY-h1-2)),min(CH,int(CY-h0+3)); m=np.zeros((CH,CW),bool)
    if c1>c0 and r1>r0:
        y,x=np.mgrid[r0*SS:r1*SS,c0*SS:c1*SS]; m[r0:r1,c0:c1]=f((x+.5)/SS-CX-.5,CY-(y+.5)/SS).reshape(r1-r0,SS,c1-c0,SS).mean((1,3))>=.5
    return m
def hueso(a,b,ra,rb=None):
    """Capsula de radio ra en a y rb en b -> mascara"""
    rb=ra if rb is None else rb; dx,dh=b[0]-a[0],b[1]-a[1]; L=dx*dx+dh*dh or 1e-6; r=max(ra,rb)
    def f(X,H): t=np.clip(((X-a[0])*dx+(H-a[1])*dh)/L,0,1); return (X-a[0]-t*dx)**2+(H-a[1]-t*dh)**2<=(ra+(rb-ra)*t)**2
    return _area(min(a[0],b[0])-r,max(a[0],b[0])+r,min(a[1],b[1])-r,max(a[1],b[1])+r,f)
def bola(c,r): return hueso(c,c,r)
def crece(m): r=m.copy(); r[1:]|=m[:-1]; r[:-1]|=m[1:]; r[:,1:]|=m[:,:-1]; r[:,:-1]|=m[:,1:]; return r
def raya(a,b):
    """Puntos de una linea de 1 de grueso entre dos sitios (x,h)"""
    n=int(max(abs(b[0]-a[0]),abs(b[1]-a[1]),.01)*2)+1
    return {(int(math.floor(a[0]+(b[0]-a[0])*i/n+.5)),int(math.floor(a[1]+(b[1]-a[1])*i/n))) for i in range(n+1)}
def lineas(*P):
    m=np.zeros((CH,CW),bool)
    for a,b in zip(P,P[1:]):
        for x,h in raya(a,b):
            if 0<=CY-1-h<CH and 0<=CX+x<CW: m[CY-1-h,CX+x]=True
    return m
def gris(L,m):
    """Tela gris: ajedrez de un punto dentro de la mascara"""
    yy,xx=np.mgrid[0:CH,0:CW]; L.c[m&((xx+yy)%2==0)&(L.c==2)]=1
def zapato(x,h,g,n):
    """Zapato de n puntos de largo y 2 de grueso, con la suela centrada en (x,h) y girado g grados"""
    m=np.zeros((CH,CW),bool); r=math.radians(g); c,s=math.cos(r),math.sin(r); q=n/2-.5
    for i in range(n):
        u=i-q; X,Y=x+u*c-.01,h+u*s
        if abs(g)<25: Y=h
        elif abs(g)<40: Y=math.floor(h+.5)+((u>0)==(g>0))
        for v in ((0,1) if i<n-1 else (0,)):
            if abs(c)>=abs(s): X1,Y1=X,Y+v*(1 if c>0 else -1)
            else: X1,Y1=X-v*(1 if s>0 else -1),Y
            m[CY-1-int(math.floor(Y1+.5)),CX+int(math.floor(X1+.5))]=True
    return m
class Lienzo:
    def __init__(s): s.c=np.zeros((CH,CW),np.uint8)
    def capa(s,m,filo=True,color=2,funde=None):
        """funde=(x,h,r): alrededor de ese punto el filo no corta lo blanco de debajo (hombros)"""
        f=crece(m)&~m
        if funde is not None: x,h,r=funde; yy,xx=np.mgrid[0:CH,0:CW]; f&=~(((xx-CX-x)**2+(CY-.5-yy-h)**2<r*r)&(s.c==2))
        if filo: s.c[f]=1
        s.c[m]=color
    def negro(s,m,dentro=True): s.c[m&(s.c==2) if dentro else m]=1
    def punto(s,x,h,c=1):
        x,h=int(round(x))+CX,CY-1-int(math.floor(h))
        if 0<=x<CW and 0<=h<CH and (c!=1 or s.c[h,x]): s.c[h,x]=c
    def sello(s,filas,ax,ay,x,h,filo=True):
        """Pega un dibujo ('#' blanco, 'x' negro, '.' nada) con su punto (ax,ay) en (x,h)"""
        x,y=int(round(x))+CX-ax,CY-1-int(round(h))-ay; m=np.zeros((CH,CW),bool); n=m.copy()
        for j,f in enumerate(filas):
            for i,c in enumerate(f):
                if c!='.' and 0<=y+j<CH and 0<=x+i<CW: (m if c=='#' else n)[y+j,x+i]=True
        t=m|n
        if filo: s.c[crece(t)&~t]=1
        s.c[m]=2; s.c[n]=1
def gira(F,k):
    """Gira un sello k cuartos de vuelta a la izquierda"""
    a=np.rot90(np.array([list(f) for f in F]),k); return [''.join(r) for r in a]

# ---------------------------------------------------------------- cabezas (dibujadas a mano): R tres cuartos, F de frente, B de espaldas
# El pelo y la gorra son negros con filo blanco, como en los retratos: sin el, de noche no se verian. En los parques claros se pintan
# igual: ahi los recorta el filo negro que lleva todo. El casco de JAUKS va igual, con agujeros, y debajo asoma el flequillo. La visera de G.RICH sale por detras; por delante, nada. (dibujo, columna y fila de la barbilla)
CAB={
'ODIN':dict(R=(["...##..##....",
                "..#xx##xx##..",
                ".#xx#xxxx#x#.",
                "#xxxxx#xxxxx#",
                "#x#xxxxxx#xx#",
                "#xxx#######x#",
                "#x#x##x##x##.",
                ".#xx########.",
                ".##xx##xxx##.",
                "..#xxxx##x#..",
                "...#xxxxx#...",
                "....#####...."],6,11),
            F=(["...##..##...",
                "..#xx##xx##.",
                ".#x#xxxx#xx#",
                "#xxxxx#xxxx#",
                "#x#xxxxxx#x#",
                "#xx######xx#",
                ".#x#x##x#x#.",
                ".##########.",
                ".#x##xx##x#.",
                "..#xx##xx#..",
                "...#xxxx#...",
                "....####...."],6,11),
            B=(["...##..##...",
                "..#xx##xx##.",
                ".#xx#xxx#xx#",
                "#x#xxx#xxxx#",
                "#xxx#xxxx#x#",
                "#x#xxx#xxxx#",
                ".#xx#xxx#x#.",
                "###xxx#xx###",
                ".#x#xxxx#x#.",
                "..#xx#xxx#..",
                "...######...",
                "....####...."],6,11)),
'IAGO':dict(R=(["......#####..",
                "..####xxxx##.",
                ".#xx#xxxxxxx#",
                "#xx#xxxxxxxx#",
                "#xxxxx###xxx#",
                "#xx########x#",
                "##x##x##x##..",
                "#x##########.",
                ".#xx##xxx##..",
                "..#xxx##x#...",
                "...######...."],6,10),
            F=(["..#####.....",
                ".#xxxxx###..",
                "#xxxxxxx#x#.",
                "#xxxxxxxx#x#",
                "#xxx###xxxx#",
                "#x########x#",
                ".##x####x##.",
                ".##########.",
                ".#x##xx##x#.",
                "..#xx##xx#..",
                "...######..."],6,10),
            B=(["...######...",
                ".##xxxxxx##.",
                "#xxxx#xxxxx#",
                "#xxxx#xxxxx#",
                "#xxxxxxxxxx#",
                "#xxxxxxxxxx#",
                "##xxxxxxxx##",
                "##xxxxxxxx##",
                ".#x#xx#x#x#.",
                "..########..",
                "...######..."],6,10)),
'GRICH':dict(R=(["......#####....",
                 "....##xxxxx##..",
                 "...#xxxxxxxxx#.",
                 "...#xxxxxx##xx#",
                 "..##xxxxxx##xx#",
                 "##xxxxxxxxxxxx#",
                 "#xxx##########.",
                 "#xx#.###x##x##.",
                 "###..#########.",
                 "....x#xx##xxx#.",
                 "....#x#xxxxxx#.",
                 "......#xx##x#..",
                 ".......#####..."],8,12),
             F=(["....####....",
                 "..##xxxx##..",
                 ".#xxxxxxxx#.",
                 ".#xxx##xxx#.",
                 "#xxxx##xxxx#",
                 "#xxxxxxxxxx#",
                 "############",
                 "###x####x###",
                 ".##########.",
                 ".#x##xx##x#.",
                 "..#xx##xx#..",
                 "...#xxxx#...",
                 "....####...."],6,12),
             B=(["....####....",
                 "..##xxxx##..",
                 ".#xxxxxxxx#.",
                 ".#xxxxxxxx#.",
                 "#xxxxxxxxxx#",
                 "#xxxxxxxxxx#",
                 "############",
                 "#xxxxxxxxxx#",
                 ".#xxxxxxxx#.",
                 ".##########.",
                 "..########..",
                 "...#xxxx#...",
                 "....####...."],6,12)),
'JAUKS':dict(R=(["....#####....",
                 "..##xxxxx##..",
                 ".#xx##xx#xx#.",
                 "#xxxxxxxxxxx#",
                 "#xx##xx##xxx#",
                 "#xxxxxxxxx###",
                 "#############",
                 ".#x#x##x##x#.",
                 ".##########..",
                 "..##x##x##...",
                 "..##x##x####.",
                 "..##########.",
                 "...##xxx#....",
                 "....####....."],6,13),
             F=(["...######...",
                 ".##xxxxxx##.",
                 ".#x##xx##x#.",
                 "#xxxxxxxxxx#",
                 "#x#xx##xx#x#",
                 "#xxxxxxxxxx#",
                 "############",
                 ".#x#x##x#x#.",
                 ".##########.",
                 "###x####x###",
                 "###x#xx#x###",
                 "..########..",
                 "...#xxxx#...",
                 "....####...."],6,13),
             B=(["...######...",
                 ".##xxxxxx##.",
                 ".#x##xx##x#.",
                 "#xxxxxxxxxx#",
                 "#x#xx##xx#x#",
                 "#xxxxxxxxxx#",
                 "#xxxxxxxxxx#",
                 "############",
                 "..#x#x#x##..",
                 "..########..",
                 "...######...",
                 "....####...."],6,11)),
}
# proporciones: muslo, pierna, tronco, brazo, antebrazo; radios; medio ancho de hombros y de cadera. cue: cuello echado hacia delante y hundido (cargado de espaldas)
TALLE={
'ODIN': dict(mu=4.6,pi=4.7,tr=6.8,br=3.6,an=3.7,rmu=(2.2,2.0),rpi=(1.2,1.0),rbr=(1.7,1.2),man=1.3,ho=2.9,ca=1.7,pecho=3.3,talle=3.2,cadera=3.0,pie=5,gris='v'),
'IAGO': dict(mu=5.1,pi=5.2,tr=6.6,br=3.8,an=3.9,rmu=(1.6,1.4),rpi=(1.4,1.2),rbr=(1.5,1.4),man=1.2,ho=2.3,ca=1.3,pecho=2.7,talle=2.5,cadera=2.3,pie=4,gris='v'),
'GRICH':dict(mu=4.2,pi=4.3,tr=7.0,br=3.7,an=3.8,rmu=(2.2,2.1),rpi=(2.0,1.9),rbr=(2.0,1.2),man=1.2,ho=3.0,ca=1.8,pecho=3.4,talle=3.4,cadera=4.4,baja=1.6,pie=5,gris='p'),
'JAUKS':dict(mu=5.5,pi=5.6,tr=6.4,br=4.1,an=4.2,rmu=(1.9,1.5),rpi=(1.1,1.0),rbr=(1.4,1.0),man=1.2,ho=2.5,ca=1.3,pecho=2.7,talle=2.3,cadera=2.2,pie=5,cue=(.8,-1),gris=''),
}
def variante(quien,nueva,de='R',**filas):
    """Otra cabeza cambiando filas a la `de`: f4 = fila 4. 'G', la de su especial: Odin con gafas de sol, G.RICH con cascos. 'H', de frente y harto: Tony Jauks"""
    f,ax,ay=CAB[quien][de]; f=list(f)
    for k,v in filas.items(): f[int(k[1:])]=v
    CAB[quien][nueva]=(f,ax,ay)
variante('ODIN','G',f4="#xx#######xx#",f6="#x##xxxxxxx#.",f7=".#x#xxx#xxx#.",f8=".##x########.",f9="..#xx####xx#.")
variante('GRICH','G',f0="......##x##....",f1="....##x#xxx##..",f2="...#xx#xxxxxx#.",f3="...#x#xxxx##xx#",f4="..##x#xxxx##xx#",f5="##xx#xxxxxxxxx#")
variante('JAUKS','H','F',f9="###xx##xx###",f10="####x##x####",f12="...##xxx#...")
def codo(a,b,l1,l2,lado):
    """Articulacion de dos huesos: donde cae la rodilla o el codo. lado: +1 hacia la izquierda del vector a->b, -1 a la derecha"""
    dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1e-6; q=min(d,l1+l2-.01); k=(l1*l1-l2*l2+q*q)/(2*q); s=math.sqrt(max(0,l1*l1-k*k))
    if d>l1+l2: k=d*l1/(l1+l2); s=0
    return a[0]+dx/d*k-dy/d*s*lado, a[1]+dy/d*k+dx/d*s*lado
class A(tuple): pass                 # mano en un sitio fijo respecto al ancla (agarres), en vez de respecto al hombro
def pose(pel,inc=0,pd=(5,0),pt=(-5,0),md=(6,-3),mt=(-6,-3),rd=1,rt=-1,cd=-1,ct=1,cab='R',dc=(0,0),**k):
    return dict(pel=pel,inc=inc,pd=pd,pt=pt,md=md,mt=mt,rd=rd,rt=rt,cd=cd,ct=ct,cab=cab,dc=dc,**k)
def mesa(tabla,u):
    """Donde queda la suela de un pie puesto a u puntos del centro de la tabla `tabla`, y el angulo"""
    g,piv=INCLI.get(tabla,(0,0)); r=math.radians(g); v=5.5 if piv==0 else 5
    return piv+(u-piv)*math.cos(r)-v*math.sin(r),(u-piv)*math.sin(r)+v*math.cos(r)-5,g
m_=mesa
def q_(t,u):
    """Como mesa(), pero descontando lo que trucos.s mueve el cuerpo en las cuestas (paso k de 15 grados: k puntos cuesta abajo, k-1 filas menos)"""
    x,h,g=mesa(t,u); k=int(t[-2:])//15; return x+(k if g>0 else -k),h+k-1,g
INCLI={'T_COLA':(18,-6),'T_MORRO':(-18,6)}
for _g in (15,30,45,60,75): INCLI[f'T_SUBE{_g}']=(_g,0); INCLI[f'T_BAJA{_g}']=(-_g,0)
S=-4                                 # altura de la suela apoyada en el suelo (sin tabla)
P={
'RUEDA':     pose((-.5,10),8,md=(5.5,-4.5),mt=(-4.5,-5.5)),
'RUEDA_SUBE':pose((.5,10.6),14,q_('T_SUBE30',5),q_('T_SUBE30',-5),(6,-2),(-6,-4)),
'RUEDA_BAJA':pose((-.2,10.4),-8,q_('T_BAJA30',5),q_('T_BAJA30',-5),(6,0),(-6,1)),
'EMPUJA1':   pose((1,10),12,(4,0),(-3,4,-50),(5,-4),(-6,-2),rt=1),
'EMPUJA2':   pose((1,9.4),16,(4,0),(0,S),(-3,-6),(6,-3),rt=1,ct=-1),
'EMPUJA3':   pose((1,9),18,(4,0),(-8,S+1,-35),(-3,-6),(6,-2),rt=1,ct=-1),
'AGACHA':    pose((-1.5,5),24,md=(6,-2),mt=(-6,0)),
'SALTA':     pose((-1,11),2,(4,5),(-6,0),(7,1),(-6.5,2)),
'AIRE':      pose((-.5,6.6),14,md=(6,3),mt=(-6,3.5)),
'FRENTE':    pose((0,7.5),0,(4,0),(-4,0),(7,2),(-7,2),cab='F',an=1.35),
'ESPALDA':   pose((0,7.5),0,(4,0),(-4,0),(7,2),(-7,2),cab='B',an=1.35),
'INDY':      pose((-1.8,4.8),34,md=(6,1.5),mt=A((-.5,.6)),ct=-1,dc=(0,.8)),
'MELON':     pose((1.5,4.8),-16,md=A((1.5,.6)),mt=(-5,7),tras='d'),
'MORRO':     pose((-1.5,6),26,m_('T_SUBE15',4.6),m_('T_SUBE15',-4.6),md=A((7.8,2.8)),mt=(-6,5)),
'COLA':      pose((2.5,6),-26,m_('T_BAJA15',4.6),m_('T_BAJA15',-4.6),md=(6,5),mt=A((-7.8,2.8))),
'METODO':    pose((2,6.8),-28,m_('T_SUBE30',4),m_('T_SUBE30',-4),A((-2.4,1.6)),(-5.5,5),rd=1,rt=1),
'RAIL':      pose((0,8.6),6,md=(7,1),mt=(-7,1.5)),
'RAIL_LADO': pose((-1,6.6),12,(2.5,0),(-2,0),(7,3),(-7,3),rt=1),
'RAIL_MORRO':pose((1.5,8.4),16,(6,0),(-4,5),(5,-4),(-7,3)),
'RAIL_COLA': pose((-2,8.2),-14,(4,5),(-6,0),(7,4),(-5,-3)),
'EQUI_DEL':  pose((.5,9.2),28,md=(4,-6),mt=(-4,7)),
'EQUI_TRA':  pose((-.5,9.2),-26,md=(4,7),mt=(-6,-2)),
'MANUAL':    pose((-3,8.4),-12,(4,5),(-6,0),(8,1),(-6,3)),
'MANUAL_MORRO':pose((2.5,8.4),14,(6,0),(-4,5),(5,-4),(-8,2)),
'CAE1':      pose((-1.5,8.5),-30,(7.5,5,90),(3,1.5,30),(4,7),(-6,2)),
'CAE2':      pose((-.5,7),-42,(7.6,11,90),(7.6,5,90),(6,4),(-4,-5)),
'CAE3':      pose((0,-.4),-28,(8,5.6,90),(8,-.4,90),(4,7),(-5,-4),rt=1),
'CAE4':      pose((0,0),tumbado=1,estrellas=((-10,12),(-5,14),(0,12))),
'LEVANTA1':  pose((-4.5,2.6),58,(-6.5,S),(-9,S),A((4.4,S+.9)),A((1.6,S+.9)),rd=(-1.6,-1.6),rt=(-4,-1.6)),
'LEVANTA2':  pose((-1.5,3),20,(4,S),(-7,S),A((4,3.5)),(-4,-6),rd=1,rt=1),
'FESTEJA1':  pose((0,10.4),0,(3.5,0),(-3.5,0),(5.5,7),(-5.5,7),cab='F',an=1.2),
'FESTEJA2':  pose((0,12.4),0,(6.5,5),(-6.5,5),(7,6),(-7,6),cab='F',an=1.2),
'ESPECIAL1': pose((0,7)),'ESPECIAL2':pose((0,7)),'ESPECIAL3':pose((0,7)),'ESPECIAL4':pose((0,7)),
'QUIETO1':   pose((0,10.6),2,(3.5,0),(-3.5,0),(3.5,-7.5),(-3.5,-7.5),ct=-1),
'QUIETO2':   pose((0,10.2),0,(3.5,0),(-3.5,0),(3.5,-7.5),(-3.5,-7.5),ct=-1),
'CUESTA_SUBE':pose((-3,7.4),24,q_('T_SUBE45',5),q_('T_SUBE45',-5),(5,0),(-5,-4)),
'CUESTA_BAJA':pose((3.2,7.4),-16,q_('T_BAJA45',5),q_('T_BAJA45',-5),(4,-3),(-5,3)),
'PARED_SUBE':pose((-6,4.5),26,q_('T_SUBE75',5),q_('T_SUBE75',-5),(4,4),(-3,-5),rd=1,rt=-1),
'PARED_BAJA':pose((6,4.5),-18,q_('T_BAJA75',5),q_('T_BAJA75',-5),(3,-5),(-3,4),rd=1,rt=-1),
}
def propio(clave,**k):
    """Cambios de un patinador: nombre de pose = diccionario con lo que cambia"""
    for n,d in k.items(): P[n].setdefault(clave,{}).update(d)
# ---- ODIN: la cerveza (mb = mano que la lleva: 1 la de delante, 0 la de atras) y SOL Y CANA
# va siempre de pie, este como este el, salvo cuando bebe
INCLINADA=["....#.",".####.","####..",".##..."]
BOTELLA=[".#.",".#.","###","###","###","###"]
propio('ODIN',**{n:dict(mb=0) for n in 'MELON MORRO METODO EQUI_DEL'.split()})
propio('ODIN',RUEDA=dict(md=(6.5,-1)),RUEDA_SUBE=dict(md=(6,0)),EMPUJA1=dict(md=(6,0)),EMPUJA2=dict(md=(6,0),mt=(-5,-4),ct=1),EMPUJA3=dict(md=(6,0),mt=(-5,-3),ct=1),AGACHA=dict(md=(6,1)),
 RAIL_MORRO=dict(md=(6,1)),MANUAL_MORRO=dict(md=(6,1)),CUESTA_BAJA=dict(md=(5,0)),PARED_BAJA=dict(md=(4,2)),QUIETO1=dict(md=(5.5,-1)),QUIETO2=dict(md=(4.2,3.2),bot=INCLINADA),CAE4=dict(estrellas=((-12,13),(-7,15),(5,14))))
def y_(*F):
    """Varios adornos en una misma pose"""
    def f(e): [g(e) for g in F]
    return f
def pega(filas,x,h): return lambda e:e['L'].sello(filas,len(filas[0])//2,len(filas)//2,x,h)
SOL1=["....#....",
      ".#.....#.",
      "...###...",
      "..#####..",
      "#.#####.#",
      "..#####..",
      "...###...",
      ".#.....#.",
      "....#...."]
SOL2=["..#...#..",
      ".........",
      "#..###..#",
      "..#####..",
      "..#####..",
      "..#####..",
      "#..###..#",
      ".........",
      "..#...#.."]
_T=dict(pel=(2,2.6),inc=-60,cab='G',pd=(11.5,1.4,80),pt=(11.8,7.4,55),rd=(7,6),rt=(7.4,7),mt=A((-8,3)),ct=1,ancho=28)
propio('ODIN',ESPECIAL1=dict(pel=(0,4),inc=-30,cab='G',pd=(8,3,40),pt=(6,1),md=(7,2),mt=(-5,-5)),
 ESPECIAL2=dict(_T,md=A((4.6,9)),extra=pega(SOL1,9,20)),ESPECIAL3=dict(_T,md=A((4.6,10)),extra=pega(SOL2,9,20)),ESPECIAL4=dict(_T,md=A((4.6,9)),extra=pega(SOL1,9,20)))
# ---- IAGO: MANO INVISIBLE
MANO_I=[".....###.###.......",
        ".##..###.###..##...",
        ".###.###.###.###...",
        "..##.###.###.##....",
        "..###.##.##.###.##.",
        "...############.###",
        "...###############.",
        "....############...",
        ".....#########....."]
def mano(fase):
    """Mano abierta y punteada que aguanta la tabla por debajo: las yemas, macizas; el resto se transparenta y tiembla con la fase"""
    return lambda e:e['L'].sello([''.join('x' if c=='#' and j>2 and (i+j+fase)%2 else c for i,c in enumerate(f)) for j,f in enumerate(MANO_I)],9,8,0,-14)
# de frente, los brazos cruzados van a mano ('manco': figura() no los pinta)
CRUZADOS=["...##......##...",
          "..###......###..",
          ".###x########x#.",
          ".####xx######x#.",
          "..######xx####.."]
_M=dict(inc=0,cab='F',an=1.1,rd=(7.4,4.6),rt=(-7.4,4.6),pd=(-3,2.6),pt=(3,2.6),manco=1)
# parado, de brazos cruzados y dando golpecitos con el pie: es de mecha corta
_C=dict(cab='F',manco=1,inc=0,extra=pega(CRUZADOS,0,13))
propio('IAGO',RUEDA=dict(md=(6.5,-3),mt=(-5.6,-4.4)),QUIETO1=_C,QUIETO2=dict(_C,cab='R',pd=(4.4,1,30)),ESPECIAL1=dict(pel=(0,7.6),inc=-4,pd=(4,2),pt=(-4,2),md=(7,2),mt=(-7,2)),
 **{f'ESPECIAL{i+2}':dict(_M,pel=(0,(5.4,6.4)[i%2]),extra=y_(pega(CRUZADOS,0,9+i%2),mano(i%2))) for i in range(3)})
# ---- GRICH: SCRATCH
NOTA=["..#.","..##","..#.","###.","###."]; NOTAS=[".#####",".#...#",".#...#","##..##","##..##"]
_S=dict(cab='G',pel=(-2,5.6),inc=20,pt=(-6,2.6),pd=(3,3),mt=A((-5,16.4)),ct=1,ancho=28)
CASCO=[".###","#xx#","#xx#",".###"]
def casco(e):
    """El auricular, por encima de la mano"""
    e['L'].sello(CASCO,1,3,e['cu'][0]-4,e['cu'][1]+3)
# parado, un cafe para llevar
CAFE=["#####","xxxxx",".###.",".###.",".###."]
propio('GRICH',RUEDA=dict(md=(7,-1.6),mt=(-6.6,-2.6)),EMPUJA1=dict(md=(7,-1),mt=(-6,-1)),QUIETO1=dict(md=(4.6,-2),cafe=1),QUIETO2=dict(md=(4.2,2.4),cafe=1),ESPECIAL1=dict(_S,pel=(-1,6),md=(6,-3),ancho=21,extra=casco),ESPECIAL2=dict(_S,md=A((8,.6)),extra=y_(casco,pega(NOTA,12,17))),
 ESPECIAL3=dict(_S,md=A((3.5,.6)),extra=y_(casco,pega(NOTAS,12,20))),ESPECIAL4=dict(_S,md=A((8,.6)),extra=y_(casco,pega(NOTA,12,17))))

# ---- JAUKS: 900 Y PICO, dos vueltas y media: de lado, de frente, del otro lado (el mismo dibujo en espejo) y de espaldas, encogido y agarrado a la tabla
def remolino(fase):
    """La estela: un aro ladeado que lo rodea y cabecea como una peonza. Lo de atras lo tapa el; lo de delante le pasa por encima. El hueco va con la nariz:
    fase 0 a la derecha, 1 delante, 2 a la izquierda, 3 detras"""
    def f(e):
        c=e['L'].c; T,D=np.zeros((2,CH,CW),bool)
        for d in range(0,360,2):
            r=math.radians(d); x=12*math.cos(r); m=D if d>180 else T
            if (d+90*fase+28)%360>=56: m[CY-1-int(round(9+3.4*math.sin(r)+x*(.14 if fase<2 else -.14))),CX+int(round(x))]=True
        for m,v in ((T,c==0),(D,True)): m=m&v; c[crece(m)&~m&v]=1; c[m]=2
    return f
_G=dict(ancho=28,pel=(-1.2,4.6),inc=26,pd=(4.4,0),pt=(-4,0),md=(3.4,-3.4),mt=A((-.5,.6)),ct=-1)
_H=dict(ancho=28,pel=(0,4.8),inc=0,an=.9,pd=(2.6,0),pt=(-2.6,0))
# parado, saluda con desgana: si, me lo dicen mucho
PALMA=["#.#.#","#####",".###."]
_Q=dict(cab='H',inc=0,mt=A((-3.4,11)),ct=-1,an=1.1)
propio('JAUKS',RUEDA=dict(pel=(-.5,10.6),md=(7,-3.5),mt=(-6,-5)),EMPUJA3=dict(inc=14,pt=(-7,S+1,-35),mt=(5.4,-2)),INDY=dict(pel=(-1,4.8),inc=24,pt=(-4,0),md=(6,1)),COLA=dict(pel=(1.6,6),inc=-18,md=(5,4)),
 FESTEJA1=dict(md=(6.8,5),mt=(-6.8,5)),QUIETO1=dict(_Q,md=(5,2.6),extra=pega(PALMA,8,21)),QUIETO2=dict(_Q,md=(4,4),extra=pega(PALMA,6,22)),ESPECIAL1=dict(_G,extra=remolino(0)),ESPECIAL2=dict(_H,cab='F',md=A((1,.6)),mt=A((-1,.6)),extra=remolino(1)),
 ESPECIAL3=dict(_G,espejo=1,extra=remolino(0)),ESPECIAL4=dict(_H,cab='B',md=A((5,.6)),mt=A((-5,.6)),extra=remolino(3)))
P['MANUAL']['JAUKS']=P['RAIL_COLA']; P['MANUAL_MORRO']['JAUKS']=P['RAIL_MORRO']      # el manual y el grind de punta, con la misma postura: 2 dibujos menos, que es alto y el paquete va justo

# tumbado boca arriba: el cuerpo a partir de la cabeza (que es la de siempre, girada); la ultima fila es el suelo. Odin, con la botella tiesa
TUMBADO={
'ODIN':   ["...#............",
           "...#............",
           "..###...........",
           "..###...........",
           "..###...........",
           "..###....##.....",
           "........####....",
           "..###..##xx##...",
           "..###..##..x##..",
           ".g###g###...##..",
           "ggx##gx##...x##.",
           "gggxxggx##...##.",
           "gggggggx##...###",
           "gggggggg##...###"],
'IAGO':   ["..........##....",
           ".........####...",
           "........##xx##..",
           ".##.....##..x##.",
           "####gggg##...##.",
           "#x##ggggx##..x##",
           "##x##ggggx##..##",
           "###x####ggx##.##",
           "########ggg##.##"],
'GRICH':  ["...............",
           ".........gg....",
           "........gggg...",
           "...###.ggggggg.",
           ".######xggx.ggx",
           "#######xgg..xgg",
           "########xgg..##",
           "###x####xgg.###",
           "########xggx###"],
'JAUKS':  ["..........###.",
           ".........#xx#.",
           ".........#xx##",
           ".........##.##",
           ".###....##..##",
           "#######x##..##",
           "##x###x##..###",
           "###xxx###..###"]}
def tumba(L,quien,p):
    f=gira(CAB[quien]['R'][0],1); L.sello(f,0,len(f)-1,-14,S); q=TUMBADO[quien]; x=-14+len(f[0])
    L.sello([r.replace('g','#') for r in q],0,len(q)-1,x,S); m=np.zeros((CH,CW),bool)
    for j,r in enumerate(q):
        for i,c in enumerate(r): m[CY-S-len(q)+j,CX+x+i]=c=='g'
    gris(L,m)
    for x,h in p['estrellas']: L.sello([".#.","###",".#."],1,1,x,h)
    c=L.c; c[:,CX+14:]=0; c[:,:CX-14]=0; return c
ANCHO=21; AJUSTE={}
def cuerpo(quien,nombre):
    """-> lienzo del cuerpo. Si pasa de 21 puntos (3 octetos: el camino rapido de sprite.s), encoge las manos por el lado que mas sale"""
    for f in (1,.94,.88,.82,.76):                # y si no basta, estrecha tambien pies y cadera
        lo,hi=-30.,30.
        for _ in range(16):
            c=figura(quien,nombre,lo,hi,f); k=np.nonzero(c.any(0))[0]; a,b=int(k[0])-CX,int(k[-1])-CX
            AJUSTE[quien,nombre]=(f,b-a+1)
            if b-a<P[nombre].get(quien,{}).get('ancho',ANCHO) or 'tumbado' in P[nombre]: return c[:,::-1] if 'espejo' in P[nombre].get(quien,{}) else c
            m=max(-1.5,min(1.5,P[nombre]['pel'][0]))*.6
            if b-m>=m-a: hi=min(hi,b)-1
            else: lo=max(lo,a)+1
    return c
def figura(quien,nombre,lo,hi,fx=1):
    p=P[nombre]; p={**p,**p.get(quien,{})}; t=TALLE[quien]; G=t['gris']
    if fx<1:
        for k in ('pel','pd','pt','md','mt'):
            if k[0]=='p' or isinstance(p[k],A): p[k]=type(p[k])((p[k][0]*fx,*p[k][1:]))
        p['inc']*=fx
    L=Lienzo(); kl=(t['mu']+t['pi'])/11; ks=(t['br']+t['an'])/8.6
    if 'tumbado' in p: return tumba(L,quien,p)
    an=p.get('an',1); r=math.radians(p['inc']); up=(math.sin(r),math.cos(r)); de=(up[1],-up[0])
    pel=(p['pel'][0],p['pel'][1]*kl if p['pel'][1]>3 else p['pel'][1]); W=lambda o,u,v:(o[0]+up[0]*u+de[0]*v,o[1]+up[1]*u+de[1]*v)
    hom=W(pel,t['tr'],0); HD,HT=W(hom,-.8,t['ho']*an),W(hom,-.8,-t['ho']*an); CD,CT=W(pel,0,t['ca']*an),W(pel,0,-t['ca']*an)
    def pierna(c,f,lado):
        g=math.radians(f[2] if len(f)>2 else 0); tob=(f[0]-math.sin(g)*1.6-.6*math.cos(g),f[1]+1.6*math.cos(g)-.6*math.sin(g)); k=lado if isinstance(lado,tuple) else codo(c,tob,t['mu'],t['pi'],lado)
        ml=hueso(c,k,*t['rmu'])|hueso(k,tob,*t['rpi']); L.capa(ml); 'p' in G and gris(L,ml); 'junta' in R and R['junta'](e,k,c,tob,4)
        L.capa(zapato(f[0],f[1],f[2] if len(f)>2 else 0,t['pie']))
        return k
    def brazo(h,m,lado,i):
        m=m if isinstance(m,A) else (h[0]+m[0]*ks,h[1]+m[1]*ks); m=(min(hi-t['man'],max(lo+t['man'],m[0])),m[1]); k=codo(h,m,t['br'],t['an'],lado)
        mb=hueso(h,k,*t['rbr'])|hueso(k,m,t['rbr'][1]); mm=bola(m,t['man']); L.capa(mb|mm,funde=(*h,2.6)); 'v' in G and gris(L,mb&bola(h,2.3)); 'junta' in R and R['junta'](e,k,h,m,3); R.get('mano',lambda *a:0)(e,m,i); return m
    cu=W(hom,.2,.3); q=t.get('cue',(0,0)); cu=(cu[0]+p['dc'][0]+q[0]*(p['cab']=='R'),cu[1]+p['dc'][1]+q[1]); R=RASGOS[quien]; e=dict(L=L,W=W,pel=pel,hom=hom,cu=cu,p=p,t=t,nombre=nombre)
    if p.get('tras')=='d': brazo(HD,p['md'],p['cd'],1)
    pierna(CT,p['pt'],p['rt']); pierna(CD,p['pd'],p['rd'])
    if 'baja' in t: tr=falda(e)
    else: a=.5*(p['cab'] in 'FBH'); u=W(pel,t['tr']*.45,0); tr=hueso(pel,u,t['cadera']+a,t['talle']+a)|hueso(u,W(hom,-t['pecho']*.55,0),t['talle']+a,t['pecho']+a)|hueso(W(hom,-1.4,-t['ho']*an*.8),W(hom,-1.4,t['ho']*an*.8),1.4)
    L.capa(tr); e['tr']=tr; R.get('ropa',lambda e:0)(e)
    f,ax,ay=CAB[quien][p['cab']]
    L.sello(f,ax,ay,*cu)
    if 'manco' not in p: brazo(HT,p['mt'],p['ct'],0); p.get('tras')=='d' or brazo(HD,p['md'],p['cd'],1)
    for x,h in p.get('estrellas',()): L.sello([".#.","###",".#."],1,1,x,h)
    if 'extra' in p: p['extra'](e)
    return L.c
# ---------------------------------------------------------------- rasgos: lo que no es esqueleto
# ropa(e): tras pintar el tronco. mano(e,sitio,i): tras cada brazo (i=0 el de atras, 1 el de delante). junta(e,k,a,b,n): en cada codo (n=3) y rodilla (n=4)
def banda(e,v0,v1):
    """Puntos del tronco entre v0 y v1 a lo ancho (hacia delante)"""
    yy,xx=np.mgrid[0:CH,0:CW]; o=e['pel']; d=(e['W'](o,0,1)[0]-o[0],e['W'](o,0,1)[1]-o[1]); v=(xx-CX-o[0])*d[0]+(CY-.5-yy-o[1])*d[1]; return e['tr']&(v>=v0)&(v<v1)
def chaleco(e):
    """A cuadros, abierto: por delante asoma la camiseta"""
    k=e['p']['cab']; gris(e['L'],e['tr']&~(banda(e,.5,2.6) if k=='R' else banda(e,-1,1) if k=='F' else e['tr']&False))
def botella(e,m,i):
    """En la mano mb. El dibujo se apoya en ella"""
    if i==e['p'].get('mb',1): (e['L'].sello(e['p']['bot'],1,3,m[0],m[1]+1) if 'bot' in e['p'] else e['L'].sello(BOTELLA,1,5,*m))
def vaso(e,m,i):
    if i and 'cafe' in e['p']: e['L'].sello(CAFE,2,4,*m)
def capucha(e,m,i):
    """Caida a la espalda: un bulto en la nuca, por encima del brazo de atras"""
    if i: return
    k=e['p']['cab']; L=e['L']; x,h=e['cu']
    if k=='R': L.sello(["..###.",".#####","#x####","##xxx#",".####."],5,3,x-2,h)
    elif k=='F': L.sello(["##......##","###....###",".##x..x##."],5,1,x,h)
    else: L.sello(["##########","#xxxxxxxx#",".#xxxxxx#.","..######.."],5,0,x,h)
def falda(e):
    """Camiseta de tres tallas mas: recta de hombros a medio muslo"""
    o,t=e['pel'],e['t']; q=e['W'](o,1,0); w=e['W'](o,0,1); n=t['tr']-.4
    def f(X,H): u=(X-o[0])*(q[0]-o[0])+(H-o[1])*(q[1]-o[1]); v=abs((X-o[0])*(w[0]-o[0])+(H-o[1])*(w[1]-o[1])); return (u>=-t['baja'])&(u<=n)&(v<=t['cadera']+(t['pecho']-t['cadera'])*(u+t['baja'])/(n+t['baja']))
    return _area(o[0]-12,o[0]+12,o[1]-12,o[1]+12,f)
def cadena(e):
    """Al cuello, en V, por encima de la camiseta"""
    if e['p']['cab']!='B':
        a=1 if e['p']['cab']=='R' else 0
        for u,v in ((-1.2,-2),(-2.2,-1),(-3.2,0),(-2.2,1),(-1.2,2)): x,h=e['W'](e['hom'],u,v+a); e['L'].punto(x,h)
TOPES={3:["###","#x#","###"],4:["####","#xx#","#xx#",".##."]}
def almohadilla(e,k,a,b,n):
    """Codera (n=3) o rodillera (n=4): tope oscuro con cerco blanco, como el casco, en la articulacion k y un poco hacia fuera de la linea a-b.
    El filo negro de la codera corta el brazo; el de la rodillera respeta la pierna, que si no se queda en trozos"""
    x,h=k[0]-(a[0]+b[0])/2,k[1]-(a[1]+b[1])/2; d=math.hypot(x,h) or 1; L=e['L']; v=L.c==2; q=TOPES[n],n//2,n//2,k[0]+x/d*.5+(n==4)*.5,k[1]+h/d*.5-(n-2)/2
    L.sello(*q)
    if n==4: L.c[v]=2; L.sello(*q,False)
RASGOS={'ODIN':dict(ropa=chaleco,mano=botella),'IAGO':dict(ropa=chaleco,mano=capucha),'GRICH':dict(ropa=cadena,mano=vaso),'JAUKS':dict(junta=almohadilla)}

# ---------------------------------------------------------------- tabla
LLANA=["x#xxxxxxxxxxxxxxxxx#x",
       ".x#################x.",
       "..xx###xxxxxxx###xx..",
       "...x###x.....x###x...",
       "....xxx.......xxx...."]
MANO={'T_LLANA':(LLANA,10),
# girando sobre su eje largo: se ve la lija (negra), el canto, la panza con los ejes y otra vez el canto
'T_FLIP1':(["...xxxxxxxxxxxxxxx...",
            ".xx###############xx.",
            "x##xxxxxxxxxxxxxxx##x",
            "x##xxxxxxxxxxxxxxx##x",
            ".xx###############xx.",
            "...xx##xxxxxxx##xx...",
            "....xxxx.....xxxx...."],10),
'T_FLIP2':([".....xx.......xx.....",
            "..xxx##xxxxxxx##xxx..",
            ".x#################x.",
            "x####xx#######xx####x",
            "x####xx#######xx####x",
            ".x#################x.",
            "..xxx##xxxxxxx##xxx..",
            ".....xx.......xx....."],10),
'T_FLIP3':(["....xxx.......xxx....",
            "...x###x.....x###x...",
            "..xx###xxxxxxx###xx..",
            ".x#################x.",
            "x#xxxxxxxxxxxxxxxxx#x",
            ".x.................x."],10),
'T_FLIP4':(["....xx.........xx....",
            ".xxx##xxxxxxxxx##xxx.",
            "x###################x",
            "x##xxxxxxxxxxxxxxx##x",
            ".xx###############xx.",
            "...xxxxxxxxxxxxxxx..."],10),
# girando en el plano (shove-it): escorzo, de punta y escorzo al reves
'T_SHOV1':(["............xxxx.",
            ".........xxx###x",
            "......xxx######x",
            "...xxx######xxx.",
            "xxx######xxx##x.",
            "x#####xxx..x##x.",
            "x##xxx......xx..",
            ".xx##x..........",
            "..x##x..........",
            "...xx..........."],8),
'T_SHOV2':([".xxxxxxx.",
            "x#######x",
            "x#######x",
            ".xxxxxxx.",
            "x##xxx##x",
            "x##x.x##x",
            ".xx...xx."],4),
'T_LADO':(["....xxxxx....",
          "..xx#####xx..",
          ".x#########x.",
          "x####xxx####x",
          "x###xxxxx###x",
          "x###########x",
          ".x##xxxxx##x.",
          "..xx#####xx..",
          "....xxxxx...."],6),
'T_COLA':([".................xx.",
          "...............xx##x",
          "............xxx##xx.",
          ".........xxx###xx...",
          "......xxx###x###x...",
          "...xxx###xxxx###x...",
          ".xx###xxx....xxx....",
          "x####xx.............",
          ".xx###x.............",
          "..x###x.............",
          "...xxx.............."],10),
}
def tabla(nombre):
    if nombre=='T_SHOV3': return tabla('T_SHOV1')[:,::-1]
    if nombre.startswith('T_BAJA') or nombre=='T_MORRO': return tabla(nombre.replace('BAJA','SUBE').replace('MORRO','COLA'))[:,::-1]
    L=Lienzo(); g,piv=INCLI.get(nombre,(0,0)); r=math.radians(g); c,s=math.cos(r),math.sin(r)
    if nombre in MANO: F,ax=MANO[nombre]; L.sello(F,ax,0,0,len(F)-6,False); return L.c
    Q=lambda u,v:(piv+(u-piv)*c-v*s,(u-piv)*s+v*c-5)
    z=9.4 if abs(g)<20 else 9.9; m=lineas(Q(-z,4.5),Q(-7.6,3.6),Q(7.6,3.6),Q(z,4.5)); a=abs(g); w,h=(3,2) if a<40 else (2,2) if a<50 else (2,3)
    for u in (-5.6,5.6):
        x,y=Q(u,2.05); x0,y0=int(math.floor(x-w/2+1)),int(math.floor(y-h/2+.5)); m[CY-y0-h:CY-y0,CX+x0:CX+x0+w]=True
    L.capa(m); return L.c
def sprite(c,fila0):
    """Lienzo -> octetos del sprite (formato en src/sprite.s) con los justos. fila0: fila del lienzo que cae en sy"""
    f=np.nonzero(c.any(1))[0]; k=np.nonzero(c.any(0))[0]; y0,x0,x1=int(f[0]),min(int(k[0]),CX),max(int(k[-1]),CX)   # el ancla, siempre dentro: al dar la vuelta se cuenta desde el otro lado
    w=(x1-x0+7)//7; assert w<=4 and 4+w*2*(int(f[-1])+1-y0)<256,'sprite de mas de 255 octetos o de 4 de ancho'; c=c[y0:f[-1]+1,x0:x0+w*7]; o=bytearray([w,len(c),CX-x0,fila0-y0]); p=1<<np.arange(7)
    for r in c.reshape(len(c),w,7): o+=bytes(np.stack([((r>0)*p).sum(1),((r==2)*p).sum(1)],1).astype(np.uint8).ravel().tolist())
    return bytes(o)
def sitio(n):
    """(dx,dy) del cuerpo respecto a la tabla, mirando a la derecha: en sx+dx, sy-dy. Llano y aire, (0,5); cuestas, segun el paso de 15 grados; CAE y LEVANTA, por el suelo"""
    if n[:3] in ('CAE','LEV'): return 0,0
    if n[:4] in ('CUES','PARE') or n in ('RUEDA_SUBE','RUEDA_BAJA'): k=int(PAREJA[n][-2:])//15; return (-k if 'SUBE' in n else k),6-k
    return 0,5
def ancla(n): return CY+5 if n[:3] in ('CAE','LEV') else CY       # fila del lienzo que cae en la sy del cuerpo
def dibujo(quien,n):
    """Sprite de una pose cualquiera de poses.py. La tabla se pinta en (sx,sy); el cuerpo, donde dice sitio()"""
    return sprite(tabla(n),CY+5) if n.startswith('T_') else sprite(cuerpo(quien,n),ancla(n))
def paquete(quien):
    """Los octetos de $9800: tabla de direcciones (bajos en +0, altos en +$80) y sprites desde +$100. Los repetidos se guardan una vez"""
    q=hashlib.sha1(open(__file__,'rb').read()+' '.join(POSES).encode()).hexdigest()[:16]; f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build',f'pat_{quien}_{q}.bin')
    if os.path.exists(f): return open(f,'rb').read()                    # ya dibujado con este mismo codigo
    o=bytearray(256); visto={}
    for i,n in enumerate(POSES):
        d=dibujo(quien,n)
        if d not in visto: visto[d]=0x9800+len(o); o+=d
        o[i],o[128+i]=visto[d]&255,visto[d]>>8
    assert len(POSES)<=128 and len(o)<=MAXP,f'{quien}: {len(o)} octetos'
    if os.path.isdir(os.path.dirname(f)):
        for v in glob.glob(os.path.join(os.path.dirname(f),f'pat_{quien}_*')): os.remove(v)
        open(f,'wb').write(o)
    return bytes(o)
# tabla que acompana a cada pose del cuerpo (las que no estan, T_LLANA; None = va suelta)
PAREJA={'METODO':'T_SUBE30','MORRO':'T_SUBE15','COLA':'T_BAJA15','CUESTA_SUBE':'T_SUBE45','CUESTA_BAJA':'T_BAJA45','RAIL_LADO':'T_LADO','RUEDA_SUBE':'T_SUBE30','RUEDA_BAJA':'T_BAJA30','SALTA':'T_COLA','RAIL_MORRO':'T_MORRO','RAIL_COLA':'T_COLA','MANUAL':'T_COLA','MANUAL_MORRO':'T_MORRO','PARED_SUBE':'T_SUBE75','PARED_BAJA':'T_BAJA75',
'CAE1':None,'CAE2':None,'CAE3':None,'CAE4':None,'LEVANTA1':None,'LEVANTA2':None}
def parejas():
    """Indice de la tabla que acompana a cada pose del cuerpo, en el orden de poses.py (255 = ninguna)"""
    return [255 if (t:=PAREJA.get(n,'T_LLANA')) is None else POSES.index(t) for n in CUERPO]

# ---------------------------------------------------------------- retratos de 84x96 para elegir patinador (tools/retratos/*.png, 1 punto = 1 pixel)
def retrato(quien):
    from PIL import Image
    a=(np.array(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'retratos',quien.lower()+'.png')).convert('L'))>127).astype(np.uint8); assert a.shape==(96,84),a.shape; return a
if __name__=='__main__':
    for q in CLAVES:
        T={n:dibujo(q,n) for n in POSES}; print(q,len(paquete(q)),'octetos; encogidos:',' '.join(f'{n}{a[0]}' for (k,n),a in AJUSTE.items() if k==q and a[0]<1),'| de mas de 3 octetos de ancho:',' '.join(f'{n}({d[0]}x{d[1]})' for n,d in T.items() if d[0]>3),'| mas de 30 filas:',' '.join(f'{n}({d[1]})' for n,d in T.items() if d[1]>30))
