"""Piezas de los parques 1 a 3 (solar, mercado y balneario): pincel, letras, materiales del suelo, decorados y objetos.
Color `c`: 0 negro, 1 blanco, 2..15 gris de Bayer (n/16) y lista de cadenas = textura que se repite, alineada al mundo.
En lo ancho, texturas de 7 puntos de periodo (columnas iguales = scroll gratis); el gris de Bayer, solo en cosas pequenas y en el fondo."""
from PIL import Image,ImageDraw
from nivel import *
_L={'A':'.#./#.#/###/#.#/#.#','B':'##./#.#/##./#.#/##.','C':'.##/#../#../#../.##','D':'##./#.#/#.#/#.#/##.','E':'###/#../##./#../###','F':'###/#../##./#../#..',
'G':'.##/#../#.#/#.#/.##','H':'#.#/#.#/###/#.#/#.#','I':'#/#/#/#/#','J':'..#/..#/..#/#.#/.#.','K':'#.#/#.#/##./#.#/#.#','L':'#../#../#../#../###','M':'#...#/##.##/#.#.#/#...#/#...#',
'N':'#..#/##.#/#.##/#..#/#..#','O':'.#./#.#/#.#/#.#/.#.','P':'##./#.#/##./#../#..','Q':'.#./#.#/#.#/.#./..#','R':'##./#.#/##./#.#/#.#','S':'.##/#../.#./..#/##.','T':'###/.#./.#./.#./.#.',
'U':'#.#/#.#/#.#/#.#/###','V':'#.#/#.#/#.#/#.#/.#.','W':'#...#/#...#/#.#.#/#.#.#/.#.#.','X':'#.#/#.#/.#./#.#/#.#','Y':'#.#/#.#/.#./.#./.#.','Z':'###/..#/.#./#../###','1':'.#/##/.#/.#/.#',
'2':'##./..#/.#./#../###','3':'##./..#/.#./..#/##.','0':'.#./#.#/#.#/#.#/.#.','5':'###/#../##./..#/##.','!':'#/#/#/./#','.':'././././#','-':'.../.../###/.../...',' ':'../../../../..'}
_L={k:v.split('/') for k,v in _L.items()}
class Pin:
    """Pincel sobre una matriz de puntos (y su mascara de pintado, si es el mundo). Coordenadas incluidas las dos puntas."""
    def __init__(s,b,m=None): s.b=b; s.m=m; s.H,s.W=b.shape
    def _p(s,q,x,y,c):                                # q: mascara; (x,y): su esquina
        h,w=q.shape; x0,y0,x1,y1=max(0,x),max(0,y),min(s.W,x+w),min(s.H,y+h)
        if x0>=x1 or y0>=y1: return
        q=q[y0-y:y1-y,x0-x:x1-x]; Y,X=np.mgrid[y0:y1,x0:x1]
        if isinstance(c,(list,tuple)): t=np.array([[k=='#' for k in f] for f in c]); v=t[Y%t.shape[0],X%t.shape[1]]
        elif c<2: v=np.full(q.shape,bool(c))
        else: v=BAYER[Y&3,X&3]<c
        s.b[y0:y1,x0:x1][q]=v[q]
        if s.m is not None: s.m[y0:y1,x0:x1]|=q
    def _d(s,P,f,g=2):
        X=[int(round(p[0])) for p in P]; Y=[int(round(p[1])) for p in P]; x,y=min(X)-g,min(Y)-g
        im=Image.new('1',(max(X)-x+g+1,max(Y)-y+g+1)); f(ImageDraw.Draw(im),[(a-x,b-y) for a,b in zip(X,Y)]); return np.array(im),x,y
    def r(s,x0,y0,x1,y1,c=1): s._p(np.ones((int(y1)-int(y0)+1,int(x1)-int(x0)+1),bool),int(x0),int(y0),c)
    def l(s,P,c=1,g=1): q,x,y=s._d(P,lambda d,Q:d.line(Q,1,g),g+1); s._p(q,x,y,c)
    def p(s,P,c=1,filo=None):
        q,x,y=s._d(P,lambda d,Q:d.polygon(Q,1,1)); s._p(q,x,y,c)
        if filo is not None: s.l(list(P)+[P[0]],filo)
    def e(s,x0,y0,x1,y1,c=1,filo=None):
        q,x,y=s._d([(x0,y0),(x1,y1)],lambda d,Q:d.ellipse(Q[0]+Q[1],1)); s._p(q,x,y,c)
        if filo is not None: q,x,y=s._d([(x0,y0),(x1,y1)],lambda d,Q:d.ellipse(Q[0]+Q[1],None,1)); s._p(q,x,y,filo)
    def a(s,x0,y0,x1,y1,a0,a1,c=1,g=1): q,x,y=s._d([(x0,y0),(x1,y1)],lambda d,Q:d.arc(Q[0]+Q[1],a0,a1,1,g)); s._p(q,x,y,c)
    def c(s,x0,y0,x1,y1,rell=0,filo=1): s.r(x0,y0,x1,y1,filo); s.r(x0+1,y0+1,x1-1,y1-1,rell)          # caja con filo
    def t(s,x,y,txt,c=1,k=1):                                                                          # letras de 5 filas, k = escala
        for ch in txt:
            if ch=='Ó': ch='O'; s.r(x+k,y-2*k,x+2*k-1,y-k-1,c)                                         # la tilde, encima de la letra
            g=np.array([[q=='#' for q in f] for f in _L[ch]]); s._p(g.repeat(k,0).repeat(k,1),x,y,c); x+=(g.shape[1]+1)*k
        return x
    def s(s,x,y,D,gira=False):                                                                         # estampa: # blanco, . negro, espacio nada
        w=max(map(len,D)); g=np.array([list(f.ljust(w)) for f in D]); g=g[:,::-1] if gira else g
        s._p(g=='#',x,y,1); s._p(g=='.',x,y,0)
    def deg(s,x0,y0,x1,y1,g0,g1):                                                                      # degradado vertical
        for y in range(y0,y1+1): g=int(round(g0+(g1-g0)*(y-y0)/max(1,y1-y0))); s.r(x0,y,x1,y,g+(g==1))
