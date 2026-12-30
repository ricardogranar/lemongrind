"""Hoja de contactos: tools/ver_poses.py [salida.png] [CLAVE,CLAVE|TODOS|TABLAS|RETRATOS] [escala] [negro|blanco] [poses...]
negro: como en los parques de noche. blanco: como en los de cielo claro"""
import sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image,ImageDraw
import numpy as np
import patinadores as pa
from poses import CUERPO,TABLA
def pinta(a,x,y,c):
    m=c>0; a[y:y+c.shape[0],x:x+c.shape[1]][m]=(c[m]==2)*255
def del_especial(q,k):
    """Primera tabla que acompana a ESPECIAL<k>, segun src/especiales.inc: cada dibujo del cuerpo dura 4 fotogramas y cada uno de la tabla, 2
    (en JAUKS van a la par)"""
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src','especiales.inc'); T=re.findall(r'POSE_(T_\w+)',''.join(l.split(';')[0] for l in open(f)))
    return T[pa.CLAVES.index(q)*4+(k-1 if q=='JAUKS' else (k-1)*2%4)]
def hoja(Q,noms,esc,fondo,cols):
    """Q: patinadores; noms: poses; fondo: 0 negro, 255 blanco. Cada pose con su tabla (PAREJA) sobre una linea de suelo"""
    w,h,s=34,54,43                       # la mano invisible de Iago llega 10 filas por debajo del suelo
    noms=[(q,n) for q in Q for n in noms]; F=-(-len(noms)//cols); a=np.full((F*h,cols*w),fondo,np.uint8)
    for i,(q,n) in enumerate(noms):
        x,y=(i%cols)*w,(i//cols)*h; a[y+s,x:x+w]=255-fondo
        d=pa.cuerpo(q,n); t=del_especial(q,int(n[-1])) if n.startswith('ESPECIAL') else pa.PAREJA.get(n,'T_LLANA'); t=t and pa.tabla(t)
        dx,dy=pa.sitio(n); X=pa.CX-w//2
        for k,ox,oy in ((t,0,pa.CY+5),(d,dx,pa.ancla(n)+dy)):
            if k is not None:
                z=np.zeros((h,w),np.uint8); k=np.roll(k,ox,1)[max(0,oy-s):oy-s+h,X:X+w]; o=max(0,s-oy); z[o:o+k.shape[0]]=k[:h-o]; pinta(a,x,y,z)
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
    n=len(pa.CLAVES); a=np.zeros((100,88*n+2),np.uint8)
    for i,q in enumerate(pa.CLAVES): a[2:98,2+i*88:86+i*88]=pa.retrato(q)*255
    return Image.fromarray(a).resize((a.shape[1]*esc,a.shape[0]*esc),0)
if __name__=='__main__':
    A=sys.argv[1:]; out=A[0] if A else 'build/poses.png'; q=A[1] if len(A)>1 else 'ODIN'; e=int(A[2]) if len(A)>2 else 4; f=A[3] if len(A)>3 else 'negro'
    if q in ('TABLAS','RETRATOS'): (tablas if q=='TABLAS' else retratos)(e).save(out); sys.exit()
    noms=A[4:] or [n for n in pa.P]
    hoja(pa.CLAVES if q=='TODOS' else q.split(','),noms,e,0 if f=='negro' else 255,min(len(noms),10)).save(out)
