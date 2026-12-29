"""Piezas de los parques 4 a 6 (azoteas, metro y verbena): un lienzo comodo sobre el mundo o el fondo, letras propias y dibujos sueltos.
En las estampas: '#' blanco, '.' negro, ' ' no se pinta."""
import math
import numpy as np
from PIL import Image,ImageDraw
from nivel import *
B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64+1/128
LET={k:v.split() for k,v in {
'A':'.##. #..# #..# #### #..# #..# #..#','B':'###. #..# #..# ###. #..# #..# ###.','C':'.##. #..# #... #... #... #..# .##.','D':'###. #..# #..# #..# #..# #..# ###.',
'E':'#### #... #... ###. #... #... ####','F':'#### #... #... ###. #... #... #...','G':'.##. #..# #... #.## #..# #..# .###','H':'#..# #..# #..# #### #..# #..# #..#',
'I':'# # # # # # #','J':'...# ...# ...# ...# #..# #..# .##.','L':'#... #... #... #... #... #... ####','M':'#...# ##.## #.#.# #.#.# #...# #...# #...#','N':'#..# ##.# ##.# #.## #.## #..# #..#',
'O':'.##. #..# #..# #..# #..# #..# .##.','P':'###. #..# #..# ###. #... #... #...','Q':'.##. #..# #..# #..# #..# #.## .###','R':'###. #..# #..# ###. #.#. #..# #..#','S':'.### #... #... .##. ...# ...# ###.',
'T':'##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..','U':'#..# #..# #..# #..# #..# #..# .##.','V':'#...# #...# #...# #...# .#.#. .#.#. ..#..','X':'#...# #...# .#.#. ..#.. .#.#. #...# #...#','Y':'#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..',
'Z':'#### ...# ..#. ..#. .#.. #... ####','1':'.# ## .# .# .# .# .#','2':'###. ...# ...# .##. #... #... ####','3':'###. ...# ...# .##. ...# ...# ###.','!':'# # # # # . #',' ':'.. .. .. .. .. .. ..'}.items()}
def ancho(t,e=1): return sum(len(LET[c][0])+1 for c in t.replace('Ó','O'))*e-e
class Lienzo:
    """Dibuja en el mundo (n) o en el fondo lejano (fondo=True)."""
    def __init__(s,n,fondo=False):
        s.b=n.f if fondo else n.b; s.m=np.ones_like(n.f,bool) if fondo else n.m; s.H,s.W=s.b.shape
    def masc(s,q,c):
        """c: 0/1, o textura (lista de cadenas que se repite, anclada al mundo)"""
        if isinstance(c,(int,np.integer)): s.b[q]=c; s.m[q]=True; return
        ys,xs=np.nonzero(q); h=len(c)
        for y,x in zip(ys,xs):
            k=c[y%h][x%len(c[0])]
            if k!=' ': s.b[y,x]=k=='#'; s.m[y,x]=True
    def _zona(s,x0,x1,f):                                   # mascara dibujada con PIL entre x0 y x1: f(pincel, x de su borde izquierdo)
        x0,x1=max(0,int(x0)-2),min(s.W,int(x1)+3); q=np.zeros((s.H,s.W),bool)
        if x1<=x0: return q
        im=Image.new('1',(x1-x0,s.H)); f(ImageDraw.Draw(im),x0); q[:,x0:x1]=np.array(im); return q
    def caja(s,x0,y0,x1,y1,c=1,b=None):
        """Rectangulo relleno, con filo de color b si se pide"""
        x0,y0,x1,y1=[int(round(v)) for v in (x0,y0,x1,y1)]
        q=np.zeros((s.H,s.W),bool); q[max(0,y0):max(0,y1+1),max(0,x0):max(0,x1+1)]=True; s.masc(q,c)
        if b is not None: s.caja(x0,y0,x1,y0,b); s.caja(x0,y1,x1,y1,b); s.caja(x0,y0,x0,y1,b); s.caja(x1,y0,x1,y1,b)
    def poli(s,p,c=1,b=None):
        xs=[q[0] for q in p]; s.masc(s._zona(min(xs),max(xs),lambda d,o:d.polygon([(x-o,y) for x,y in p],fill=1)),c)
        if b is not None: s.trazo(list(p)+[p[0]],b)
    def trazo(s,p,c=1,g=1):
        xs=[q[0] for q in p]; s.masc(s._zona(min(xs),max(xs),lambda d,o:d.line([(x-o,y) for x,y in p],fill=1,width=g)),c)
    def disco(s,x,y,r,c=1,b=None,ry=None):
        ry=ry or r; s.masc(s._zona(x-r,x+r,lambda d,o:d.ellipse((x-r-o,y-ry,x+r-o,y+ry),fill=1)),c)
        if b is not None: s.aro(x,y,r,b,ry)
    def aro(s,x,y,r,c=1,ry=None,g=1): ry=ry or r; s.masc(s._zona(x-r,x+r,lambda d,o:d.ellipse((x-r-o,y-ry,x+r-o,y+ry),outline=1,width=g)),c)
    def pon(s,x,y,filas,inv=False,esp=False):
        """Estampa con la esquina de arriba a la izquierda en (x,y)"""
        for j,f in enumerate(filas):
            for i,k in enumerate(f[::-1] if esp else f):
                if k!=' ' and 0<=y+j<s.H and 0<=x+i<s.W: s.b[y+j,x+i]=(k=='#')!=inv; s.m[y+j,x+i]=True
    def txt(s,x,y,t,c=1,e=1):
        for ch in t:
            if ch=='Ó': ch='O'; s.caja(x+2*e,y-2,x+3*e,y-1,c)                   # la tilde
            L=LET[ch]
            for j,f in enumerate(L):
                for i,k in enumerate(f):
                    if k=='#': s.caja(x+i*e,y+j*e,x+i*e+e-1,y+j*e+e-1,c)
            x+=(len(L[0])+1)*e
        return x
    def gris(s,x0,y0,x1,y1,f,q=None):
        """Tramado ordenado: f(x,y) -> claridad de 0 a 1 (o un numero); q: mascara opcional"""
        yy,xx=np.mgrid[max(0,int(y0)):min(s.H,int(y1)+1),max(0,int(x0)):min(s.W,int(x1)+1)]
        v=(f(xx,yy) if callable(f) else np.full(xx.shape,f))>B8[yy&7,xx&7]; k=np.ones(v.shape,bool) if q is None else q[yy,xx]
        s.b[yy[k],xx[k]]=v[k]; s.m[yy[k],xx[k]]=True