def largo(t,k=1): return sum((len(_L[c][0])+1)*k for c in t)-k
def niebla(f,y0,y1,cielo):
    """El fondo se deshace en el color del cielo entre y0 e y1: asi las cosas altas del mundo no lo cortan de golpe."""
    Y,X=np.mgrid[y0:H,0:280]; f[y0:][(BAYER[Y&3,X&3]+.5)/16<(Y-y0)/(y1-y0)]=cielo
def bola(f,cx,cy,r,lx,ly,osc=.15):
    """Esfera tramada con la luz desde (lx,ly)"""
    for y in range(cy-r,cy+r+1):
        for x in range(cx-r,cx+r+1):
            d=((x-cx)**2+(y-cy)**2)/r/r
            if d<=1 and 0<=x<280 and 0<=y<H: f[y,x]=osc+(1-osc)*max(0,((x-cx)*lx+(y-cy)*ly)/r+math.sqrt(1-d))*1.05>(BAYER[y&3,x&3]+.5)/16
# ---- suelo y materiales
def base(n,filas,borde=1):
    """Suelo comun a todo el parque de BASE para abajo: al ser igual en todas las columnas, el motor no lo mueve."""
    t=1-n.cielo; P=Pin(n.b,n.m); P.r(0,BASE,W-1,H-1,filas); P.r(0,BASE,W-1,BASE+borde,t)
def mat(n,x0,x1,c,borde=2,abajo=BASE-1,luz=None):
    """Rellena el terreno que sobresale de BASE entre x0 y x1 con el material c, y encima `borde` filas de filo (y `luz` filas del otro color)."""
    P=Pin(n.b,n.m); t=1-n.cielo
    for x in range(max(0,x0),min(W,x1+1)):
        y=int(round(n.y(x)))
        if y>abajo: continue
        P.r(x,y,x,abajo,c); P.r(x,y,x,min(abajo,y+borde-1),t)
        if luz: P.r(x,y+borde,x,min(abajo,y+borde+luz-1),1-t)
        for q in (x-1,x+1):                                                                            # caras casi verticales: filo seguido
            if 0<=q<W and n.y(q)-y>1.5: P.r(x,y,x,min(abajo,int(n.y(q))),t)
