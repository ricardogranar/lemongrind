#!/usr/bin/env python3
"""Dibujos de pantalla completa y paquete de los menus. paquetes() lo llama tools/recursos.py.
Suelto deja laminas: tools/portada.py carpeta
  PORTADA  8 KB en $2000: el logotipo, la luna y la ria de Pontevedra de noche. Las filas 144-191 quedan negras para los menus.
  FINAL    8 KB en $2000: los cuatro en el escenario de las fiestas de la Peregrina.
  MENUS    programa de los menus en $9800 (build/menuc.bin), textos en $A800 y, en la auxiliar $2000, retratos y postales (se pierden al cargar un parque)"""
import sys,os,math,importlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'niveles')]
import fuente
from textos import *
W,H=280,192
X,Y=np.meshgrid(np.arange(W),np.arange(H))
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
def engorda(m,n=1,diag=True):
    for k in range(n):
        q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]
        if diag and k&1: q[1:,1:]|=m[:-1,:-1]; q[:-1,:-1]|=m[1:,1:]; q[1:,:-1]|=m[:-1,1:]; q[:-1,1:]|=m[1:,:-1]
        m=q
    return m
def mueve(m,dx,dy):
    q=np.zeros_like(m); q[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=m[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]; return q
def texto(c,x,y,t,v=1,e=1):
    m=np.kron(fuente.linea(t),np.ones((e,e),bool)); h,w=m.shape; z=c[y:y+h,x:x+w]; z[m[:z.shape[0],:z.shape[1]]]=v
def tinta(P,r,u=120):
    """[(puntos,color)] -> mascara con las esquinas redondeadas, como de rotulo de tinta gorda"""
    im=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(im)
    for p,v in P: d.polygon([(x*S,y*S) for x,y in p],fill=v)
    return np.array(im.filter(ImageFilter.GaussianBlur(r*S)).point(lambda v:255*(v>=u)).resize((W,H),Image.BOX))>=128
def linea(c,x0,y0,x1,y1,p='#'):
    """linea de un punto, con el dibujo p (# pinta) repetido a lo largo"""
    n=int(max(abs(x1-x0),abs(y1-y0),1))
    for i in range(n+1):
        x,y=int(round(x0+(x1-x0)*i/n)),int(round(y0+(y1-y0)*i/n))
        if p[i%len(p)]=='#' and 0<=x<W and 0<=y<H: c[y,x]=1
def sobre(c,m,f=1): c[engorda(m,f)]=0; c[m]=1
def dentro(m): return m&mueve(m,1,0)&mueve(m,-1,0)&mueve(m,0,1)&mueve(m,0,-1)
def estrellas(c,r,n,y1):
    """n intentos: solo quedan donde no pisan nada"""
    z=engorda(c.astype(bool),4)
    for i in range(n):
        x,y=r.randint(2,W-2),r.randint(2,y1)
        if not z[y,x]: c[y,x]=1; z[y-4:y+5,max(0,x-9):x+10]=1
# ---------------------------------------------------------------- portada
# LEMON va subido en una tabla con ruedas de limon y grinda por encima de GRIND, que es el bordillo. (puntos,ancho) en cajas de 38 y 40 de alto
LEMON=[([(0,0),(13,0),(13,25),(28,23),(28,38),(0,38)],28),
 ([(0,0),(28,0),(27,10),(13,10),(13,14),(25,14),(25,23.5),(13,23.5),(13,28),(29,28),(29,38),(0,38)],29),
 ([(0,38),(0,0),(12,0),(21,14),(30,0),(42,0),(42,38),(30,38),(30,20),(21,32),(12,20),(12,38)],42),(None,36),
 ([(0,38),(0,0),(12,0),(24,18),(24,0),(36,0),(36,38),(25,38),(12,19),(12,38)],36)]
GRIND=[([(6,0),(50,0),(54,12),(16,12),(16,28),(39,28),(39,24),(27,24),(27,16),(54,16),(54,40),(6,40),(0,34),(0,6)],54),
 ([(0,0),(48,0),(53,5),(53,22),(47,26.5),(54,40),(37,40),(31,28),(15,28),(15,40),(0,40)],54),([(0,0),(16,0),(16,40),(0,40)],16),
 ([(0,0),(16,0),(38,22),(38,0),(53,0),(53,40),(38,40),(15,18),(15,40),(0,40)],53),([(0,0),(43,0),(54,11),(54,29),(43,40),(0,40)],54)]
def coloca(P,x,y,k): return [(x+a,y+b*k) for a,b in P]
def relieve(c,m,n):
    """letras blancas con n puntos de canto en gris"""
    s=m.copy()
    for k in range(1,n+1): s|=mueve(m,k,k)
    c[engorda(s,3)]=0; c[s&~engorda(m)&((X+Y)%2==0)]=1; c[m]=1
def rodaja(c,cx,cy,R,n,g,cor,hue,sep):
    """rodaja de limon: corteza de cor puntos, hue de aire y n gajos separados sep"""
    c[masc(lambda q:q.e(cx,cy,R))]=1; c[masc(lambda q:q.e(cx,cy,R-cor))]=0; P=[]; w=math.pi/n; re=R-cor-hue
    for i in range(n):
        m=math.radians(g)+w*(2*i+1); pt=lambda r,o:(cx+math.cos(m)*r-math.sin(m)*o,cy+math.sin(m)*r+math.cos(m)*o); q=[pt(sep/2/math.sin(w)+.6,0)]
        for k in range(-8,9): a=re*math.cos(w*k/8); o=a*math.tan(w)-sep/2/math.cos(w); q.append(pt(a,max(-o,min(o,re*math.sin(w*k/8)))))
        P.append((q,255))
    c[tinta(P,.55,118)]=1
def patinador(q,x,y,k):
    """silueta propia: grindando agachado, un brazo en alto y la gorra del reves. (x,y) = donde apoyan las ruedas, bajo el ombligo"""
    P=lambda a,b:(x+a*k,y+b*k); l=lambda g,*A:q.l(g*k,*[P(*a) for a in A])
    l(1.9,(-17.6,-8.6),(-14,-5.4),(14.5,-5.4),(18.6,-9.2))                                        # tabla, ejes y ruedas
    for a in (-9.8,9.8): q.p(P(a-1.8,-5),P(a+1.8,-5),P(a+.8,-2),P(a-.8,-2)); q.e(*P(a,-2.1),2.3*k)
    l(4.6,(-5,-15),(-12.5,-14.5),(-9,-9)); l(4.6,(-4,-15.5),(7,-19),(8.4,-9)); l(3,(-11.6,-7.8),(-6,-7.6)); l(3,(6.6,-7.6),(12.4,-7.8))   # piernas y pies
    q.p(P(-8.5,-14),P(-.5,-13),P(6.5,-25.5),P(4,-28.5),P(-1,-28),P(-5.5,-22))                     # tronco y brazos
    l(2.6,(0,-26.6),(-8,-28.4),(-12.6,-36.4)); l(2.6,(5,-26),(13,-24),(19.5,-28.5))
    l(3,(4,-27),(5.5,-31)); q.e(*P(7,-33.8),3.9*k,4.3*k); q.p(P(9.5,-35.6),P(12.8,-33.1),P(11.2,-32),P(11.2,-29.6),P(7,-29.4))          # cuello, cara
    q.e(*P(6.6,-35.8),4.5*k,3.7*k); q.p(P(3.5,-35.8),P(4,-33.2),P(-3.6,-31.6),P(-3.9,-33.2))      # gorra, con la visera por detras
YG,HOR=48,133                                                                                 # canto de GRIND; orilla
def logotipo(c):
    luna=masc(lambda q:q.e(239,27.5,25.4)); c[engorda(luna,3)]=0; c[luna]=1                            # la luna asoma por detras de la D
    P=[]; x=4
    for q,w in GRIND: P.append((coloca(q,x,YG,.95),255)); x+=w+6
    bx,by=x-60+27.5,YG+19; g=lambda u,v:(bx+u*.853+v*.523,by-u*.523+v*.853); hy=YG+9.5            # el ojo de la D es un grano de cafe
    grano=masc(lambda q:q.p(*[g(math.cos(t)*13.5,math.sin(t)*8.6) for t in np.linspace(0,6.28,40)])); raja=masc(lambda q:q.l(1.9,*[g(u,2.8*math.sin(u*.242)) for u in np.linspace(-14,14,24)]))
    m=tinta(P,.8,128)&~grano&~tinta([([(79,hy),(100,hy),(103,hy+3),(103,hy+5.5),(100,hy+7.6),(79,hy+7.6)],255)],.6,128)
    relieve(c,m,4); c[raja&grano]=1; luna&=(Y<YG)&(X<248)|(c>0); c[luna]=1
    c[(Y==YG+5)&m]=0                                                                             # canto del bordillo, con sus mellas
    for a in (15,72,96,131,160,214,221,258): c[YG+5,a:a+2]|=m[YG+5,a:a+2]
    L=[]; x=11
    for q,w in LEMON:
        if q: L.append((coloca(q,x,2,.84),255))
        else: ox=x+18
        x+=w+4
    x-=4; m=tinta(L,1.5,128); relieve(c,m|masc(lambda q:q.e(ox,18.3,17.6)),3); rodaja(c,ox,18.3,17.6,8,0,2.4,1.7,1.8); c[17:20,ox]=1; c[18,ox-1:ox+2]=1
    c[(Y>20)&(Y%3==2)&((X+(Y-2))%6==0)&dentro(m)]=0                                               # poros de la corteza
    y=38.4; R=(33,x-20)                                                                            # la tabla
    sobre(c,masc(lambda q:(q.l(3.2,(3,y-5.6),(10,y),(x+1,y),(x+9,y-5.6)),[q.p((a-6,y),(a+6,y),(a+2.6,YG),(a-2.6,YG)) for a in R])),2)
    for a in R: c[engorda(masc(lambda q:q.e(a,YG-.5,6.6)))]=0; rodaja(c,a,YG-.5,6.6,6,30,1.3,1.1,1.3)
    p=masc(lambda q:patinador(q,236,YG+1.2,1.06)); z=luna|(c>0)&(Y>=YG); c[engorda(p)&~z]=0; c[p]=~z[p]
    for q in ((24,46,6,46,'###..####.##...#'),(23,44,9,41,'.###..###.#'),(22,42,14,42,'..##.#'),(220,46,202,46,'###..####.##...#'),(213,43,206,40,'##..##.#')): linea(c,*q)   # chispas
def sello(c,F,x,y):
    """dibujo a mano (# blanco, x negro, . nada) con su esquina en (x,y)"""
    for j,f in enumerate(F):
        for i,v in enumerate(f):
            if v!='.': c[y+j,x+i]=v=='#'
def tirantes(c,x,y):
    """Ponte dos Tirantes: un solo mastil en la orilla de la ciudad, echado 15 grados hacia tierra; abanico largo al rio, sin pilas, y otro corto y cerrado que muere en
    los macizos. (x,y) = pie del mastil en el tablero"""
    q=y-30; e=lambda v:x-(y-v)*.27                                                                # eje del mastil en la fila v
    for k in range(8): linea(c,e(q+1+k*2.2),q+1+k*2.2,x+57-k*6.3,y)
    for k in range(5): linea(c,e(q+2+k*4),q+2+k*4,x-27+k*2,y-1)
    m=masc(lambda p:p.p((e(q)-1,q),(e(q)+1,q),(x+2.6,y),(x+3.4,HOR),(x-5.4,HOR),(x-3,y-3))); sobre(c,m)
    c[y-1:HOR,0:x+62]&=m[y-1:HOR,0:x+62]; c[y:y+2,0:x+63]=1; c[y+2:HOR,x+60:x+63]=1; c[m]=1
    c[masc(lambda p:p.p((x-29,y),(x-27.6,y-4),(x-17.5,y-2),(x-16,y)))]=1                                # macizos de anclaje
    c[(Y>y+2)&(Y<HOR)&(X<x-6)&((X+(Y//2)*3)%6==0)&(Y%2==1)]=1                                            # muelle de sillares
PEREGRINA=[".....#.........#.....","....###.......###....","...#####.....#####...","...#x#x#.....#x#x#...","..#######...#######..","...##x##..#..##x##...",
 "..#x###x#.#.##xxx##..","..#x###x#.#.##xxx##..","..#x###x#.#.##xxx##..","..##xxx##.#.##xxx##..","..#####xxx#xxx#####..","..#xxxx#######xxxx#..",
 "..x####xxxxxxx####x..","###xxxx#######xxxx###","..x###############x..","..###xx##xxx##xx###..","..x##xx##x#x##xx##x..","..###xx##x#x##xx###..",
 "..x##xx##x#x##xx##x..","..#################..","..#####xxxxxxx#####..","###xxxx#######xxxx###","..x###############x..","..#######xxx#######..",
 "..x##xx##xxx##xx##x..","..###xx##xxx##xx###..","..x##xx##xxx##xx##x..","..###xx#######xx###..","..x###############x..","..#######xxx#######..",
 "..x##xx#xx#xx#xx##x..","..###xx#xxxxx#xx###..","..x##xx#xxxxx#xx##x..","..######xxxxx######..","..x#####xxxxx#####x..","..######xxxxx######.."]                                       # una fila = una fila: torres, cornisa curva, tres hornacinas, cornisa curva y puerta
def peregrina(c,x,y):
    """la Peregrina de lejos. (x,y) = centro de la base"""
    sello(c,PEREGRINA,x-10,y-len(PEREGRINA))
def tambo(c,x0,x1,h):
    """Tambo: una loma arbolada y tendida, con el lomo cargado a la izquierda, y separado en esa punta el faro sobre su lengua de roca"""
    n=x1-x0; f=lambda u:h*(math.sin(math.pi*u**.74)**.8)
    m=masc(lambda q:(q.p((x0,HOR+1),*[(x0+n*i/40,HOR-f(min(.9999,i/40))) for i in range(41)],(x1,HOR+1)),
      [q.e(x0+n*u,HOR-f(u)+1.2,a,a*.8) for u,a in ((.07,2.4),(.15,2.8),(.25,3.4),(.36,3.2),(.47,3.4),(.58,3),(.69,3),(.79,2.6),(.89,2.2))]))
    c[engorda(m,2)]=0; c[m&~(mueve(m,0,1)&mueve(m,1,0)&mueve(m,-1,0))]=1
    for u,v,a in ((.17,.42,2.6),(.31,.64,3),(.41,.3,2.8),(.52,.66,2.8),(.62,.36,2.8),(.76,.5,2.4)):
        x,y=x0+n*u,HOR-f(u)*v; g=masc(lambda q:q.e(x,y,a,a*.8)); c[g&~mueve(g,0,1)&(Y<=y-a*.3)]=1
    x=x0-7; m=masc(lambda q:(q.p((x-4,HOR+1),(x-2.4,HOR-2),(x+5,HOR-2.4),(x+9,HOR+1)),q.p((x-1,HOR-1),(x-1,HOR-4),(x+3,HOR-4),(x+3,HOR-1)),q.p((x-.4,HOR-3),(x+.1,HOR-11),(x+1.9,HOR-11),(x+2.4,HOR-3)))); m[HOR-12,x-1:x+3]=1; m[HOR-15:HOR-13,x:x+2]=1; sobre(c,m)
def pilauve(c,x0,x1,x,y):
    """el puente de la autopista: tablero que engorda sobre la pila en V del medio de la ria. x = eje de la pila"""
    m=masc(lambda q:(q.p((x0,y),(x1,y),(x1,y+2),(x+20,y+2),(x+10,y+4),(x-10,y+4),(x-20,y+2),(x0,y+2)),[q.p((x+s*11,y+2),(x+s*6.6,y+2),(x+s*.2,HOR),(x+s*3.6,HOR)) for s in (-1,1)])); c[y-1:HOR,x0:x1]=0; c[m]=1
    for a in range(x-16,x1,16): c[y-5:y,a]=1; c[y-5,a+1]=1
def grua(c,x,y,k=1.0):
    """grua portico de contenedores, como las del muelle de Marin: patas, brazo de atras y la pluma recogida casi de pie. (x,y) = pata de delante"""
    z=np.zeros_like(c); f=lambda v:int(round(v*k)); ln=lambda a,h,d,e:linea(z,x+f(a),y-f(h),x+f(d),y-f(e))
    for a in (0,f(10)): z[y-f(17):y+1,x+a:x+a+2]=1
    z[y-f(7),x:x+f(10)]=1; z[y-f(18):y-f(18)+2,x-f(2):x+f(22)]=1; z[y-f(15):y-f(12),x-f(4)+1:x]=1; z[y-f(22):y-f(18),x+f(10):x+f(16)]=1    # viga, cabina y caseta
    for a in (0,1): ln(-1+a/k,18,-6+a/k,39); ln(a/k,18,1+a/k,30)
    ln(1,30,-5,38); ln(2,30,21,19); ln(-1,26,-3,27); sobre(c,z>0)
def casa(c,x,y,w,v):
    """casita blanca con las ventanas en v; (x,y) = su esquina de abajo a la izquierda"""
    c[y-9:y,x-1:x+w+1]=0; c[y-5:y,x:x+w]=1
    for k in range(3): c[y-7-k,x+k+(k>0):x+w-k-(k>0)]=1
    for a in v: c[y-3:y-1,x+a]=0
def ria(c,r):
    """de Pontevedra (el puente y la Peregrina) a Marin (el pueblo y su puerto), con Tambo y el puente de la autopista en medio"""
    pilauve(c,150,202,182,HOR-13); tambo(c,130,173,14)
    for q in ((209,HOR-16,8,(2,5)),(218,HOR-17,7,(2,4)),(204,HOR-8,8,(2,5)),(214,HOR-8,8,(2,5)),(224,HOR-9,7,(2,4)),(200,HOR,7,(2,4)),(209,HOR,9,(2,4,6)),(220,HOR,8,(2,5))): casa(c,*q)
    grua(c,235,HOR-1,.8); grua(c,257,HOR-1); tirantes(c,31,HOR-6); peregrina(c,105,HOR)
    c[HOR:144]=0; c[HOR]=1
    for y in range(HOR+2,144,2):                                                              # el agua, y la luna en ella
        k=y-HOR; w=3+k*1.1
        for x in range(r.randint(-20,20),W,56): x+=r.randint(0,44); c[y,max(0,x):x+r.randint(2,5+k)]=1
        c[y,int(240-w+r.randint(-2,3)):int(240+w+r.randint(-2,3))]=1
def portada():
    c=np.zeros((H,W),np.uint8); r=np.random.RandomState(20)
    ria(c,r); logotipo(c); estrellas(c,r,90,112); c[144:]=0; return c
def octetos(c): h,w=c.shape; return (c.reshape(h,w//7,7).astype(np.uint8)*(1<<np.arange(7))).sum(2).astype(np.uint8)
def hgr(c):
    o=bytearray(8192); b=octetos(c)
    for y in range(H): a=(y&7)*1024+(y//8&7)*128+y//64*40; o[a:a+40]=b[y].tobytes()
    return bytes(o)
def lamina(c,f,e=3): Image.fromarray((c*255).astype(np.uint8)).resize((c.shape[1]*e,c.shape[0]*e),0).save(f)
# ---------------------------------------------------------------- retratos (84x96) y postales (140x80)
def suaviza2(a):
    """ampliacion x2 con las diagonales limpias (regla de vecinos)"""
    p=np.pad(a,1,mode='edge'); A,B,C,D,P=p[:-2,1:-1],p[1:-1,2:],p[1:-1,:-2],p[2:,1:-1],a; h,w=a.shape; o=np.zeros((2*h,2*w),a.dtype)
    o[0::2,0::2]=np.where((C==A)&(C!=D)&(A!=B),A,P); o[0::2,1::2]=np.where((A==B)&(A!=C)&(B!=D),B,P)
    o[1::2,0::2]=np.where((D==C)&(D!=B)&(C!=A),C,P); o[1::2,1::2]=np.where((B==D)&(B!=A)&(D!=C),D,P); return o
def retratos():
    import patinadores as pa; return [pa.retrato(q) for q in pa.CLAVES]
# la esquina de la postal la dice cada parque: FOTO=(x en puntos, y en filas de campo)
from recursos import PARQUES
def foto(mod):
    q=importlib.import_module(mod); n=q.crea(); x,y=q.FOTO
    m=n.b.copy(); v=np.zeros((144,140),np.uint8); d=n.datos(); top=np.frombuffer(d['top'],np.uint8)
    for i in range(140): X_=x+i; t=top[X_//7]; v[:t,i]=n.f[:t,70+i]; v[t:,i]=np.where(n.m[t:,X_],n.b[t:,X_],n.cielo)
    return v[y:y+80]
def postales(): return [foto(p) for p in PARQUES]
# ---------------------------------------------------------------- final
MINI=dict(L='100100100100111',O='111101101101111',C='111100100100111',A='111101111101101')             # letra de 3x5 para la espalda del chaleco
def cohete(c,cx,cy,R,n):
    for i in range(n):
        a=2*math.pi*i/n+.1; f=lambda k:(int(round(cx+math.cos(a)*k)),int(round(cy+math.sin(a)*k*.92+k*k*.006)))
        for k in np.arange(R*.3,R-2,1.0):
            x,y=f(k)
            if 0<=x<W and 0<=y<H and (k<R*.62 or int(k)%3==0): c[y,x]=1
        x,y=f(R); c[max(0,y-1):y+2,min(W-1,max(0,x))]=1; c[max(0,y),max(0,x-1):x+2]=1
BAYER=np.tile((np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16,(H//4,W//4))
def fachada(c,x,y):
    """la Peregrina iluminada: un tambor de piedra alto y estrecho, dos cornisas curvas muy voladas y dos torres esbeltas encima, con el reloj en la izquierda. (x,y) = centro de la base"""
    R=26; U=X-x; A=y-Y; el=lambda r,u=U:np.sqrt(np.clip(1-(u/r)**2,0,1)); B=lambda u0,u1,h0,h1:(U>=u0)&(U<=u1)&(A>=h0)&(A<=h1)
    H1,H2=47+5*el(30),72+6*el(30); T=(-16,16); arco=lambda u,w,h0,h1:B(u-w,u+w,h0,h1)|((U-u)**2+(A-h1)**2<=(w+.4)**2)&(A>h1)
    cu=(abs(U)<=R)&(A>=0)&(A<=H2); to=[B(t-9,t+9,72,97)&(A>=H2)|B(t-6,t+6,97,107)|masc(lambda q:q.e(x+t,y-107,5.6,6)) for t in T]
    todo=cu|to[0]|to[1]|(abs(U)<=30)&((abs(A-H1)<=2)|(abs(A-H2)<=2)); c[engorda(todo,3)]=0
    luz=np.zeros((H,W)); luz[cu]=(.2+.86*el(28))[cu]                                                # la luz de los focos cae hacia los lados del tambor
    for t,m in zip(T,to): luz[m]=(.35+.72*el(11,U-t+2))[m]
    m=cu|to[0]|to[1]; c[m&(luz>BAYER)]=1; k=lambda q:c.__setitem__(q,0); b=lambda q:c.__setitem__(q,1)
    for u in (9,20): k(cu&(abs(abs(U)-u)==2)); b(cu&(abs(abs(U)-u)<=1)&(abs(U)<R)); k(cu&(abs(U)==u)&(A%2==0)&(A>H1+3)|cu&(abs(U)==u)&(A%2==0)&(A<H1-5)&(A>5))       # pilastras estriadas
    for u,w,h0,h1 in ((0,4,0,13),(0,3,25,34),(-14.5,1.5,24,33),(14.5,1.5,24,33),(-14.5,1.5,6,13),(14.5,1.5,6,13)): k(arco(u,w,h0,h1) if h0==0 else B(u-w,u+w,h0,h1))
    b(B(-4,4,12,12)|B(0,0,12,16)|(abs(abs(U)-(A-12))<.5)&(A>=12)&(A<=15))                          # medio punto acristalado sobre la puerta
    for q in ((A>=36)&(A<=41.5-abs(U)*.8)&(abs(U)<=6),*[(A>=35)&(A<=35.4+2.6*el(4,U-s))&(abs(U-s)<4) for s in (-14.5,14.5)]): k(engorda(q)&(abs(U)<18)); b(q)   # sobre las ventanas, fronton de pico en medio y curvos a los lados
    k(arco(0,3.4,57,66)); b(B(-1,1,57,65)|B(0,0,66,67)|B(-2,2,57,59))                                # tres hornacinas: la Virgen, en la de en medio
    for u in (-14.5,14.5): k(arco(u,1.6,57,64)); b(B(u-.5,u-.5,57,63))
    for h in (H1,H2): z=abs(U)<=30; k(z&(abs(A-h)<=3.4)&(A<h)); k(z&(A-h>1.4)&(A-h<2.6)); b(z&(abs(A-h)<=1.4))
    for t in T:
        k(B(t-9,t-9,84,97)|B(t+9,t+9,84,97)); k(B(t-6,t-6,81,97)|B(t+6,t+6,81,97)); k(B(t-10,t+10,99,99)); b(B(t-10,t+10,97,98)); b(B(t-10,t-10,99,101)|B(t+10,t+10,99,101))
        for u in (-4,0,4): k(B(t+u,t+u,101,105))
        b(B(t-7,t+7,107,107)); k(B(t-7,t+7,106,106)); b(B(t-1,t+1,113,114)|B(t,t,113,120)|B(t-1,t+1,118,118))
    k(arco(16,3.4,82,90)); b(B(14,18,84,85)|B(15,17,86,88)|B(16,16,89,89))                             # campana en la derecha
    r=np.hypot(U+16,A-89); k(r<=6.4); b(r<=5.2); k(B(-16,-16,89,92)|B(-16,-14,89,89))                   # reloj en la izquierda
    for s in (-1,1): q=masc(lambda p:p.l(1.8,(x+s*13,y-80),(x+s*4.4,y-87))); k(engorda(q)); b(q)       # fronton partido, y la Fe en medio con su cruz
    q=B(-2,2,78,86)|B(-1,1,86,93)|B(0,0,94,95)|B(2,3,91,91)|B(4,4,86,96)|B(3,5,94,94); k(engorda(q)); b(q)
def agente(c,x,y):
    """uno de LA LOCAL, de espaldas y con los brazos en alto como los demas. (x,y) = nuca"""
    c[masc(lambda q:q.p((x-17,y-14),(x+17,y-14),(x+20,y+4),(x+13,y+40),(x-13,y+40),(x-20,y+4)))]=0
    sobre(c,masc(lambda q:(q.p((x-8,y+7),(x+8,y+7),(x+12,y+11),(x+11,y+40),(x-11,y+40),(x-12,y+11)),[(q.l(5,(x+s*10,y+11),(x+s*16.5,y+3),(x+s*15.5,y-9)),q.e(x+s*15.5,y-12.5,3.2)) for s in (-1,1)],q.e(x,y+1,5.4,6.8))),2)
    go=masc(lambda q:q.p((x-6.4,y-1.6),(x-6.8,y-6),(x-10.5,y-9.5),(x-7,y-12.4),(x,y-13.4),(x+7,y-12.4),(x+10.5,y-9.5),(x+6.8,y-6),(x+6.4,y-1.6)))
    c[engorda(go)]=0; c[go]=1; z=go&(Y>=y-6)&(Y<y-2); c[z]=((X//2+Y//2)%2)[z]; c[y-7,x-7:x+8]=0    # gorra de plato, con su cinta de cuadros
    c[y:y+4,x-5:x+6]&=((X+Y)%2==0)[y:y+4,x-5:x+6]; c[y+8,x-6:x+7]=0; c[y+12,x-10:x+11]=0; x-=9
    for l in 'LOCAL': c[y+14:y+19,x:x+3][np.array(list(MINI[l])).reshape(5,3)=='1']=0; x+=4
def final():
    """La Peregrina, ganada: la iglesia a un lado, tres en el podio, JAUKS en su caja y uno de LA LOCAL entre el publico. JAUKS puede medir 34 filas"""
    c=np.zeros((H,W),np.uint8); r=np.random.RandomState(8); ES,PO=124,97                         # escenario y podio
    for q in ((102,22,20,16),(204,25,23,18),(254,16,13,12),(156,14,11,12)): cohete(c,*q)
    fachada(c,36,ES)
    estrellas(c,r,70,90)
    c[ES-1:163]=0; c[ES:ES+3]=1; c[ES+3,::2]=1; c[ES+5:150]=1; c[ES+5:150,3::8]=0                  # tablas y faldon de pliegues
    for x0,x1,y,t,e in ((80,123,PO+10,'2',1),(172,215,PO+10,'3',1),(123,172,PO,'1',2)):             # podio
        c[y-1:ES,x0-1:x1+2]=0; c[y:ES-1,x0:x1+1]=1; h=y+3; z=c[h:ES-1,x0+1:x1]; z[(X+Y)[h:ES-1,x0+1:x1]%4==0]=0; a=(x0+x1+1)//2; h=y+(3 if e==1 else 5); c[h-1:h+8*e+1,a-4*e-1:a+4*e+1]=1; texto(c,a-3*e,h-(e<2),t,0,e)
    x0,x1,y=221,257,ES-14; c[y-1:ES,x0-1:x1+2]=0                                                   # con el cuarto no contaba nadie: una caja de limones
    for h in (0,5,10): c[y+h:y+h+4-h//10,x0:x1+1]=1; c[y+h+1:y+h+3-h//10,[x0+2,x1-2]]=0
    c[y:ES-1,x0+4:x0+6]=1; c[y:ES-1,x1-5:x1-3]=1; c[y+1:y+12,234:245]=1; texto(c,237,y+3,'4',0)
    g=lambda u,v:(264-v*.16+u,122.5-v+u*.16); sobre(c,masc(lambda p:(p.l(2.8,g(-3.4,1.4),g(0,6),g(0,33),g(-3.4,38)),[(p.l(2,g(0,v),g(4,v)),p.e(*g(5.4,v),2.9)) for v in (11,28)])),2)   # su tabla, de pie contra la caja
    for v in (11,28): x,y=map(int,g(5.4,v)); c[y,x]=0
    try:
        import patinadores as pa
        for q,pose,x,y in (('ODIN','FESTEJA1',101,PO+10),('GRICH','FESTEJA1',147,PO),('IAGO','FESTEJA2',194,PO+10),('JAUKS','FESTEJA1',239,ES-14)):
            d=np.array(pa.cuerpo(q,pose)); j,i=np.where(d>0); d=suaviza2(d[j.min():j.max()+1,i.min():i.max()+1]); h,w=d.shape; z=c[y-h:y+2,x-w//2-2:x-w//2+w+2]
            m=np.pad(d,((0,2),(2,2))); k=engorda(m>0,2); k[-2:]=0; z[k]=0; z[m==2]=1
    except Exception as e: print('  portada.py: final sin patinadores:',e)
    for y0,paso,k,x0 in ((141,15,.8,9),(149,20,1.15,-2)):                                         # publico a contraluz: detras, gris; delante, negro y con una tabla en alto
        G=[(x+r.randint(-2,3),y0+r.randint(-2,2),r.randint(0,4)) for x in range(x0,W+8,paso) if not 22<x<74]+[(48,149,0)]*(k>1)
        g=masc(lambda q:[(q.e(x,y,5*k,5.8*k),q.p((x-9*k,y+30),(x-8.6*k,y+10*k),(x-6*k,y+7*k),(x-2.4*k,y+6*k),(x+2.4*k,y+6*k),(x+6*k,y+7*k),(x+8.6*k,y+10*k),(x+9*k,y+30)),k>1 and (b and q.l(3,(x+8,y+11),(x+10,y+2),(x+9,y-11)),b>1 and q.l(3,(x-8,y+11),(x-10,y+2),(x-9.4,y-9)))) for x,y,b in G])
        if k>1: g|=masc(lambda q:(q.l(2.8,(40,160),(38,148),(42,137)),q.l(2.8,(56,160),(59,148),(54,136)),q.l(2.6,(26,133),(31,136),(65,133),(69.5,129)),q.l(2.4,(35,136),(35,139)),q.l(2.4,(61,134),(61,137)),q.e(35,140,2.7),q.e(61.4,138,2.7))); c[g]=0; c[155:163]=0
        else: c[engorda(g)]=0; c[g&((X+Y)%2==0)]=1
    agente(c,226,142)
    c[163:]=0
    for y,m in ((168,'MOLLABAO NO SE TOCA.'),(180,'EL AGENTE NIEGA HABER VENIDO.')): m=s(m)[:-1].decode(); texto(c,(W-7*len(m))//2,y,m)
    return c
def paquetes():
    t,S=paquete_textos(); os.makedirs('build',exist_ok=True)
    open('build/menus.inc','w').write(''.join(f'{k}=${v:04X}\n' for k,v in S.items()))
    mc=open('build/menuc.bin','rb').read() if os.path.exists('build/menuc.bin') else b'\0'
    im=b''.join(octetos(c).tobytes() for c in retratos()+postales()); assert len(im)==NPAT*1152+6*1600
    return [('PORTADA',[(0,0x2000,hgr(portada()))]),('MENUS',[(0,CODIGO,mc),(0,BASE,t),(1,RET,im)]),('FINAL',[(0,0x2000,hgr(final()))])]
if __name__=='__main__':
    D=sys.argv[1]; os.makedirs(D,exist_ok=True); lamina(portada(),D+'/portada.png'); lamina(final(),D+'/final.png')
    lamina(np.concatenate([np.pad(c,2) for c in retratos()],1),D+'/retratos.png'); q=[np.pad(c,2,constant_values=1) for c in postales()]
    lamina(np.concatenate([np.concatenate(q[:3],1),np.concatenate(q[3:],1)]),D+'/postales.png')