def terreno(n,x0,x1,filas,borde=2,luz=0,ancla=0,y=None):
    """Rellena de x0 a x1 bajo la linea del suelo (o bajo y) con una textura de 7 de ancho; `borde` filas de linea y `luz` filas lisas con otra linea
    debajo. ancla: fila en que empieza la textura."""
    w=1-n.cielo
    for x in range(int(x0),int(x1)):
        y0=int(round(n.y(x))) if y is None else y
        for r in range(max(0,y0),H):
            d=r-y0; q=r-ancla
            n.b[r,x]=w if d<borde else (n.cielo if d<borde+luz else w) if luz and d<=borde+luz else filas[q%len(filas)][x%7]=='#'
            n.m[r,x]=True
def hueco(n,a,b,ya,yb,h=8,fondo=143):
    """Hueco entre dos suelos: de (a,ya) baja a pico en h puntos, y sube igual hasta (b,yb)."""
    n.suelo(a,ya,a+h,fondo); n.suelo(a+h,fondo,b-h,fondo); n.suelo(b-h,fondo,b,yb)
def bruma(n,y0,y1):
    """Lo de abajo se deshace en el color del cielo entre las filas y0 e y1; de y1 al final, liso (asi no hay que repintarlo al hacer scroll)."""
    x=np.arange(W); xx=x%7
    for y in range(y0,H): q=((3*xx+5*y)%7+.5)/7<(y-y0+1)/(y1-y0); n.b[y,q]=n.cielo; n.m[y,q&(n.m[y]|(y>=y1))]=True
def zocalo(n,y,filas):
    """De la fila y al final, la misma textura en todo el parque: esas filas ya no hay que repintarlas"""
    for r in range(y,H): n.b[r]=[filas[(r-y)%len(filas)][x%7]=='#' for x in range(W)]; n.m[r]=True
def zona(n,nom,x,y): n.zonas.append(nom); n.obj(4,x,y,len(n.zonas)-1)
def rompible(n,x,y,filas,inv=False,alto=False):
    """Cosa que se rompe: x multiplo de 7, ancho multiplo de 7, sobre suelo llano en y. Encima no hay nada mas en esas columnas.
    alto: subida a un tejado o a un rail; tiene que estar a 35 puntos o mas del suelo, que si no se rompe de un cabezazo al pasar por debajo."""
    w=len(filas[0]); assert x%7==0 and w%7==0,(x,w)
    if alto: assert n.m[y,x:x+w].all() and not n.m[:y,x:x+w].any() and min(n.y(k) for k in range(x-7,x+w+7))-y>34,(n.nombre,x,y); n.altos.append(x)
    else: assert n.y(x)==n.y(x+w-1)==y,(x,n.y(x),n.y(x+w-1),y)
    Lienzo(n).pon(x,y-len(filas),filas,inv=inv); n.rompibles.append((x,x+w)); n.obj(2,x+w//2,y,w//7)
def revisa(n):
    """Lo que los demas modulos dan por hecho: 5 chapas, 5 rompibles, 1 gato, railes dentro de limites y, a la izquierda de cada rompible, una columna de
    suelo liso"""
    c=[sum(o[0]==t for o in n.objs) for t in (1,2,3,4)]; assert c[:3]==[5,5,1] and 4<=c[3]<=8 and 12<=len(n.railes)<=24,(c,len(n.railes))
    t=n.datos()['top']
    for x0,x1 in n.rompibles:
        if x0 in n.altos: continue
        k=x0//7-1; assert t[k]==round(n.y(x0)) and all(n.y(x)==n.y(x0) for x in range(x0-7,x1)),(n.nombre,x0,t[k])
    assert all(64<=o[2]+64<256 and 7<=o[1]<1786 for o in n.objs); return n
def coste(n,v=(0,1,2)):
    """Ciclos de `render` (ajuste medido en el emulador: 3700 + 168 por columna que cambia + 9 por fila) para cada columna de camara y avance"""
    D=n.datos(); t=np.frombuffer(D['top'],np.uint8).astype(int); b=np.frombuffer(D['bot'],np.uint8).astype(int); c=np.frombuffer(D['cid'],np.uint8); R=[]
    for d in v:
        for k in range(d,217):
            i=np.arange(40)+k; j=i-d; m=c[i]!=c[j]; R.append((int(3700+(m*(168+9*(np.maximum(b[i],b[j])-np.minimum(t[i],t[j])+1))).sum()),k,d,int(m.sum())))
    return sorted(R,reverse=True)
