"""Herramienta de niveles de LEMONGRIND. Un nivel es un lienzo de 1792x144 puntos (256 columnas de 7) mas su suelo, sus railes y sus objetos.

Coordenadas: x 0..1791 hacia la derecha, y 0..143 hacia ABAJO (fila de campo). El suelo base esta en y=BASE (128).
Colores: 1 = blanco (encendido), 0 = negro. Lo no pintado deja ver el fondo lejano, que no se mueve.
Todo lo pintado tapa el fondo desde la primera fila pintada de cada columna de 7 puntos hacia abajo: por eso, bajo un objeto fino y
alto, la columna sale con el color de `cielo`. El fondo lejano debe ser liso de ese mismo color en su parte baja.
"""
import math
import numpy as np
W,H=1792,144; COL=256; BASE=128; CEL=4; NC=W//CEL
RAIL,BORDE=0,1                    # clases de railes: tubo y borde/bordillo
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])
class Nivel:
    def __init__(s,nombre,cielo=0):
        s.nombre=nombre; s.cielo=cielo
        s.b=np.zeros((H,W),np.uint8); s.m=np.zeros((H,W),bool)     # puntos y mascara de pintado
        s.f=np.full((H,280),cielo,np.uint8)                        # fondo lejano
        s.g=np.full(NC+1,float(BASE)); s.railes=[]; s.objs=[]; s.muros=set(); s.rompibles=[]; s.zonas=[]; s.inicio=(60,1)
    # ---- suelo: se define por puntos; entre ellos, lineal
    def suelo(s,x0,y0,x1,y1):
        for i in range(int(x0//CEL),int(x1//CEL)+1):
            if i<=NC: s.g[i]=y0+(y1-y0)*(i*CEL-x0)/max(1,x1-x0) if x1>x0 else y1
    def curva(s,x0,x1,y0,y1,sube):
        """Cuarto de circulo: plano en el pie y casi vertical arriba. sube=1: el muro queda a la derecha; -1: a la izquierda."""
        a,b=x0//CEL,x1//CEL; r=(x1-x0)
        for i in range(a,b+1):
            t=(i*CEL-x0)/r; t=t if sube>0 else 1-t
            k=1-math.sqrt(max(0,1-t*t*.985)); k/=1-math.sqrt(1-.985); s.g[i]=y0+(y1-y0)*k
    def y(s,x): i=int(x//CEL); f=x/CEL-i; return s.g[i]*(1-f)+s.g[min(NC,i+1)]*f
    # ---- objetos de juego
    def rail(s,x0,y0,x1,y1,clase=RAIL): s.railes.append((x0,y0,x1,y1,clase))
    def obj(s,tipo,x,y,dato=0): s.objs.append((tipo,x,y,dato))
    # ---- dibujo
    def pon(s,x,y,c=1):
        x=int(x); y=int(y)
        if 0<=x<W and 0<=y<H: s.b[y,x]=c; s.m[y,x]=True
    def caja(s,x0,y0,x1,y1,c=1):
        x0,x1=max(0,int(x0)),min(W-1,int(x1)); y0,y1=max(0,int(y0)),min(H-1,int(y1)); s.b[y0:y1+1,x0:x1+1]=c; s.m[y0:y1+1,x0:x1+1]=True
    def trama(s,x0,y0,x1,y1,g):
        """Gris g 0..16 con Bayer 4x4 alineado al mundo. El periodo horizontal es de 28 puntos con la rejilla de 7: ver `trama7`."""
        for y in range(max(0,int(y0)),min(H-1,int(y1))+1):
            for x in range(max(0,int(x0)),min(W-1,int(x1))+1): s.b[y,x]=BAYER[y&3,x&3]<g; s.m[y,x]=True
    def trama7(s,x0,y0,x1,y1,filas):
        """Textura que se repite cada columna de 7 puntos (no cuesta nada al hacer scroll). filas: lista de cadenas de 7 '.'/'#'."""
        for y in range(max(0,int(y0)),min(H-1,int(y1))+1):
            t=filas[y%len(filas)]
            for x in range(max(0,int(x0)),min(W-1,int(x1))+1): s.b[y,x]=t[x%7]=='#'; s.m[y,x]=True
    def linea(s,x0,y0,x1,y1,c=1,g=1):
        n=int(max(abs(x1-x0),abs(y1-y0),1))
        for i in range(n+1):
            for k in range(g): s.pon(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n)+k,c)
    def rellena_suelo(s,filas,borde=2):
        """Pinta el terreno bajo la linea del suelo con la textura `filas` y una linea de `borde` puntos encima."""
        for x in range(W):
            y0=int(round(s.y(x)))
            for y in range(max(0,y0),H): s.b[y,x]=1-s.cielo if y<y0+borde else filas[y%len(filas)][x%7]=='#'; s.m[y,x]=True
    # ---- salida
    def datos(s):
        """-> dict con mundo (36864), fondo (6144), top, bot, cid (256), suelo (448), pend (448), objetos"""
        b=np.where(s.m,s.b,s.cielo).astype(np.uint8); bits=1<<np.arange(7)
        def octetos(a): n=a.shape[1]//7; return (a.reshape(H,n,7)*bits).sum(2).astype(np.uint8)
        mun=octetos(b); mm=s.m.reshape(H,COL,7).any(2)
        top=np.array([int(np.argmax(mm[:,c])) if mm[:,c].any() else H-1 for c in range(COL)])
        lim=H-1                                               # filas de abajo iguales en todas las columnas: no hace falta moverlas
        while lim>0 and (mun[lim]==mun[lim][0]).all() and top.max()<=lim: lim-=1
        bot=np.array([max(lim,int(t)) for t in top])
        rot={c for r in s.rompibles for c in range(r[0]//7,(r[1]-1)//7+1)}
        vis={}; cid=[]
        for c in range(COL):
            k=(int(top[c]),mun[top[c]:,c].tobytes()) if c not in rot else c
            cid.append(vis.setdefault(k,c))
        fon=np.zeros(24*256,np.uint8); fo=octetos(s.f)
        for r in range(H): fon[(r//6)*256+(r%6)*40:][:40]=fo[r]
        sue=np.clip(np.round(s.g[:NC]),0,H-1).astype(int)+64
        pen=[]
        for i in range(NC):
            d=s.g[i]-s.g[i+1]                                 # positivo = sube hacia la derecha
            if i in s.muros or abs(d)>40: pen.append(127); continue
            pen.append(int(round(math.degrees(math.atan2(d,CEL))/5))&255)
        return dict(mundo=mun.tobytes(),fondo=fon.tobytes(),top=bytes(top.tolist()),bot=bytes(bot.tolist()),cid=bytes(cid),suelo=bytes(sue.tolist()),pend=bytes(pen),lim=lim,unicas=len(vis))
    def tabla_objetos(s):
        """640 octetos en $1D80: [n railes][n objetos][x inicio (2)][sentido] ... railes de 8 octetos desde +8 (max. 40) y objetos de 6 desde +328 (max. 52)"""
        o=bytearray(640); R=sorted(s.railes); assert len(R)<=40 and len(s.objs)<=52
        o[0]=len(R); o[1]=len(s.objs); o[2]=s.inicio[0]&255; o[3]=s.inicio[0]>>8; o[4]=s.inicio[1]&255; o[5]=s.cielo
        for i,(x0,y0,x1,y1,k) in enumerate(R):                # x0(2) x1(2) y0+64 y1+64 clase pendiente en 1/64 de fila por punto (con signo)
            p=int(round((y1-y0)*64/(x1-x0))); assert -127<=p<=127
            o[8+i*8:16+i*8]=bytes([x0&255,x0>>8,x1&255,x1>>8,y0+64,y1+64,k,p&255])
        for i,(t,x,y,d) in enumerate(s.objs): o[328+i*6:334+i*6]=bytes([t,x&255,x>>8,y+64,d,0])
        z=b''.join(t.encode('ascii')+b'\0' for t in s.zonas); k=328+len(s.objs)*6; assert len(s.objs)<=42 and k+len(z)<=640,'no caben los nombres de las zonas'
        assert sum(d for t,_,_,d in s.objs if t==2)<=32,'las cosas que se rompen suman como mucho 32 columnas'
        o[k:k+len(z)]=z
        return bytes(o)
    def png(s,f):
        from PIL import Image
        b=np.where(s.m,s.b,s.cielo); Image.fromarray((b*255).astype(np.uint8)).save(f)
