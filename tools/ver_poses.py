"""Hoja de contactos: tools/ver_poses.py [salida.png] [CLAVE|TODOS|TABLAS|RETRATOS] [escala] [negro|blanco] [poses...]"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image,ImageDraw
import numpy as np
import patinadores as pa
from poses import CUERPO,TABLA
def pinta(a,x,y,c):
    m=c>0; a[y:y+c.shape[0],x:x+c.shape[1]][m]=(c[m]-1)*255
def hoja(Q,noms,esc,fondo,cols):
    """Q: patinadores; noms: poses; fondo: 0 negro, 255 blanco. Cada pose con su tabla (PAREJA) sobre una linea de suelo"""
    w,h=34,44
    noms=[(q,n) for q in Q for n in noms]; F=-(-len(noms)//cols); a=np.full((F*h,cols*w),fondo,np.uint8)
    for i,(q,n) in enumerate(noms):
        x,y=(i%cols)*w,(i//cols)*h; a[y+h-6,x:x+w]=255-fondo if fondo else 255
        d=pa.cuerpo(q,n); t=pa.PAREJA.get(n,'T_LLANA'); t=t and pa.tabla(t)
        dx,dy=pa.sitio(n); X=pa.CX-w//2
        for k,ox,oy in ((t,0,pa.CY+5),(d,dx,pa.ancla(n)+dy)):
            if k is not None: Y=oy-(h-6); z=np.zeros((h,w),np.uint8); q=np.roll(k,ox,1)[Y:Y+h,X:X+w]; z[:q.shape[0]]=q; pinta(a,x,y,z)
    im=Image.fromarray(a).resize((cols*w*esc,F*h*esc),0).convert('RGB'); D=ImageDraw.Draw(im)
    for i,(q,n) in enumerate(noms): D.text(((i%cols)*w*esc+3,(i//cols)*h*esc+1),n,fill=(255,120,0))
    return im
def tablas(esc):
    """Las 21 tablas, cada una sobre su cuesta"""
    import math
    w,h=30,32; a=np.zeros((3*h,7*w),np.uint8)
    for i,n in enumerate(TABLA):
        x,y=(i%7)*w,(i//7)*h; g=pa.INCLI.get(n,(0,0))[0] if n[2:6] in ('SUBE','BAJA') else 0
        for k in range(w-1):
            q=int(round(21-math.tan(math.radians(g))*(k-w//2)))
            if 0<=q<h: a[y+q,x+k]=110
        pinta(a,x,y,pa.tabla(n)[pa.CY+5-21:pa.CY+5-21+h-1,pa.CX-w//2:pa.CX+w//2])
    return Image.fromarray(a).resize((7*w*esc,3*h*esc),0)
def retratos(esc):
    a=np.zeros((52,46*4),np.uint8)
    for i,q in enumerate(pa.CLAVES): a[2:50,2+i*46:44+i*46]=pa.retrato(q)*255
    return Image.fromarray(a).resize((a.shape[1]*esc,a.shape[0]*esc),0)
if __name__=='__main__':
    A=sys.argv[1:]; out=A[0] if A else 'build/poses.png'; q=A[1] if len(A)>1 else 'CHISPA'; e=int(A[2]) if len(A)>2 else 4; f=255 if len(A)>3 and A[3]=='blanco' else 0
    if q in ('TABLAS','RETRATOS'): (tablas if q=='TABLAS' else retratos)(e).save(out); sys.exit()
    noms=A[4:] or [n for n in pa.P]
    hoja(pa.CLAVES if q=='TODOS' else q.split(','),noms,e,f,min(len(noms),10)).save(out)
