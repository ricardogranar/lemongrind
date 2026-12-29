"""Los cuatro patinadores de LIJA y su tabla: esqueleto articulado -> dibujo de 1 bit con mascara -> paquete de $9800.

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
CLAVES=('CHISPA','TOCHO','NIEBLA','PACO')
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
CAB={
'CHISPA':dict(R=(["...####...",
                  "..##x###..",
                  ".###x####.",
                  ".#########",
                  "..xxxxxxxx",
                  "..x##x##..",
                  "..x######.",
                  "...#####.."],4,7),
              F=(["..#####..",
                  ".###x###.",
                  "####x####",
                  "#########",
                  ".xxxxxxx.",
                  ".##x#x##.",
                  ".#######.",
                  "..#####.."],4,7),
              B=(["..#####..",
                  ".###x###.",
                  "####x####",
                  "#########",
                  ".xxxxxxx.",
                  ".###x###.",
                  "..#x#x#..",
                  "...###..."],4,7)),
'TOCHO':dict(R=([ "...###.##...",
                  ".##########.",
                  "############",
                  ".####x##x##.",
                  "..###x##x#..",
                  "..xxxxxxxx..",
                  "..x####x##..",
                  "..#########.",
                  "..#####xxx..",
                  "...######..."],5,9),
             F=([ "...###.##...",
                  ".##########.",
                  "############",
                  ".###x##x###.",
                  "..##x##x##..",
                  "..xxxxxxxx..",
                  ".###x##x###.",
                  ".##########.",
                  "..##xxxx##..",
                  "...######..."],5,9),
             B=([ "...###.##...",
                  ".##########.",
                  "############",
                  ".###x##x###.",
                  "..##x##x##..",
                  "..xxxxxxxx..",
                  ".##########.",
                  ".##########.",
                  "..########..",
                  "...######..."],5,9)),
'NIEBLA':dict(R=(["...###....",
                  "..#####...",
                  ".#######..",
                  "####xxx##.",
                  "###xxxxx#.",
                  "###xxxxx#.",
                  ".###xxx##.",
                  "..#####..."],4,7),
              F=(["....#....",
                  "...###...",
                  "..#####..",
                  ".##xxx##.",
                  "##xxxxx##",
                  "##xxxxx##",
                  ".##xxx##.",
                  "..#####.."],4,7),
              B=(["....#....",
                  "...###...",
                  "..##x##..",
                  ".###x###.",
                  "####x####",
                  "####x####",
                  ".#######.",
                  "..#####.."],4,7)),
'PACO':dict(R=([  "....x#....",
                  ".########.",
                  "##########",
                  ".#########",
                  "..xxxxxx..",
                  "..###x##..",
                  "..#######.",
                  "..###xxxx.",
                  "...####..."],4,8),
            F=([  "....#.....",
                  "..#######.",
                  "##########",
                  ".#########",
                  "..xxxxxxx.",
                  "..##x#x##.",
                  "..#######.",
                  "..#xx#xx#.",
                  "...#####.."],5,8),
            B=([  "....#.....",
                  "..#######.",
                  "##########",
                  ".#########",
                  "..xxxxxxx.",
                  "..#######.",
                  "..#######.",
                  "..##x#x##.",
                  "...#####.."],5,8)),
}
# proporciones: muslo, pierna, tronco, brazo, antebrazo; radios; medio ancho de hombros y de cadera
TALLE={
'CHISPA':dict(mu=5.4,pi=5.6,tr=7.4,br=4.2,an=4.4,rmu=(1.9,1.5),rpi=(1.5,1.2),rbr=(1.25,1.05),man=1.15,ho=2.0,ca=1.3,pecho=2.5,talle=2.0,cadera=2.2,pie=4,gris='p'),
'TOCHO': dict(mu=4.8,pi=4.9,tr=7.6,br=3.1,an=3.1,rmu=(2.5,2.0),rpi=(2.0,1.7),rbr=(1.8,1.4),man=1.4,ho=3.3,ca=2.0,pecho=3.8,talle=4.7,cadera=3.6,pie=5,gris=''),
'NIEBLA':dict(mu=5.7,pi=5.8,tr=7.2,br=4.0,an=4.1,rmu=(1.5,1.3),rpi=(1.3,1.1),rbr=(1.5,1.5),man=1.25,ho=2.1,ca=1.4,pecho=2.8,talle=2.8,cadera=3.2,pie=4,gris='tb'),
'PACO':  dict(mu=5.1,pi=5.3,tr=6.8,br=4.1,an=4.3,rmu=(1.7,1.4),rpi=(1.3,1.1),rbr=(1.25,1.05),man=1.1,ho=1.9,ca=1.2,pecho=2.5,talle=2.3,cadera=2.1,pie=4,gris='t',cu=(1,-.6)),
}
def codo(a,b,l1,l2,lado):
    """Articulacion de dos huesos: donde cae la rodilla o el codo. lado: +1 hacia la izquierda del vector a->b, -1 a la derecha"""
    dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1e-6; q=min(d,l1+l2-.01); k=(l1*l1-l2*l2+q*q)/(2*q); s=math.sqrt(max(0,l1*l1-k*k))
    if d>l1+l2: k=d*l1/(l1+l2); s=0
    return a[0]+dx/d*k-dy/d*s*lado, a[1]+dy/d*k+dx/d*s*lado
class A(tuple): pass                 # mano en un sitio fijo respecto al ancla (agarres), en vez de respecto al hombro
def pose(pel,inc=0,pd=(5,0),pt=(-5,0),md=(6,-3),mt=(-6,-3),rd=1,rt=-1,cd=-1,ct=1,cab='R',gc=0,dc=(0,0),cola=(-5,1),**k):
    return dict(pel=pel,inc=inc,pd=pd,pt=pt,md=md,mt=mt,rd=rd,rt=rt,cd=cd,ct=ct,cab=cab,gc=gc,dc=dc,cola=cola,**k)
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
'RUEDA_BAJA':pose((-.2,10.4),-8,q_('T_BAJA30',5),q_('T_BAJA30',-5),(6,0),(-6,1),cola=(-5,3)),
'EMPUJA1':   pose((1,10),16,(4,0),(-3,4,-50),(5,-4),(-6,-2),rt=1),
'EMPUJA2':   pose((1,9.4),22,(4,0),(0,S),(-3,-6),(6,-3),rt=1,ct=-1),
'EMPUJA3':   pose((1.5,9),28,(4,0),(-8,S+1,-35),(-3,-6),(6,-2),rt=1,ct=-1,cola=(-5,2)),
'AGACHA':    pose((-2,5),36,md=(6,-3),mt=(-6,0),cola=(-5,2)),
'SALTA':     pose((-1,11),2,(4,5),(-6,0),(7,1),(-6.5,2),cola=(-3,-5)),
'AIRE':      pose((-.5,6.6),18,md=(6,3),mt=(-6,3.5),cola=(-4,4)),
'FRENTE':    pose((0,7.5),0,(4,0),(-4,0),(7,2),(-7,2),cab='F',an=1.35,cola=(-5,3)),
'ESPALDA':   pose((0,7.5),0,(4,0),(-4,0),(7,2),(-7,2),cab='B',an=1.35,cola=(4,3)),
'INDY':      pose((-2.8,4.8),50,md=(6,1.5),mt=A((-.5,.6)),ct=-1,cola=(-4,5),dc=(0,.8)),
'MELON':     pose((1.5,4.8),-16,md=A((1.5,.6)),mt=(-5,7),cola=(-4,5),tras='d'),
'MORRO':     pose((-2.5,6),42,m_('T_SUBE15',4.6),m_('T_SUBE15',-4.6),md=A((7.8,2.8)),mt=(-6,5),cola=(-5,5)),
'COLA':      pose((2.5,6),-32,m_('T_BAJA15',4.6),m_('T_BAJA15',-4.6),md=(6,5),mt=A((-7.8,2.8)),cola=(-3,6)),
'METODO':    pose((2,6.8),-36,m_('T_SUBE30',4),m_('T_SUBE30',-4),A((-2.4,1.6)),(-5.5,5),rd=1,rt=1,cola=(-2,6)),
'RAIL':      pose((0,8.6),6,md=(7,1),mt=(-7,1.5),cola=(-5,2)),
'RAIL_LADO': pose((-1,6.6),12,(2.5,0),(-2,0),(7,3),(-7,3),rt=1,cola=(-5,3)),
'RAIL_MORRO':pose((2,8.4),22,(6,0),(-4,5),(5,-4),(-7,3),cola=(-5,4)),
'RAIL_COLA': pose((-2.5,8.2),-16,(4,5),(-6,0),(7,4),(-5,-3),cola=(-4,0)),
'EQUI_DEL':  pose((.5,9.2),38,md=(4,-6),mt=(-4,7),cola=(-3,6)),
'EQUI_TRA':  pose((-.5,9.2),-32,md=(4,7),mt=(-6,-2),cola=(-4,-3)),
'MANUAL':    pose((-3.5,8.4),-14,(4,5),(-6,0),(8,1),(-6,3),cola=(-4,-3)),
'MANUAL_MORRO':pose((3,8.4),20,(6,0),(-4,5),(5,-4),(-8,2),cola=(-5,4)),
'CAE1':      pose((-1.5,8.5),-40,(7.5,5,90),(3,1.5,30),(4,7),(-6,2),cola=(1,6)),
'CAE2':      pose((-.5,7),-58,(7.6,11,90),(7.6,5,90),(1,8),(-4,-5),cola=(1,6)),
'CAE3':      pose((0,-.4),-36,(8,5.6,90),(8,-.4,90),(4,7),(-5,-4),rt=1,cola=(-1,6)),
'CAE4':      pose((0,0),cola=(-2,4),tumbado=1,estrellas=((-9,8),(-4,10),(1,8))),
'LEVANTA1':  pose((-4.5,2.6),74,(-6.5,S),(-9,S),A((4.4,S+.9)),A((1.6,S+.9)),rd=(-1.6,-2.6),rt=(-4,-2.6),cola=(-3,-4)),
'LEVANTA2':  pose((-1.5,3),26,(4,S),(-7,S),A((4,3.5)),(-4,-6),rd=1,rt=1,cola=(-4,-4)),
'FESTEJA1':  pose((0,10.4),0,(3.5,0),(-3.5,0),(4.5,7),(-4.5,7),cab='F',an=1.2),
'FESTEJA2':  pose((0,12.4),0,(6.5,5),(-6.5,5),(6,6),(-6,6),cab='F',an=1.2,cola=(-3,6)),
'QUIETO1':   pose((0,10.6),2,(3.5,0),(-3.5,0),(3.5,-7.5),(-3.5,-7.5),ct=-1,cola=(-3,-5)),
'QUIETO2':   pose((0,10.2),0,(3.5,0),(-3.5,0),A((2.6,11.5)),A((-2.6,11.5)),cab='F',cola=(-3,-5)),
'CUESTA_SUBE':pose((-3.4,7.4),30,q_('T_SUBE45',5),q_('T_SUBE45',-5),(5,0),(-5,-4)),
'CUESTA_BAJA':pose((3.4,7.4),-18,q_('T_BAJA45',5),q_('T_BAJA45',-5),(4,-3),(-5,3),cola=(-4,5)),
'PARED_SUBE':pose((-6.5,4.5),34,q_('T_SUBE75',5),q_('T_SUBE75',-5),(4,4),(-3,-5),rd=1,rt=-1),
'PARED_BAJA':pose((6.5,4.5),-22,q_('T_BAJA75',5),q_('T_BAJA75',-5),(3,-5),(-3,4),rd=1,rt=-1,cola=(-3,5)),
}
def propio(clave,**k):
    """Cambios de un patinador: nombre de pose = diccionario con lo que cambia"""
    for n,d in k.items(): P.setdefault(n,pose((0,8)))[clave]=d
# ---- LA CHISPA: CORTOCIRCUITO
def rayos(*Z):
    def f(e):
        for z in Z: l=lineas(*z); L=e['L']; L.c[crece(l)&~l&(L.c!=2)]=1; L.c[l]=2
    return f
def radiografia(e):
    L=e['L']; W=e['W']; o=e['pel']; L.c[L.c>0]=1; p=e['p']
    H=[(W(o,0,0),W(o,7,0))]+[(W(o,u,-2.2),W(o,u+.4,0),W(o,u,2.2)) for u in (2.4,4.4,6.4)]+[(W(o,-.2,-1.6),W(o,-.2,1.6))]+e['huesos']
    for h in H: L.c[lineas(*h)]=2
    for f in (p['pd'],p['pt']): L.c[lineas((f[0]-1,f[1]+.4),(f[0]+1.5,f[1]+.4))]=2
    L.sello(["..#####..",".#######.","#########","xxxxxxxxx",".##x#x##.",".#######.","..#x#x#.."],4,6,*e['cu'],False)
_E=dict(pel=(0,9.4),inc=0,cab='F',an=1.3,md=(7,5),mt=(-7,5),pd=(7,.6),pt=(-7,.6))
propio('CHISPA',INDY=dict(pel=(-1.6,4.8),inc=42,cola=(-3,5),md=(5.5,2)),MORRO=dict(cola=(-2,6)),
 ESPECIAL1=dict(pel=(0,4.8),inc=6,md=A((7.8,1.6)),mt=A((-7.8,1.6)),an=1.3,cola=(-4,4),pd=(4,0),pt=(-4,0),extra=rayos([(8,5),(9,7),(8,8),(9,10)],[(-8,5),(-9,7),(-8,8),(-9,10)])),
 ESPECIAL2=dict(_E,cola=(1,8),extra=rayos([(-9,17),(-7,19),(-8,20),(-6,22)],[(9,18),(7,20),(8,21),(6,23)])),
 ESPECIAL3=dict(_E,cola=(1,8),extra=radiografia),
 ESPECIAL4=dict(pel=(0,7),inc=4,md=(4.5,8),mt=(-4,-5),ct=-1,cola=(-4,4),extra=rayos([(9,16),(7,19),(10,19),(7,23)])),
 QUIETO2=dict(cab='R',md=(4,4.4),mt=A((-2.6,10.4)),ct=-1))
# ---- TOCHO: HORNADA
BARRA=["..###############..",".####x###x###x####.","####x###x###x######",".#################."]
def pan(x,h,filas=BARRA,ax=9): return lambda e:e['L'].sello(filas,ax,len(filas)-1,x,h)
propio('TOCHO',AGACHA=dict(pel=(-.5,5.2),inc=26,md=(5,-4),mt=(-4,-3),pt=(-4.5,0),pd=(4.5,0)),INDY=dict(pel=(-1.6,4.8),inc=40,md=(5,3),pt=(-5,0),pd=(5,0),dc=(-1.4,.8)),MORRO=dict(pel=(-1,6.2),inc=26,mt=(-5,6)),
 EMPUJA3=dict(pel=(1.6,8.8),inc=18,pt=(-6,S),md=(5,-4),mt=(-4,-4)),EQUI_DEL=dict(pel=(0,8.6),inc=24,mt=(-5,7)),MANUAL_MORRO=dict(pel=(1.5,8.2),inc=12),LEVANTA1=dict(pel=(-3.4,3.4),inc=58,pd=(-5,S),pt=(-6.6,S),md=A((4.6,S+1)),mt=A((1.8,S+1)),rd=(-.8,-2),rt=(-3,-2)),
 CAE2=dict(pel=(-1.5,7),inc=-48),CAE3=dict(inc=-26),
 ESPECIAL1=dict(pel=(-1,5.6),inc=10,md=(3.5,-4.5),mt=(5,-5),ct=1,extra=pan(0,5,BARRA)),
 ESPECIAL2=dict(pel=(0,5),inc=0,cab='F',md=(3.2,7.8),mt=(-3.2,7.8),an=1.25,dc=(0,-1.5),liso=1,extra=pan(0,22)),
 ESPECIAL3=dict(pel=(0,4.4),inc=0,cab='F',md=(5,5.5),mt=(-5,5.5),an=1.25,dc=(0,-1.5),liso=1,extra=pan(0,25)),
 ESPECIAL4=dict(pel=(-1,8),inc=-10,md=(5,1.5),mt=(-5,-4),ct=-1,extra=pan(-1,15,["..........###","........#x###","......###x##.","....#x#####..","...##x###....","..x#####.....","...###......."],2)),
 QUIETO2=dict(md=(-2.6,-5),mt=(2.6,-6),liso=1))
# ---- NIEBLA: DESVANECE
def trama(f):
    """Se hace transparente todo punto en que f(x,y) sea falso"""
    def g(e): c=e['L'].c; yy,xx=np.mgrid[0:CH,0:CW]; c[~f(xx,yy)]=0
    return g
def ondas(e):
    c=e['L'].c; q=c.copy()
    for y in range(CH): c[y]=np.roll(q[y],(0,2,0,-2)[y//2%4])
_N=dict(pel=(-.5,6.6),inc=14,md=(6,4),mt=(-6,4))
propio('NIEBLA',ESPECIAL1=dict(pel=(-.5,5.6),inc=10,md=(-3,-2.5),mt=(3,-3.5),ct=-1),
 ESPECIAL2=dict(_N,extra=lambda e:gris(e['L'],e['L'].c==2)),ESPECIAL3=dict(_N,extra=trama(lambda x,y:((x+2*y)%4==0)&(y%2==0)|((x+y*3)%7==0))),ESPECIAL4=dict(_N,extra=ondas),
 QUIETO2=dict(cab='R',md=(-3.4,-3.5),mt=(3.4,-4.5),ct=-1))
# ---- DON PACO: el baston, y LA SIESTA
# dibujos enteros a mano: (filas, columna del ancla, h de la ultima fila). 'g' = gris
_TUMBADO=["..####......####.....",
          ".######....###x......",
          ".#######..###x##.....",
          ".#######x###x.###....",
          ".######x##gx...##....",
          "..xxxxx#gg#x...###...",
          "..##x##gggg#x...##...",
          "...####ggggg##.####..",
          "....xx#gggggg#.#####."]
DIBUJOS={('PACO','ESPECIAL2'):([
          ".####................",
          "....#..........#.....",
          "...#..........##.....",
          "..#......##########..",
          ".####....#....###....",
          ".............###.....",
          ".............###.....",
          "............###......"]+_TUMBADO,10,0),
('PACO','ESPECIAL3'):([
          ".###.............##..",
          "...#...........###...",
          "..#......#..###......",
          ".###.....####.###....",
          "....###......####....",
          ".....#.......###.....",
          "....###.....###......",
          "............###......"]+_TUMBADO,10,0)}
propio('PACO',RUEDA=dict(bm=1,md=(5.6,-4.4),baston=(.6,-8),gancho=-1),RUEDA_SUBE=dict(baston=(-2,-7)),EMPUJA1=dict(mt=(-5,-3),baston=(-1,-9)),EMPUJA2=dict(mt=(-4,-4),baston=(-1.5,-9)),EMPUJA3=dict(mt=(-5,-4),baston=(-3,-8),pt=(-7,S)),
 AGACHA=dict(baston=(-1,7)),SALTA=dict(baston=(-2,8)),AIRE=dict(baston=(-2,8)),FRENTE=dict(baston=(-1,8)),ESPALDA=dict(bm=1,baston=(1,8),gancho=-1),INDY=dict(bm=1,baston=(3,6),gancho=-1),MELON=dict(baston=(-4,5)),MORRO=dict(baston=(-3,6)),
 COLA=dict(bm=1,baston=(2,7),gancho=-1),METODO=dict(baston=(-4,5)),RAIL=dict(baston=(-1,8)),RAIL_LADO=dict(baston=(-1,8)),RAIL_MORRO=dict(baston=(-1,7)),RAIL_COLA=dict(bm=1,baston=(1,7),gancho=-1),
 EQUI_DEL=dict(baston=(-4,5)),EQUI_TRA=dict(bm=1,baston=(3,5),gancho=-1),MANUAL=dict(baston=(-2,8)),MANUAL_MORRO=dict(baston=(-1,8)),CAE1=dict(suelto=((4,24),(10,17))),CAE2=dict(suelto=((-3,22.5),(4,24.5))),CAE3=dict(suelto=((5,20),(9,12))),CAE4=dict(suelto=((-9,S),(1,S))),
 LEVANTA1=dict(suelto=((-8,S),(2,S))),LEVANTA2=dict(mt=A((6,4.5)),baston=(0,-8),ct=1),FESTEJA1=dict(baston=(-1,6)),FESTEJA2=dict(baston=(2,6)),QUIETO1=dict(bm=1,md=(4.5,-5),baston=(1,-8),gancho=-1),QUIETO2=dict(md=(-1.2,-6.5),mt=(1.4,-6.5),baston=(0,-7)),
 PARED_SUBE=dict(baston=(-3,-6)),PARED_BAJA=dict(baston=(-4,5)),
 ESPECIAL1=dict(pel=(1,5),inc=-40,md=(5,2),mt=(-4,-2),pd=(5,1),pt=(0,0),rt=1,baston=(-3,5)),
 ESPECIAL4=dict(pel=(0,5.4),inc=-8,md=(6,7),mt=(-6,7),cab='R',baston=(-1,5)))

# tumbado boca arriba: el cuerpo a partir de la cabeza (que es la de siempre, girada); la ultima fila es el suelo
TUMBADO={
'CHISPA':  [".......gggg......",
            "......gggggg.....",
            "..###gggxxggg....",
            ".####ggx..xgg..##",
            ".##x#xgx..xgggx##",
            "##xx#####xxggggx##",
            "#########ggggggx##",
            ".########ggggggx##"],
'TOCHO':   [".....####.......",
            "...########.....",
            "..#####x####....",
            ".#####x######...",
            ".#####x#######..",
            "#x####x######x##",
            "##x###x######x##",
            "###xx#######xx##",
            "############x###",
            ".#########xx####"],
'NIEBLA':  [".........###......",
            "........#####.....",
            "..gg...###x###....",
            ".gggg..##x.x##.##.",
            "gggggggg#x..##x##.",
            "gggxgggg#######x##",
            "#ggxgggg#######x##",
            "##gggggg#######x##"],
'PACO':    [".......####......",
            ".......#####.....",
            "..###.##xx###....",
            ".#####g...x##.##.",
            ".##x##gx..x##x##.",
            "##xxgggg######x##",
            "####gggg######x##",
            ".###gggg######x##"]}
def tumba(L,quien,p):
    f=gira(CAB[quien]['R'][0],1); L.sello(f,0,len(f)-1,-13,S); q=TUMBADO[quien]; x=-13+len(f[0])
    L.sello([r.replace('g','#') for r in q],0,len(q)-1,x,S); m=np.zeros((CH,CW),bool)
    for j,r in enumerate(q):
        for i,c in enumerate(r): m[CY-S-len(q)+j,CX+x+i]=c=='g'
    gris(L,m)
    for x,h in p['estrellas']: L.sello([".#.","###",".#."],1,1,x,h)
    return L.c
ANCHO=21; AJUSTE={}
def cuerpo(quien,nombre):
    """-> lienzo del cuerpo. Si pasa de 21 puntos (3 octetos: el camino rapido de sprite.s), encoge manos, coleta y baston por el lado que mas sale"""
    for f in (1,.94,.88,.82,.76):                # y si no basta, estrecha tambien pies y cadera
        lo,hi=-30.,30.
        for _ in range(16):
            c=figura(quien,nombre,lo,hi,f); k=np.nonzero(c.any(0))[0]; a,b=int(k[0])-CX,int(k[-1])-CX
            AJUSTE[quien,nombre]=(f,b-a+1)
            if b-a<ANCHO or (quien,nombre) in DIBUJOS or 'tumbado' in P[nombre]: return c
            m=max(-1.5,min(1.5,P[nombre]['pel'][0]))*.6
            if b-m>=m-a: hi=min(hi,b)-1
            else: lo=max(lo,a)+1
    return c
def figura(quien,nombre,lo,hi,fx=1):
    if (quien,nombre) in DIBUJOS:
        F,ax,h=DIBUJOS[quien,nombre]; L=Lienzo(); L.sello([f.replace('g','#') for f in F],ax,len(F)-1,0,h); m=np.zeros((CH,CW),bool)
        for j,f in enumerate(F):
            for i,c in enumerate(f): m[CY-h-len(F)+j,CX-ax+i]=c=='g'
        gris(L,m); return L.c
    p=P[nombre]; p={**p,**p.get(quien,{})}; t=TALLE[quien]
    if fx<1:
        for k in ('pel','pd','pt','md','mt'):
            if k[0]=='p' or isinstance(p[k],A): p[k]=type(p[k])((p[k][0]*fx,*p[k][1:]))
        p['inc']*=fx
    L=Lienzo(); HU=[]; kl=(t['mu']+t['pi'])/11; ks=(t['br']+t['an'])/8.6
    if 'tumbado' in p: return tumba(L,quien,p)
    an=p.get('an',1); r=math.radians(p['inc']); up=(math.sin(r),math.cos(r)); de=(up[1],-up[0])
    pel=(p['pel'][0],p['pel'][1]*kl if p['pel'][1]>3 else p['pel'][1]); W=lambda o,u,v:(o[0]+up[0]*u+de[0]*v,o[1]+up[1]*u+de[1]*v)
    tl=t['tr']*p.get('corto',1); hom=W(pel,tl,0); HD,HT=W(hom,-.6,t['ho']*an),W(hom,-.6,-t['ho']*an); CD,CT=W(pel,0,t['ca']*an),W(pel,0,-t['ca']*an)
    def pierna(c,f,lado):
        g=math.radians(f[2] if len(f)>2 else 0); tob=(f[0]-math.sin(g)*1.6-.6*math.cos(g),f[1]+1.6*math.cos(g)-.6*math.sin(g)); k=lado if isinstance(lado,tuple) else codo(c,tob,t['mu'],t['pi'],lado)
        HU.append((c,k,tob)); ml=hueso(c,k,*t['rmu'])|hueso(k,tob,*t['rpi']); L.capa(ml); 'p' in t['gris'] and gris(L,ml)
        L.capa(zapato(f[0],f[1],f[2] if len(f)>2 else 0,t['pie']))
        return k
    def brazo(h,m,lado):
        m=m if isinstance(m,A) else (h[0]+m[0]*ks,h[1]+m[1]*ks); m=(min(hi-t['man'],max(lo+t['man'],m[0])),m[1]); k=codo(h,m,t['br'],t['an'],lado)
        mb=hueso(h,k,*t['rbr'])|hueso(k,m,t['rbr'][1]); mm=bola(m,t['man']); HU.append((h,k,m)); L.capa(mb|mm,funde=(*h,3.1)); 'b' in t['gris'] and gris(L,mb&~mm); return m
    cu=W(hom,1.6,.3); q=t.get('cu',(0,0)); cu=(cu[0]+p['dc'][0]+q[0],cu[1]+p['dc'][1]+q[1])
    R=RASGOS[quien]; e=dict(L=L,W=W,pel=pel,hom=hom,cu=cu,p=p,t=t,nombre=nombre,huesos=HU,lim=lambda q:(min(hi,max(lo,q[0])),q[1]))
    R.get('detras',lambda e:0)(e)
    M=[None,None]
    if p.get('tras')=='d': M[1]=brazo(HD,p['md'],p['cd'])
    pierna(CT,p['pt'],p['rt']); pierna(CD,p['pd'],p['rd'])
    if quien=='TOCHO': tr=hueso(W(pel,1.2,.4),W(hom,-1.2,0),t['talle'],t['pecho'])|hueso(pel,W(pel,2,0),t['cadera'],t['talle'])
    else: tr=hueso(W(pel,0,0),W(pel,t['tr']*.45,0),t['cadera'],t['talle'])|hueso(W(pel,t['tr']*.45,0),W(hom,-t['pecho']*.55,0),t['talle'],t['pecho'])|hueso(W(hom,-1.2,-t['ho']*an*.8),W(hom,-1.2,t['ho']*an*.8),1.3)
    L.capa(tr); 't' in t['gris'] and gris(L,tr); R.get('ropa',lambda e:0)(e)
    f,ax,ay=CAB[quien][p['cab']]; g=p['gc']
    if g:
        q=np.zeros((len(f),len(f[0])),int); q[ay,ax]=1; f=gira(f,g); ay,ax=[int(v[0]) for v in np.nonzero(np.rot90(q,g))]
    L.sello(f,ax,ay,*cu); [L.punto(cu[0]+i,cu[1]-1,2) for i in ((-1,0,1) if quien=='TOCHO' else (-1,0))] if g==0 else 0
    M[0]=brazo(HT,p['mt'],p['ct']); M[1]=M[1] or brazo(HD,p['md'],p['cd']); e['manos']=M
    R.get('delante',lambda e:0)(e)
    for x,h in p.get('estrellas',()): L.sello([".#.","###",".#."],1,1,x,h)
    if 'extra' in p: p['extra'](e)
    return L.c
# ---------------------------------------------------------------- rasgos: lo que no es esqueleto
def coleta(e,vista='R'):
    if (e['p']['cab']=='B')!=(vista=='B'): return
    if vista=='B': x,h=e['cu']; e['L'].capa(hueso((x,h+1.5),(x-1,h-2),1.1,1.3)|hueso((x-1,h-2),(x-2.4,h-5),1.3,.6)); return
    c=e['cu']; q=e['p']['cola']; a=(c[0]-4,c[1]+2.5); z=e['lim']((a[0]+q[0]-.6,a[1]+q[1])); z=(z[0]+.6,z[1]); m=((a[0]+z[0])/2,(a[1]+z[1])/2+.6)
    e['L'].capa(hueso(a,m,1.0,1.4)|hueso(m,z,1.4,.6))
def baston(e):
    p=e['p']; L=e['L']
    if 'suelto' in p: a,z=p['suelto']                # el baston va por su cuenta (caidas)
    else:
        m=e['manos'][p.get('bm',0)]; b=p.get('baston',(-1.5,-8)); n=math.hypot(*b); u=(b[0]/n,b[1]/n); a=(m[0]-u[0]*2,m[1]-u[1]*2); z=(m[0]+b[0],m[1]+b[1])
    a,z=e['lim'](a),e['lim'](z); n=max(1,math.hypot(z[0]-a[0],z[1]-a[1])); u=((z[0]-a[0])/n,(z[1]-a[1])/n); k=p.get('gancho',1); g=(a[0]-u[1]*2*k,a[1]+u[0]*2*k)
    l=lineas((g[0]+u[0]*1.2,g[1]+u[1]*1.2),g,a,z); L.c[crece(l)&~l&(L.c!=2)]=1; L.c[l]=2
def marcas(e,P):
    for u,v in P: x,h=e['W'](e['pel'],u,v); e['L'].punto(x,h)
def panadero(e):
    k=e['p']['cab']; L=e['L']; W=e['W']; o=e['pel']
    if k!='B' and 'liso' not in e['p']: marcas(e,((6.6,.2),(6.6,2.4),(4.8,.2),(4.8,2.4)) if k=='R' else ((6.6,-1),(6.6,1),(4.8,-1),(4.8,1)))
    L.negro(lineas(W(o,2.6,-5),W(o,2.2,0),W(o,2.6,5)))
def abuelo(e):
    if e['p']['cab']!='B':
        for u in (3,4,5,6): x,h=e['W'](e['pel'],u,.8); e['L'].punto(x,h,2)
RASGOS={'CHISPA':dict(detras=coleta,delante=lambda e:coleta(e,'B')),'TOCHO':dict(ropa=panadero),'NIEBLA':{},'PACO':dict(ropa=abuelo,delante=baston)}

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
    w=(x1-x0+7)//7; c=c[y0:f[-1]+1,x0:x0+w*7]; o=bytearray([w,len(c),CX-x0,fila0-y0]); p=1<<np.arange(7)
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
    assert len(POSES)<=128 and len(o)<=10240,f'{quien}: {len(o)} octetos'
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

# ---------------------------------------------------------------- retratos de 42x48 para elegir patinador
RW,RH=42,48
_B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64+1/128
class Retrato:
    """Lienzo de 42x48 (x a la derecha, y hacia abajo): 0 negro, 1 blanco. Las luces se traman con Bayer"""
    def __init__(s): s.c=np.zeros((RH,RW),np.uint8)
    def masc(s,f):
        y,x=np.mgrid[0:RH*6,0:RW*6]; return f((x+.5)/6,(y+.5)/6).reshape(RH,6,RW,6).mean((1,3))>=.5
    def elip(s,x,y,a,b,g=0):
        c,q=math.cos(math.radians(g)),math.sin(math.radians(g)); return s.masc(lambda X,Y:(((X-x)*c+(Y-y)*q)/a)**2+(((Y-y)*c-(X-x)*q)/b)**2<=1)
    def poli(s,*P):
        def f(X,Y):
            d=np.zeros_like(X,bool)
            for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):
                if y0!=y1: d^=((Y>y0)!=(Y>y1))&(X<(x1-x0)*(Y-y0)/(y1-y0)+x0)
            return d
        return s.masc(f)
    def curva(s,*P,g=1):
        """Trazo que pasa por los puntos, suavizado (Catmull-Rom), de g puntos de grueso"""
        Q=[P[0],*P,P[-1]]; L=[]
        for i in range(1,len(Q)-2):
            for k in range(12):
                t=k/12; L.append(tuple(.5*(2*Q[i][j]+(Q[i+1][j]-Q[i-1][j])*t+(2*Q[i-1][j]-5*Q[i][j]+4*Q[i+1][j]-Q[i+2][j])*t*t+(3*Q[i][j]-Q[i-1][j]-3*Q[i+1][j]+Q[i+2][j])*t**3) for j in (0,1)))
        L.append(P[-1]); m=np.zeros((RH,RW),bool)
        for x,y in L:
            x0,y0=int(math.floor(x-g/2+.5)),int(math.floor(y-g/2+.5)); m[max(0,y0):max(0,y0+g),max(0,x0):max(0,x0+g)]=True
        return m
    def pon(s,m,luz=1.0,filo=True):
        """luz: 0..1 o funcion (x,y)->0..1"""
        if filo: q=np.pad(m,1); q[1:]|=q[:-1].copy(); q[:-1]|=q[1:].copy(); q[:,1:]|=q[:,:-1].copy(); q[:,:-1]|=q[:,1:].copy(); s.c[q[1:-1,1:-1]&~m]=0
        y,x=np.mgrid[0:RH,0:RW]; l=luz(x,y) if callable(luz) else luz; s.c[m]=(l>_B8[y%8,x%8])[m] if callable(luz) or 0<luz<1 else int(luz)
    def tinta(s,m,c=0): s.c[m]=c
    def dib(s,x,y,*F):
        for j,f in enumerate(F):
            for i,q in enumerate(f):
                if q!='.' and 0<=y+j<RH and 0<=x+i<RW: s.c[y+j,x+i]=q=='#'
    def octetos(s): return bytes(((s.c.reshape(RH,RW//7,7)*(1<<np.arange(7))).sum(2)).astype(np.uint8).ravel().tolist())
def sombra(x0,y0,dx,dy,k,base=1.15):
    """Luz que se apaga hacia (dx,dy) a partir de (x0,y0), a razon de k por punto"""
    return lambda x,y:np.clip(base-np.maximum(0,(x-x0)*dx+(y-y0)*dy)*k,0,1)
def r_chispa():
    R=Retrato(); C=R.curva
    for x,y in ((36,3),(1,3)): R.dib(x,y,"..##","..#.",".##.",".###","..#.",".#..",".#..","#...")
    R.pon(R.poli((10,17),(4,18),(0,25),(1,34),(6,42),(6,34),(8,29),(13,25)),1); R.tinta(C((9,20),(5,24),(4,30),(5,36))|C((10,23),(8,27)))
    R.pon(R.poli((16,33),(26,33),(27,42),(15,42)),sombra(19,34,0,1,.10,.9))                             # cuello
    R.pon(R.poli((2,48),(5,42),(15,38),(21,43),(28,38),(38,42),(41,48)),1); R.pon(R.poli((9,40),(14,38),(16,48),(9,48)),.5); R.pon(R.poli((29,38),(34,40),(34,48),(27,48)),.5)
    R.pon(R.poli((10,17),(34,17),(34,27),(31,32),(26,37),(22,38),(17,36),(12,31),(10,25)),sombra(28,27,.9,.35,.12))   # cara
    R.pon(R.masc(lambda x,y:(((x-21)/13.5)**2+((y-16)/14)**2<=1)&(y<16)),sombra(24,8,.95,.3,.10)); R.pon(R.poli((6,15),(33,15),(40,17),(40,19),(7,18)),1)    # casco
    R.tinta(C((15,4),(13,9),(13,14))|C((26,3),(28,8),(28,14))); R.dib(18,5,"...xx","..xx.",".xx..","xxxxx","..xx.",".xx..","xx...","x....")
    R.tinta(C((12,19),(13,27),(18,35)))                                                                 # barboquejo
    R.dib(17,22,".xxx","x..."); R.dib(26,22,"xxx.","...x"); R.dib(18,24,".xx.","x##x","xx#x","xxxx",".xx."); R.dib(26,24,".xx.","x##x","xx#x","xxxx",".xx.")
    R.dib(23,28,".x","xx"); R.dib(18,31,"x........x","x########x",".xx####xx.","...xxxx..."); R.dib(14,28,"x..",".x."); R.dib(30,29,".x","x.")
    return R
def r_tocho():
    R=Retrato(); C=R.curva
    R.pon(R.poli((0,48),(0,40),(6,36),(36,36),(41,40),(42,48)),1); R.tinta(C((17,40),(17,47))|C((25,40),(25,47)))
    for x in (12,29):
        for y in (41,45): R.dib(x,y,"xx","xx")
    R.pon(R.poli((8,35),(34,35),(31,40),(21,42),(11,40)),.5)                                                 # panuelo
    R.pon(R.elip(5.5,26,2.6,3.6)|R.elip(36.5,26,2.6,3.6),1); R.pon(R.elip(21,28,15,11.5)|R.poli((8,16),(34,16),(35,28),(7,28)),sombra(28,26,.9,.45,.10))       # cara y orejas
    R.pon(R.elip(12,7.5,9.5,6.5)|R.elip(21,5.5,9,5.5)|R.elip(31,7.5,9.5,6.5)|R.poli((8,8),(34,8),(33,14),(9,14)),sombra(29,8,.95,.4,.09)); R.pon(R.poli((8,13),(34,13),(34,18),(8,18)),1)
    R.tinta(C((13,12),(12,8))|C((18,12),(18,7))|C((24,12),(24,7))|C((29,12),(30,8)))
    R.dib(12,21,".xxxx","x....");R.dib(25,21,"xxxx.","....x"); R.dib(14,23,"xx","xx","xx"); R.dib(26,23,"xx","xx","xx")
    R.pon(R.elip(21,27.5,4.2,3),1); R.dib(18,27,"x"); R.dib(11,30,"x................x",".x..............x.","..xx..........xx..","....xxxxxxxxxx....")
    R.dib(13,37,"xx............xx","..xxx......xxx..",".....xxxxxx.....") ; R.dib(9,27,"x.x",".x."); R.dib(31,27,"x.x",".x.")
    return R
def r_niebla():
    R=Retrato(); C=R.curva
    R.pon(R.poli((1,48),(3,40),(12,34),(30,34),(39,40),(41,48)),.5)
    R.pon(R.poli((17,0),(24,3),(32,10),(36,20),(36,30),(32,38),(22,42),(12,39),(6,31),(5,20),(8,10),(13,4)),sombra(20,14,.9,.35,.045,1.1))      # capucha
    R.pon(R.poli((21,10),(28,14),(32,21),(32,29),(28,35),(21,38),(15,34),(12,27),(13,19),(16,13)),0)
    R.tinta(C((20,3),(12,9),(9,18),(9,28),(13,35))); R.tinta(C((14,38),(16,46))|C((15,38),(17,46))|C((29,38),(27,44))|C((30,38),(28,44)),1); R.dib(15,46,"###"); R.dib(26,44,"###")
    for y,x0,x1 in ((44,0,9),(46,3,16),(42,33,42),(45,30,42),(47,20,34),(24,0,3),(26,38,42)): R.c[y,x0:x1]=1
    return R
def r_paco():
    R=Retrato(); C=R.curva
    R.pon(R.poli((3,48),(6,41),(15,37),(28,37),(37,41),(40,48)),.5); R.pon(R.poli((14,37),(28,37),(24,48),(18,48)),1); R.tinta(C((21,41),(21,47)))
    R.pon(R.elip(8,24,3,4.2),1); R.tinta(C((8,22),(7,24),(8,26)))
    R.pon(R.poli((9,14),(33,14),(34,24),(33,32),(28,39),(21,40),(14,37),(10,30)),sombra(27,27,.9,.45,.10))      # cara
    R.pon(R.poli((2,13),(5,7),(13,3),(24,2),(35,5),(41,11),(38,15),(24,16),(9,17),(3,16)),sombra(28,8,.8,.5,.09)); R.pon(R.poli((20,0),(23,0),(23,3),(20,3)),1); R.tinta(C((9,14),(22,13),(35,12)))
    R.pon(R.poli((12,19),(19,18),(19,21),(12,22)),1); R.pon(R.poli((24,18),(31,19),(31,22),(24,21)),1)       # cejas
    R.dib(14,24,"xxxxx",".xxx."); R.dib(25,24,"xxxxx",".xxx."); R.dib(11,25,"x","."); R.dib(12,27,"x",".x")
    R.pon(R.poli((21,21),(24,22),(26,29),(23,31),(19,30)),1)                                            # nariz
    R.pon(R.poli((22,30),(29,31),(35,36),(30,37),(22,34),(14,37),(9,35),(15,31)),1); R.tinta(C((14,33),(12,35))|C((18,32),(17,34))|C((27,32),(28,34))|C((31,34),(32,35))); R.dib(18,37,"xxxxxxx")
    return R
RETRATISTAS={'CHISPA':r_chispa,'TOCHO':r_tocho,'NIEBLA':r_niebla,'PACO':r_paco}
def retrato(quien): return RETRATISTAS[quien]().c     # matriz 48x42 de 0 y 1
RETRATOS={q:f().octetos() for q,f in RETRATISTAS.items()}         # 288 octetos: 48 filas de 6, bit 0 a la izquierda (listos para la pantalla)
if __name__=='__main__':
    for q in CLAVES:
        T={n:dibujo(q,n) for n in POSES}; print(q,len(paquete(q)),'octetos; encogidos:',' '.join(f'{n}{a[0]}' for (k,n),a in AJUSTE.items() if k==q and a[0]<1),'| de mas de 3 octetos de ancho:',' '.join(f'{n}({d[0]}x{d[1]})' for n,d in T.items() if d[0]>3),'| mas de 30 filas:',' '.join(f'{n}({d[1]})' for n,d in T.items() if d[1]>30))
