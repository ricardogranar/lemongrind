"""Dibujos de la patrulla: ocupan los ultimos 1.152 octetos ($BB80-$BFFF) del paquete de cada patinador (tools/recursos.py los pega detras).
Suelto deja una lamina: tools/policia.py lamina.png [escala]
Un agente de barrio cualquiera: gorra de plato con banda ajedrezada, bigote, chaleco reflectante, porra y silbato. Ni escudos ni emblemas.
'#' blanco, 'x' negro, '.' transparente. Cada pose son dos columnas de pantalla (14 puntos) y 28 filas: un busto de 16 y unas piernas de 12, que se
combinan. Se pintan sin desplazar; al correr, las poses impares llevan el cuerpo media columna mas alla y asi avanza de 3,5 en 3,5 puntos.
Formato (po_dibuja, en src/policia.s): 576 mascaras (lo que se conserva del fondo) y, a +576, sus 576 datos; por trozo, la columna izquierda y la derecha."""
import sys
BASE,LARGO,AB,AP=0xBB80,1152,16,12
def dib(t): return [l.ljust(14,'.') for l in t.split('\n')[1:-1]]
B={}; P={}
# ---- corriendo hacia la derecha: busto en sitio par (porra en alto) y en sitio impar (media columna mas alla, porra baja)
B['CORRE0']=dib("""
..xxxxxxxxx...
.x#########xx.
x###########xx
xx#x#x#x#x#x#x
..xxxxxxxxxx#x
..x###x#x#xx#x
.x####x#x##x#x
.x##xxxxxxxx#x
..x#######xx#x
.xxxxxxxxxxx#x
x##x#x#x#x###x
x###x#x#x###x.
x#xx######xx..
x##xx#x#x#x...
.x#x######x...
..xxxxxxxxx...
""")
B['CORRE1']=dib("""
.....xxxxxxxx.
....x########x
...x##########
...xx#x#x#x#x#
.....xxxxxxxxx
.....x###x#x#x
....x####x#x##
....x##xxxxxxx
.....x######x.
....xxxxxxxxx.
...x##x#x#x#x.
..x###x#x#x##x
..x##x######xx
..x##xx#x#x##x
...x####xx###x
....xxxxxxxxx.
""")
P['CORRE0']=dib("""
..x#######x...
..x########x..
.x####x####xx.
x###xx.x####x.
x##x....x###x.
x##x.....x##x.
.x##x...x##x..
.x###x..x##x..
..xx#x.x###x..
....x..x#####x
.......xxxxxx.
..............
""")
P['CORRE1']=dib("""
.....x######x.
.....x######x.
.....x##x###x.
....x###x###x.
...x###xx##x..
.xx###x.x##x..
x####x..x##x..
x#xxx..x##x...
.x.....x##x...
.......x###x..
.......x####x.
........xxxx..
""")
P['CORRE2']=dib("""
..x#######x...
..x########x..
.x####xx####x.
x####x..x####x
x###x....x###x
.x##x.....x##x
.x##x.....x##x
.x##x.....x###
.x####x....xxx
..xxxx........
..............
..............
""")
P['CORRE3']=dib("""
.....x######x.
.....x#######x
.....x###x###x
.....x##xx###x
....x##x.x##x.
...x##x.x##x..
..x##x..x##x..
.x###x.x##x...
x#xxx..x##x...
.x.....x###x..
.......x####x.
........xxxx..
""")
B['SILBA']=dib("""
.xx.xxxxxxxxx.
x##x#########x
x#############
x###x#x#x#x#x#
x##xxxxxxxxxx.
x##xx##x##x#x.
x##xx##x##x#x.
x##xx#xxxxxxxx
.x##xx###x####
.x###xxxxx##x#
..x##x#x#xx##x
..x###x#x####x
...x########x.
...xx#x#x#x...
...x#######x..
...xxxxxxxxx..
""")
B['PLOF1']=dib("""
..xxxxxxxxx...
.x#########x..
x###########x.
.xx#x#x#x#xx..
...xxxxxxxx...
.x.x#x#x#x.x..
x#xx######xx#x
xx#x#xx#xx#x#x
.xxx#xx#xx#xx.
xx.x######x.xx
##xx##xx##xx##
##xxx#xx#xxx##
x##xxxxxxxx##x
.x##x#x#x#x#x.
..xx#######x..
...xxxxxxxxx..
""")
B['PLOF2']=dib("""
..............
..xxxxxxxxx...
.x#########x..
x###########x.
.xx#x#x#x#xx..
...xxxxxxxx...
.xxx######xxx.
x#xx#xx#xx#x#x
xxxx#xx#xx#xxx
.x.x######x.x.
xx.x##xx##x.xx
##xxx#xx#xxx##
###xxxxxxxx###
x###x#x#x#x##x
.xxx#######xx.
...xxxxxxxxx..
""")
B['MULTA1']=dib("""
..xxxxxxxxx...
.x#########x..
x###########x.
.xx#x#x#x#xx..
..xxxxxxxxx...
..x#######x...
..x#xx#xx#x...
..x#######x...
.xxxxxxxxxxxxx
x##x###xx####x
x##xx#xxx#xx#x
x##x#x#xx####x
x###x####x##x#
.x#####xxxx#xx
..xxxxxxx####x
..x######xxxx.
""")
B['MULTA2']=dib("""
..............
..xxxxxxxxx...
.x#########x..
x###########x.
.xx#x#x#x#xx..
..xxxxxxxxx...
..x#xx#xx#x...
..x#######x...
.xxxxxxxxxxxxx
x##x###xx####x
x##xx#xxx#xx#x
x##x#x#xx####x
x###x####xx#x#
.x########x##x
..xxxxxxxx###x
..x######xxxx.
""")
P['PIE']=dib("""
...x#######x..
...x#######x..
...x###x###x..
...x###x###x..
...x##x.x##x..
...x##x.x##x..
...x##x.x##x..
...x##x.x##x..
...x##x.x##x..
..xxxxx.xxxxx.
.x####x.x####x
..xxxx...xxxx.
""")
P['PIE2']=P['PIE'][:8]+dib("""
...x##x.x##xx.
..xxxxx.xx###x
.x####x..xx##x
..xxxx.....xx.
""")
P['PLOF']=dib("""
...x######x...
..x########x..
..x###xx###x..
.x###x..x##x..
.x##x...x##x..
..x##x.x##x...
...x##xx##x...
...x##xx##x...
..x##x..x##x..
.xxxxx..xxxxx.
x####x..x####x
.xxxx....xxxx.
""")
def lamina(f,E=8):
    from PIL import Image
    import random
    L=[(b,p) for b,p in (('CORRE0','CORRE0'),('CORRE1','CORRE1'),('CORRE0','CORRE2'),('CORRE1','CORRE3'))]
    L+=[(b,'PLOF' if 'PLOF' in b else 'PIE') for b in B if not b.startswith('CORRE')]
    W,H=20*len(L),34; im=Image.new('L',(W,H*3)); r=random.Random(1)
    for v in range(3):
        for y in range(H):
            for x in range(W): im.putpixel((x,v*H+y),(255 if y==31 else 0) if v==0 else (0 if y==31 else 255) if v==1 else 255*((x+y)&1 if r.random()<.6 else 0))
        for i,(b,p) in enumerate(L):
            for y,l in enumerate(B[b]+P[p]):
                for x,c in enumerate(l):
                    if c!='.': im.putpixel((i*20+3+x,v*H+3+y),255*((c=='#')^(v==1)))
    im.resize((W*E,H*3*E),0).save(f)
vuelta=lambda t:[l[::-1] for l in t]
def trozos():
    """busto y piernas, en el orden de po_ol (src/policia.s)"""
    b=[B['CORRE0'],B['CORRE1']]; p=[P[f'CORRE{i}'] for i in range(4)]
    return b+[vuelta(t) for t in b]+[B[n] for n in ('SILBA','PLOF1','PLOF2','MULTA1','MULTA2')], p+[vuelta(t) for t in p]+[P['PIE'],P['PIE2'],P['PLOF'],vuelta(P['PLOF'])]
def paquete():
    M=bytearray(); D=bytearray(); b,p=trozos()
    for t,h in [(t,AB) for t in b]+[(t,AP) for t in p]:
        assert len(t)==h and all(len(l)==14 and set(l)<=set('#x.') for l in t),t
        for k in (0,7):
            for l in t: c=l[k:k+7]; M.append(127-sum((q!='.')<<i for i,q in enumerate(c))); D.append(sum((q=='#')<<i for i,q in enumerate(c)))
    assert len(M+D)==LARGO,len(M+D); return bytes(M+D)
if __name__=='__main__': lamina(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 8)