def loma(n,x0,x1,h,y=BASE,m=.4):
    """Monticulo de cumbre redondeada. Pendiente maxima m=0,4 (22 grados): hasta ahi el patinador puede empujar y subirlo desde parado."""
    v=[min(h,m*max(0,min(x-x0,x1-x))) for x in range(x0-12,x1+13,CEL)]
    for i in range(3,len(v)-3): n.g[x0//CEL+i-3]=y-(v[i-2]+2*v[i-1]+3*v[i]+2*v[i+1]+v[i+2])/9
def perfil(n,*P):
    """Suelo por puntos (x,y); entre ellos, recto. x multiplos de 4."""
    for (a,b),(c,d) in zip(P,P[1:]): n.suelo(a,b,c,d)
def cuartos(n,y=84,x0=28,x1=1720,l=44,yb=BASE):
    """Los dos cuartos de tubo de los extremos"""
    n.suelo(0,y,x0,y); n.curva(x0,x0+l,yb,y,-1); n.curva(x1,x1+l,yb,y,1); n.suelo(x1+l,y,W-1,y); n.g[-1]=y
# ---- comprobaciones
def coste(D,vel=(1,2)):
    """Ciclos de `render` calculados con los datos del nivel: (peor caso, columna de camara, avance). Vale para afinar sin emulador."""
    top,bot,cid=(np.frombuffer(D[k],np.uint8).astype(int) for k in ('top','bot','cid')); pe=(0,0,0)
    for d in vel+tuple(-v for v in vel):
        for cam in range(max(0,-d),217-max(0,d)):
            a=np.arange(cam,cam+40); b=a+d; q=cid[a]!=cid[b]; f=np.maximum(bot[a],bot[b])-np.minimum(top[a],top[b])+1
            pe=max(pe,(int(40*52+(q*(150+9*f)).sum()),cam+d,d))
    return pe
# ---- cosas sueltas (x = izquierda, y = suelo)
def barra(n,P,x0,y0,x1,y1,clase=RAIL,pie=None,paso=28,ini=7):
    """Rail pintado (2 filas de tinta) con sus postes hasta `pie` (None = sin postes) y registrado para grindar."""
    t=1-n.cielo
    if pie is not None:
        for x in range(x0+ini,x1-2,paso):
            y=y0+(y1-y0)*(x-x0)//(x1-x0); P.r(x,y+2,x+1,pie-1,t); P.r(x-2,pie-1,x+3,pie-1,t)
    P.l([(x0,y0+1),(x1,y1+1)],t,1); P.l([(x0,y0),(x1,y1)],t,1); n.rail(x0,y0,x1,y1,clase)
def hierba(P,x,y,c=1,k=0):
    """Mata de malas hierbas"""
    for a,b in (((-4,-3),(-7,-6),(-2,-7),(1,-9),(3,-5),(6,-7)),((-3,-5),(0,-8),(2,-4),(5,-6)))[k]: P.l([(x+a//3,y-1),(x+a,y+b)],c)
TELE=['   #      #   ','    #    #    ','     #  #     ',' ############ ','#............#','#.########.#.#','#.#......#...#','#.#...#..#.#.#','#.#..#...#...#','#.#.#....#.#.#','#.#......#...#','#.########.#.#','#............#',' ############ ','  ##      ##  ']
def rampa(n,x0,x1,paso=14,fondo=0):
    """Rampa de tablones vista de lado: tabla, listones cruzados y puntales. El suelo tiene que estar ya puesto."""
    P=Pin(n.b,n.m); t=1-n.cielo; mat(n,x0,x1,fondo)
    for x in range(x0,x1+1):
        y=int(round(n.y(x)))
        if x%4<2: P.r(x,min(BASE-1,y+3),x,min(BASE-1,y+4),t)
    a=[x for x in range(x0-x0%paso+paso,x1,paso) if n.y(x)<BASE-9]
    for i,x in enumerate(a):
        y=int(n.y(x))+5; P.r(x,y,x+1,BASE-1,t)
        if i+1<len(a): P.l([(x,BASE-1),(a[i+1],int(n.y(a[i+1]))+5)] if n.y(a[i+1])<n.y(x) else [(x,y),(a[i+1],BASE-1)],t)
def ladrillos(P,x,y0,y1,c=1,w=9):
    """Pila de ladrillos que hace de pata"""
    for k,y in enumerate(range(y1-3,y0-2,-4)): P.c(x-(k&1),max(y0,y),x+w-(k&1),y+3,1-c,c)
def romper(n,P,col,D,y=BASE):
    """Objeto rompible de 14 puntos en las columnas col y col+1: detras no puede haber nada (al romperse, la columna queda en el suelo)."""
    x=col*7; h=len(D); n.m[:y,x:x+14]=False; n.b[:y,x:x+14]=0; P.r(x,y-h,x+13,y-1,n.cielo); P.s(x,y-h,D); n.rompibles.append((x,x+14)); n.obj(2,x+7,y,2)
def escalera(n,x0,x1,c,paso=5):
    """Peldanos dibujados sobre una cuesta recta"""
    P=Pin(n.b,n.m); t=1-n.cielo; a,b=n.y(x0),n.y(x1); k=max(1,(x1-x0)//paso)
    for i in range(k):
        q0,q1=x0+(x1-x0)*i//k,x0+(x1-x0)*(i+1)//k-1; y=int(round(min(n.y(q0),n.y(q1+1)))); P.r(q0,y,q1,BASE-1,c); P.r(q0,y,q1,y+1,t); q=q0 if b<a else q1; P.r(q,y,q,min(BASE-1,y+5),t)
