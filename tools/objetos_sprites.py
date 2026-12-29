#!/usr/bin/env python3
"""Dibujos de objetos.s: chapas, gato, trozos, destellos y cascotes -> build/objetos.inc
genera() lo llama tools/recursos.py. Suelto, ademas deja una lamina ampliada: tools/objetos_sprites.py lamina.png
'#' blanco, 'x' negro, '.' transparente. Chapas y gatos van sin desplazar (ob_pon, en src/objetos.s): por fila, {mascara AND, dato} x 2 octetos."""
import sys
def dib(t): return t.split('\n')[1:-1]
CHAPA1=dib("""
...x.xxx.x...
..xxx###xxx..
.xx#######xx.
.x##xx#####x.
xx##xx#####xx
x###xx######x
xx##xx#####xx
.x##xxxxx##x.
.xx#######xx.
..xxx###xxx..
...x.xxx.x...
""")
CHAPA2=dib("""
..xxx..
.xx##x.
.x###xx
xx#x##x
x##x##x
x##x##x
x##x##x
xx#xx#x
.x###xx
.xx##x.
..xxx..
""")
CHAPA3=dib("""
..xxx..
..x#x..
..x##x.
.x##x..
..x##x.
.x##x..
..x##x.
.x##x..
..x##x.
..x#x..
..xxx..
""")
GATO1=dib("""
..xx....xx....
.x##x..x##x...
.x#x#xx#x#x...
.x########x...
x##x####x##x..
x##x#xx#x##x..
x####xx####x..
.x##x##x##x...
..x######x..x.
.x########xx#x
.x###xx###x##x
x####xx####x#x
x####xx######x
x####xx#####x.
x#x##xx##x#x..
.xxxxxxxxxx...
""")
GATO2=dib("""
..xx....xx....
.x##x..x##x...
.x#x#xx#x#x.x.
.x########xx#x
x##########x#x
x#xx####xx#x#x
x####xx####x#x
.x##x##x##xx#x
..x######x.x#x
.x########xx#x
.x###xx###x##x
x####xx####x#x
x####xx######x
x####xx#####x.
x#x##xx##x#x..
.xxxxxxxxxx...
""")
GATO3=dib("""
..xx....xx.xx.
.x##x..x##x##x
.x#x#xx#x#x##x
.x########x##x
x##x####x##x#x
x##x#xx#x##x#x
x##########x#x
.x##xxxx##xx#x
..x##xx##x##x.
.x##########x.
.x########xx..
x####xx###x...
x####xx###x...
x####xx####x..
x#x##xx##x#x..
.xxxxxxxxxx...
""")
# trozos (dos posturas) y destellos (grande y chico): 3 puntos x 4 filas, se pintan en EOR
TROZOS=['##.','###','###','.##', '..#','.##','##.','#..', '.#.','###','.#.','...', '...','.#.','...','...']
# lo que queda en el suelo al romper algo: 4 columnas de 7 puntos que se van turnando
CASCOTES=dib("""
............................
.....#..............##......
....###.......#....#..#.....
.#.#...#.....###..#....#..#.
####..#.##..#...#######.####
#..#######.##.#.#.#..###.#..
#######.########.####.######
""")
SPR=[('CHAPA1',CHAPA1),('CHAPA2',CHAPA2),('CHAPA3',CHAPA3),('GATO1',GATO1),('GATO2',GATO2),('GATO3',GATO3)]
ORDEN=[0,1,2,1,3,4,5]            # giro de la chapa y los tres gatos
def fijo(t):
    o=[]
    for r in t:
        r=('....'[:(14-len(r))//2]+r).ljust(14,'.')
        for k in (0,7): c=r[k:k+7]; o+=[127-sum((x!='.')<<i for i,x in enumerate(c)),sum((x=='#')<<i for i,x in enumerate(c))]
    return o
def genera(f='build/objetos.inc'):
    fila=lambda v:'.byte '+','.join(map(str,v))+'\n'
    o='; lo genera tools/objetos_sprites.py\nSO_GATO1=4\nSO_GATO3=6\n.segment "DATA"\n'
    for n,t in SPR:
        assert len({len(r) for r in t})==1 and len(t)==(16 if 'GATO' in n else 11),n
        o+=f'S_{n}: '+fila(fijo(t))
    o+='ob_sl: .byte '+','.join(f'<S_{SPR[i][0]}' for i in ORDEN)+'\nob_sh: .byte '+','.join(f'>S_{SPR[i][0]}' for i in ORDEN)+'\n'
    o+='ob_trz: '+fila([sum((c=='#')<<i for i,c in enumerate(r)) for r in TROZOS])
    assert len(CASCOTES)==7 and all(len(r)==28 for r in CASCOTES)
    o+='ob_casc: '+fila([sum((CASCOTES[y][c*7+k]=='#')<<k for k in range(7)) for c in range(4) for y in range(7)])
    open(f,'w').write(o)
def lamina(f,E=8):
    from PIL import Image
    im=Image.new('RGB',(5*17*E,2*2*19*E),(90,120,200))
    for i,(n,t) in enumerate(SPR):
        for v in (0,1):          # arriba tal cual; abajo, el gato en negativo
            for y,r in enumerate(t):
                for x,c in enumerate(r):
                    if c=='.': continue
                    if v and 'GATO' in n: c='x#'[c=='x']
                    X,Y=(i%5)*17+x+1,(i//5)*19+y+1+v*38
                    im.paste((255,)*3 if c=='#' else (0,)*3,(X*E,Y*E,X*E+E,Y*E+E))
    im.save(f)
if __name__=='__main__':
    if len(sys.argv)>1: lamina(sys.argv[1])
    else: genera()
