"""LA VERBENA de San Asfalto: churreria, guirnaldas, tombola, coches de choque, el escenario y un gato subido al mastil de la megafonia."""
from piezas_b import *
LATAS=["     ####     ","     #..#     ","     ####     ","     ####     ","     #..#     ","     ####     ","  ####  ####  ","  #..#  #..#  ","  ####  ####  ","  ####  ####  ","  #..#  #..#  ","  ####  ####  ","####.####.####","#..#.#..#.#..#","####.####.####","####.####.####","#..#.#..#.#..#","####.####.####","##############"]
SUELO=["#.....#",".......",".......","...#...",".......",".......",".#.....","......."]
MADERA=[".......","######.","######.","######.","######.","######.","######."]
TOLDO=["#######","#######","###....","###....","###....","###....","###....","###....","#######",".###...",".###...","..#...."]
FALDON=["#######",".......","###.###","##...##","#.....#","##...##","###.###",".......","#######",".#.#.#."]
BOMBILLAS=["#######","...#...","..###..",".#####.",".#####.","..###.."]
CAJA_ALT=["#######","#.....#","#.###.#","##...##","##.#.##","##...##","#.###.#","#.....#","#######","......."]
CELOSIA=["#######","#######","#.....#",".#...#.","..#.#..","...#...","..#.#..",".#...#.","#.....#","#######","#######"]
def fondo(n):
    """Noche de fiesta: noria, iglesia, casas del cerro, luna y cohetes"""
    L=Lienzo(n,True); r=np.random.RandomState(5)
    for _ in range(75): x,y=r.randint(0,280),r.randint(0,62); L.caja(x,y,x,y,1)
    L.disco(122,17,10,1); L.disco(127,14,9,0)                                                          # luna
    for x,y in ((114,20),(117,24)): L.caja(x,y,x,y,0)
    def cohete(cx,cy,R,k):
        for i in range(k):
            a=2*math.pi*i/k
            for d in range(4,R):
                if d>R*.45 and (d+i)%2 or d>R*.8: continue
                L.caja(cx+d*math.cos(a),cy+d*math.sin(a),cx+d*math.cos(a),cy+d*math.sin(a),1)
            x,y=cx+R*math.cos(a),cy+R*math.sin(a); L.pon(int(round(x))-1,int(round(y))-1,[" # ","###"," # "])
    cohete(232,22,17,12); cohete(178,13,9,8)
    for k in range(10): L.caja(232-k//3,44+k*3,232-k//3,45+k*3,1)
    # cerro con casas
    cer=[(0,97)]+[(x,int(78-9*math.sin(x/88+.4)-4*math.sin(x/31))) for x in range(0,281,8)]+[(280,97)]; L.poli(cer,0)
    for _ in range(170):                                 # las luces del barrio, monte arriba
        x,y=r.randint(1,278),r.randint(66,93)
        if y>78-9*math.sin(x/88+.4)-4*math.sin(x/31)+2: L.caja(x,y,x+(r.rand()<.4),y,1)
    for x,y,w,h in ((4,76,12,14),(18,71,11,15),(108,76,11,12),(121,71,10,16),(134,75,12,13),(148,67,10,17),(160,73,13,12),(176,77,12,11),(236,75,12,13),(250,70,11,17),(263,74,14,14)):
        L.caja(x,y,x+w,y+h,0); L.trazo([(x-1,y),(x+w//2,y-5),(x+w+1,y)],1); L.poli([(x,y),(x+w//2,y-4),(x+w,y)],0); L.trazo([(x,y),(x,y+h)],1); L.trazo([(x+w,y),(x+w,y+h)],1)
        for a in range(x+3,x+w-2,4):
            for b in range(y+3,y+h-3,5):
                if r.rand()<.75: L.caja(a,b,a+1,b+2,1)
    # San Asfalto: torre con reloj y campana
    L.caja(196,38,212,90,0); L.caja(196,38,196,90,1); L.caja(212,38,212,90,1); L.trazo([(194,38),(204,22),(214,38)],1); L.trazo([(194,38),(214,38)],1); L.caja(204,15,204,22,1); L.caja(202,17,206,17,1)
    L.disco(204,46,5,1); L.trazo([(204,46),(204,43)],0); L.trazo([(204,46),(206,47)],0); L.caja(201,56,207,66,1); L.disco(204,56,3,1); L.poli([(202,64),(203,58),(205,58),(206,64)],0); L.caja(194,70,214,70,1); L.caja(203,75,205,82,1)
    L.caja(214,72,232,90,0); L.caja(214,72,232,72,1); L.caja(232,72,232,90,1); [L.caja(x,77,x+2,83,1) for x in (218,225)]
    # la noria
    cx,cy,R=66,49,36
    L.disco(cx,cy,R+4,0)
    for i in range(16):
        a=2*math.pi*(i+.25)/16; x,y=cx+R*math.cos(a),cy+R*math.sin(a); L.trazo([(cx,cy),(int(round(x)),int(round(y)))],1)
    L.disco(cx,cy,R*.42,0); L.aro(cx,cy,R*.42,1)
    for i in range(16): a=2*math.pi*(i+.25)/16; L.trazo([(cx,cy),(int(round(cx+R*.42*math.cos(a))),int(round(cy+R*.42*math.sin(a))))],1)
    L.aro(cx,cy,R,1); L.aro(cx,cy,R-4,1); L.disco(cx,cy,5,1,0); L.disco(cx,cy,2,0)
    L.trazo([(cx,cy),(cx-17,95)],1,2); L.trazo([(cx,cy),(cx+17,95)],1,2)
    for i in range(16):
        a=2*math.pi*(i+.25)/16; x,y=int(round(cx+R*math.cos(a))),int(round(cy+R*math.sin(a)))
        L.pon(x-4,y-2,"  .###.  | .#####. |.#######.|.........| .#####. |  .###.  ".split('|'))
    for y in range(84,96): L.b[y,(np.arange(280)*5+y*3)%12<(y-83)]=0
    n.f[96:]=0
def caseta(n,L,x0,x1,y,yb,t,ym):
    """Caseta: toldo de rayas arriba (borde) y mostrador (borde)"""
    L.caja(x0+3,y+12,x1-4,yb-1,0)
    for x in range(x0,x1,7): L.pon(x,y,TOLDO)
    for x in range(x0+7,x1-7,7): L.pon(x,ym,["#######","#######",".......","#.#.#.#",".#.#.#.","#.#.#.#",".#.#.#.","#.#.#.#",".#.#.#.",".......","#######","#######"][:yb-ym])
    for x in (x0+2,x1-4): L.caja(x,y+9,x+1,yb-1,1)
    w=ancho(t); X=(x0+x1-w)//2; L.txt(X,y+15,t,1); n.rail(x0,y,x1,y,BORDE); n.rail(x0+7,ym,x1-7,ym,BORDE)
def guirnalda(n,L,x0,x1,y,yb,suelta=0):
    """Cable con bombillas entre dos palos (suelta: el de la derecha es la caseta de al lado)"""
    for x in (x0,x1-7)[:2-suelta]: L.caja(x+2,y-4,x+3,yb-1,1); L.pon(x,y-7,["  ##   "," #..#  ","  ##   "])
    for x in range(x0+7,x1-7+7*suelta,7): L.pon(x,y,BOMBILLAS)
    L.caja(x0+2,y,x1-(1 if suelta else 5),y,1); n.rail(x0,y,x1,y)
def coche(L,x):
    """Coche de choque, 42 de ancho; el capo (fila 103) se deja grindar"""
    L.poli([(x+2,112),(x+3,108),(x+7,104),(x+12,103),(x+22,103),(x+24,107),(x+30,107),(x+31,103),(x+38,103),(x+40,107),(x+40,112)],1)
    L.poli([(x+30,107),(x+31,96),(x+33,94),(x+36,94),(x+37,96),(x+37,107)],1); L.trazo([(x+22,102),(x+19,96)],1); L.trazo([(x+23,102),(x+20,96)],1)
    L.disco(x+7,108,2,0); L.caja(x+7,108,x+7,108,1); L.txt(x+15,105,'3',0); L.trazo([(x+23,110),(x+37,110)],0); L.trazo([(x+32,98),(x+32,105)],0)
    L.caja(x+1,112,x+40,112,0); L.caja(x+1,113,x+40,116,1); L.caja(x,114,x+41,115,1); L.caja(x+3,117,x+38,117,0)
    L.caja(x+35,82,x+35,93,1); L.pon(x+33,78,["#   #"," # # ","# # #"," ### "])
def loma(n,x0,x1,x2,x3,y,yt): n.suelo(x0,y,x1,yt); n.suelo(x1,yt,x2,yt); n.suelo(x2,yt,x3,y)
def crea():
    n=Nivel('VERBENA',0); n.zonas=[]; n.altos=[]; n.inicio=(90,1); L=Lienzo(n); fondo(n); B=126
    # ---- suelo
    n.suelo(0,B,W-1,B); n.suelo(0,82,28,82); n.curva(28,72,B,82,-1)
    loma(n,224,280,308,364,B,109); loma(n,644,672,980,1008,B,118); loma(n,1064,1148,1393,1477,B,100)
    n.curva(1720,1764,B,82,1); n.suelo(1764,82,1791,82); n.g[-1]=82
    terreno(n,0,W,SUELO); terreno(n,0,72,MADERA,2,2); terreno(n,1720,W,MADERA,2,2)
    terreno(n,644,1008,["#.#.#.#",".#.#.#."],2,2); terreno(n,1064,1477,FALDON,2,2,104)
    # ---- 1: churros
    caseta(n,L,119,203,88,B,'CHURROS',112)
    # ---- 2: guirnalda y tombola
    guirnalda(n,L,301,455,88,B,1); caseta(n,L,455,539,76,B,'TÓMBOLA',112); guirnalda(n,L,560,651,70,B)
    # ---- 3: los coches de choque
    for x in (707,784,861,938): coche(L,x); n.rail(x,103,x+42,103,BORDE)
    # ---- 4: el escenario
    for x in range(1155,1197,7): L.pon(x,89,CAJA_ALT)
    n.rail(1155,89,1197,89,BORDE)
    for y in (72,82):
        for x in range(1218,1260,7): L.pon(x,y,CAJA_ALT)
    L.caja(1218,92,1259,99,["#.#.#.#"]); n.rail(1218,72,1260,72,BORDE)
    for x in range(1281,1393,7): L.pon(x,50,CELOSIA)
    for x in (1281,1386): L.caja(x+1,61,x+5,int(n.y(x))-1,["#######","##...##","#.#.#.#","#..#..#","#.#.#.#","##...##"])
    n.rail(1281,50,1393,50)
    # ---- 5: la megafonia y la ultima guirnalda
    L.caja(1429,32,1430,int(n.y(1430))-1,1); L.pon(1421,26,["##############","#............#","#.##......##.#","#.####..####.#","#.##########.#","#.####..####.#","#.##......##.#","#............#","##############"]); n.obj(3,1428,25)
    guirnalda(n,L,1519,1638,92,B)
    for x in range(1540,1617,7): L.pon(x,111,["#######","#######","##..##.","##..##.","..##..#","..##..#","##..##.","##..##.",".#...#."])      # la mesa larga, con su mantel
    for x in (1541,1613): L.caja(x,120,x+1,B-1,1)
    n.rail(1540,111,1617,111,BORDE)
    # ---- objetos
    for x,y in ((1022,B),(1645,B),(1687,B)): rompible(n,x,y,LATAS)
    for x,y in ((525,76),(1379,50)): rompible(n,x,y,LATAS,alto=True)            # en el tejado de la tombola y en lo mas alto del escenario
    for x,y in ((36,44),(294,58),(490,54),(843,62),(1239,44)): n.obj(1,x,y)
    for t,x,y in (('LA CHURRERIA',161,B),('LA ToMBOLA',497,B),('COCHES DE CHOQUE',840,118),('EL ESCENARIO',1246,100),('LA MEGAFONiA',1431,110),('uLTIMA RONDA',1578,B)): zona(n,t,x,y)
    zocalo(n,130,SUELO[1:]+SUELO[:1]); return revisa(n)
