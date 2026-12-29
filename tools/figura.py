"""Sprites de PRUEBA (los definitivos los hara tools/patinadores.py). Formato en src/sprite.s."""
import numpy as np
from PIL import Image,ImageDraw
def emite(img,ax,ay):
    """img: matriz filas x columnas con '#': blanco, 'x': negro, '.': transparente -> bytes del sprite"""
    h=len(img); w=max(len(r) for r in img); wb=(w+6)//7; o=bytearray([wb,h,ax,ay])
    for r in img:
        r=r.ljust(wb*7,'.')
        for k in range(wb):
            m=d=0
            for i,c in enumerate(r[k*7:k*7+7]): m|=(c!='.')<<i; d|=(c=='#')<<i
            o+=bytes([m,d])
    return bytes(o)
def figura(P,grosor=3.4,S=8,W=21,H=30):
    """Cuerpo por articulaciones -> silueta blanca con filo negro"""
    im=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(im)
    def seg(a,b,g=grosor):
        (x0,y0),(x1,y1)=[(p[0]*S,p[1]*S) for p in (a,b)]; r=g*S/2; d.line((x0,y0,x1,y1),fill=255,width=int(g*S))
        for x,y in ((x0,y0),(x1,y1)): d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    for a,b in P['s']: seg(a,b)
    x,y=P['c']; r=3.1*S; d.ellipse((x*S-r,y*S-r,x*S+r,y*S+r),fill=255)
    a=np.array(im.resize((W,H),Image.BOX))>110
    q=np.zeros((H+2,W+2),bool); q[1:-1,1:-1]=a; f=q|np.roll(q,1,0)|np.roll(q,-1,0)|np.roll(q,1,1)|np.roll(q,-1,1); f=f[1:-1,1:-1]
    return [''.join('#' if a[y,x] else 'x' if f[y,x] else '.' for x in range(W)) for y in range(H)]
