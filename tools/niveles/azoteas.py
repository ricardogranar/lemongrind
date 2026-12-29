"""LAS AZOTEAS: atardecer sobre Puerto Lija. Cinco edificios que asoman de la bruma, cuatro patios de luces y un deposito con gato.
Los huecos tienen el suelo en y=143 (yg=207, por encima de FOSO en skater.s): quien lo toca se ha caido y reaparece. Todos miden 42 puntos: a velocidad de crucero basta un salto corto."""
from piezas_b import *
CAMISETA=["  ####.####  "," #...###...# ","#...........#","#..#.....#..#","####.....####","   #######   ","   #.....#   ","   #######   ","   #.....#   ","   #.....#   ","   #######   "]
PANTALON=["#########","#.......#","#...#...#","#..##...#","#..#.#..#","#..# #..#","#..# #..#","#..# #..#","#..# #..#","#..# #..#","#### ####"]
CALCETIN=["#### ","#..# ","#..# ","#..##","#...#","#####"]
VESTIDO=["  #  #  "," #.##.# "," #....# ","  ####  "," #.#..# "," #..#.# ","#.#..#.#","#...#..#","#.#...##","########"]
ANTENA=["#   #  #  #  #"]*2+["##############"]+["#   #  #  #  #"]*2+["      ##      "]*2+["  #   ##   #  "]*2+["  ##########  "]+["  #   ##   #  "]*2+["      ##      "]*4+["     ####     ","    # ## #    ","   #  ##  #   ","  #   ##   #  "," #    ##    # ","##############"]
PALOMA=["   ##   ","  #.#   "," ##..#  ","   #..##","   #...#","    ### ","    # # "]
VENTANA=["#######","#.....#","#.#.#.#","#.#.#.#","#.....#","#.#.#.#","#.#.#.#","#.....#","#######"]
AIRE_I=["#######","#......","#...###","#..#...","#.#.###","#.#.###","#.#.###","#..#...","#...###","#......","#......","#######"]
AIRE_D=["#######","......#","##....#","..#...#",".#.#..#","##.#..#",".#.#..#","..#...#","##....#","......#","......#","#######"]
AIRE_M=["#######",".......",".######",".......",".######",".......",".######",".......",".######",".......",".......","#######"]
# fachadas, de 7 de ancho: se repiten en cada columna y no cuestan nada al moverse
LADRILLO=["#######","...#...","...#...","...#...","#######","#......","#......","#......"]
ARCOS=["#######","#######","##...##","#.....#","#.###.#","#.....#","#.....#","#.###.#","#.....#","#######",".......","#######","##.#.##","#######","#.###.#"]
PERSIANA=["###.###","###.###","###.###",".......","#######","#.....#","#.###.#","#.....#","#.###.#","#.....#","#.###.#","#.....#","#######",".......",".######",".######",".######","......."]
AZULEJO=["###.###","##...##","#..#..#","..###..","#..#..#","##...##","###.###","......."]
SILLAR=[".......",".######",".######",".#####.",".######",".######",".......","###.###","###.###","##..###","###.###","###.###"]
def fondo(n):
    L=Lienzo(n,True); r=np.random.RandomState(11); sx,sy=196,45
    def cielo(x,y):
        d=np.hypot(x-sx,(y-sy)*1.1); return np.clip(.44+.5*(y/40)-.10*np.clip((d-30)/90,0,1)*(y>34)+.45*np.clip(1-(d-22)/44,0,1)**2,0,1)
    L.gris(0,0,279,95,cielo); L.disco(sx,sy,21,1); L.aro(sx,sy,21,0)
    for k,y in enumerate(range(sy+3,sy+21,4)): L.caja(sx-19+k,y,sx+19-k,y+k//2,0)                      # el sol, a rodajas
    for x,y,w in ((8,14,58),(34,20,64),(104,9,46),(92,31,50),(226,17,50),(242,23,40),(148,22,22),(0,38,30),(252,40,34)):   # nubes largas
        L.caja(x,y,x+w,y+2,1); L.caja(x+7,y-2,x+w*2//3,y,1); L.caja(x+w//4,y-4,x+w//2,y-2,1); L.caja(x+5,y+3,x+w-9,y+3,0); L.caja(x+w//2,y+5,x+w-3,y+5,1)
    for x,y in ((62,42),(74,36),(84,45),(154,34),(236,44)):                                            # gaviotas
        L.disco(x+3,y+1,5,1,None,3); L.pon(x,y,["##   ##","  # #  ","   #   "],inv=True)
    def capa(P,f):                                       # siluetas que se disuelven en la bruma
        q=np.zeros_like(n.f,bool)
        for p in P: q|=L._zona(min(a for a,_ in p),max(a for a,_ in p),lambda d,o,p=p:d.polygon([(a-o,b) for a,b in p],fill=1))
        L.gris(0,0,279,96,lambda x,y:np.clip(f(y),0,1),q); return q
    R=lambda x0,y0,x1,y1=97:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    P=[]; x=0
    while x<280: w=r.randint(9,20); P.append(R(x,r.randint(57,68),x+w)); x+=w
    capa(P,lambda y:.52+(y-56)/60)
    P=[R(0,72,22),R(22,64,40),R(40,76,58),R(58,68,63),R(63,74,84),R(84,63,103),R(103,78,120),R(120,70,139),R(139,80,164),R(164,74,178),R(178,82,206),R(206,68,224),R(224,77,243),R(243,65,262),R(262,73,280)]
    P+=[[(20,64),(31,54),(42,64)],R(90,55,97,63),R(87,52,100,55),R(209,62,221,68),[(207,62),(215,55),(223,62)]]                                                         # tejados y depositos
    P+=[R(142,62,161,80),[(139,64),(141,58),(145,53),(151,50),(152,50),(158,53),(162,58),(164,64)],R(150,43,153,51),R(148,46,155,47),R(140,58,142,80),R(161,58,163,80)]    # la cupula de San Asfalto
    P+=[R(8,60,8,72),R(5,62,11,62),R(6,65,10,65),R(70,60,70,74),R(67,62,73,62),R(68,64,72,64),R(250,52,250,65),R(246,54,254,54),R(247,57,253,57)]                        # antenas
    P+=[[(118,72),(119,44),(121,44),(122,72)],[(106,46),(139,43),(139,45),(106,48)],R(108,48,111,53),R(135,45,135,58),R(133,58,137,61)]                                  # la grua del puerto
    P+=[R(231,50,235,78),R(229,48,237,50)]                                                             # chimenea de la fabrica
    q=capa(P,lambda y:((y-76)/20).clip(0,1)**1.1)
    for x in range(3,278,5):
        for y in range(69,82,4):
            if q[y-1:y+3,x-1:x+3].all() and r.rand()<.42: L.caja(x,y,x,y+1,1)
    n.f[96:]=1
def patio(n,a,b,ya,yb,A,B):
    """Hueco entre edificios: al dibujarlo, paredes verticales y abajo solo bruma. A y B: (textura, ancla) de cada edificio"""
    L=Lienzo(n); n.m[:,a+7:b-7]=False; terreno(n,a,a+7,A[0],2,3,A[1],ya); terreno(n,b-7,b,B[0],2,3,B[1],yb)
    L.caja(a+5,ya+6,a+6,143,1); L.caja(b-7,yb+6,b-6,143,1); L.caja(a+3,ya+6,a+4,143,0); L.caja(b-5,yb+6,b-4,143,0)
def cunya(n,x0,x1,y):
    """Cunya de tablones entre la azotea (y) y la linea del suelo"""
    L=Lienzo(n)
    for x in range(x0,x1+1):
        t=int(round(n.y(x)))
        if t+2<=y: L.caja(x,t,x,t+1,0); L.caja(x,t+2,x,y-1,1); L.caja(x,y,x,y+1,0); L.caja(x,min(y,t+3),x,min(y,t+3),0)
        L.caja(x,y,x,y+1,0); L.caja(x,y+2,x,y+4,1); L.caja(x,y+5,x,y+5,0)
    for x in range(x0+14,x1,14): L.caja(x,n.y(x),x+1,y,0)
def poste(L,x,y0,y1): L.caja(x,y0,x+1,y1,0); L.caja(x-2,y0,x+3,y0+1,0)
HUECOS=((308,350,97,104),(700,742,104,98),(1008,1050,98,108),(1372,1414,108,104))      # borde izquierdo y derecho, y altura de cada lado
def crea():
    n=Nivel('AZOTEAS',1); n.zonas=[]; n.altos=[]; n.inicio=(100,1); L=Lienzo(n); fondo(n)
    HU=HUECOS; b1,b2,b3,b4=[h[1] for h in HU]
    # ---- suelo
    n.suelo(0,60,28,60); n.curva(28,72,104,60,-1); n.suelo(72,104,264,104); n.suelo(264,104,308,97); hueco(n,*HU[0])
    n.suelo(b1,104,504,104); n.suelo(504,104,548,91); n.suelo(548,91,588,91); n.suelo(588,91,632,104); n.suelo(632,104,700,104); hueco(n,*HU[1])
    n.suelo(b2,98,1008,98); hueco(n,*HU[2])
    n.suelo(b3,108,1372,108); hueco(n,*HU[3]); n.suelo(b4,104,1720,104); n.curva(1720,1764,104,60,1); n.suelo(1764,60,1791,60); n.g[-1]=60
    # ---- edificios
    E=[(LADRILLO,110),(ARCOS,110),(PERSIANA,104),(AZULEJO,114),(SILLAR,110)]
    for (x0,x1,y),(t,a) in zip(((0,315,104),(b1-7,707,104),(b2-7,1015,98),(b3-7,1379,108),(b4-7,1792,104)),E): terreno(n,x0,x1,t,2,3,a)
    for i,h in enumerate(HU): patio(n,*h,E[i],E[i+1])
    terreno(n,264,314,LADRILLO,2,3,110,104); cunya(n,264,314,104)
    for x in (112,231): L.pon(x,114,VENTANA,inv=True); L.caja(x-1,123,x+7,123,0)
    # ---- 1: el tendedero, con calcetines para todo el invierno
    for x in (121,226): poste(L,x,85,103)
    L.caja(119,88,228,88,0); n.rail(119,88,229,88); L.pon(133,89,CAMISETA,inv=True); L.pon(196,89,PANTALON,inv=True); L.pon(210,89,VESTIDO,inv=True)
    for x in range(147,196,7): L.pon(x,89,CALCETIN,inv=True)
    # ---- cable sobre el primer patio: une el tendedero con el aire acondicionado, en los dos sentidos
    for x in (294,387): poste(L,x,83,round(n.y(x))-1)
    L.caja(292,86,390,86,0); n.rail(292,86,391,86)
    for x in range(308,b1-7,7): L.pon(x+2,85,["##","  ","##","##"],inv=True)
    # ---- 2: aire acondicionado y claraboya
    L.pon(455,92,AIRE_I,inv=True); L.pon(462,92,AIRE_D,inv=True); [L.pon(x,92,AIRE_M,inv=True) for x in range(469,504,7)]; L.caja(503,92,503,103,0); n.rail(455,92,504,92,BORDE)
    VID=["#######","######.","#####.#","####.##","###.###","##.####","#.#####"]
    for x in range(504,633): t=int(round(n.y(x))); L.caja(x,t,x,t+1,0); L.caja(x,t+2,x,103,VID); L.caja(x,97,x,97,0) if t<97 else None; L.caja(x,104,x,105,0)
    for x in (541,597): poste(L,x,75,103)
    L.caja(539,75,600,76,0); n.rail(539,75,601,75)
    # ---- cable sobre el segundo patio, con pinzas
    for x in (667,759): poste(L,x,83,[103,97][x>700])
    L.caja(665,86,762,86,0); n.rail(665,86,763,86)
    for x in range(672,756,7): L.pon(x+2,85,["##","  ","##","##"],inv=True)
    # ---- 3: el palomar, con su fila de palomas
    L.caja(809,78,898,97,["#.....#","..###..",".#...#.",".#...#.",".#...#.","#.....#","#######","######.","######.","######.","######."][::-1],0); L.caja(805,76,902,79,0); L.caja(806,77,901,77,1)
    n.rail(805,76,903,76,BORDE)
    for x in range(819,889,7): L.pon(x,70,[" ##    ","#.#  # "," #.### "," #..#  ","  ##   "],inv=True)
    L.caja(917,85,958,89,1); L.caja(917,85,958,85,0); L.caja(917,89,958,89,0); L.caja(918,87,957,87,0); n.rail(917,85,959,85)      # tuberia
    for x in (917,953): L.caja(x,84,x+5,90,1,0); L.caja(x+1,91,x+4,97,1); L.caja(x+1,91,x+1,97,0); L.caja(x+4,91,x+4,97,0)
    for x in (978,1068): poste(L,x,79,[97,107][x>1000])                      # cable del tercer patio: empieza donde cae quien sale de la tuberia
    L.caja(976,82,1071,82,0); n.rail(976,82,1072,82)
    for x in range(1008,1063,7): L.pon(x+2,81,["##","  ","##","##"],inv=True)
    # ---- 4: el rotulo de la pension y el cable alto
    L.caja(1163,90,1300,107,1); L.caja(1162,88,1301,89,0); L.caja(1162,107,1301,107,0)
    for x in (1162,1300): L.caja(x,88,x+1,107,0)
    L.txt(1200,92,'PENSIÓN',0,2); n.rail(1162,88,1302,88)
    for x0,x1 in ((1169,1196),(1267,1294)): L.caja(x0,96,x1,100,["###.###","##...##","#.....#","##...##","###.###"][::-1])
    poste(L,1297,71,88); L.caja(1295,74,1436,74,0); n.rail(1296,74,1422,74)
    # ---- 5: el deposito y su gato
    L.caja(1437,62,1523,82,["######.","######.","#######","######."],0); L.caja(1435,60,1525,63,0); L.caja(1436,61,1524,61,1)
    for y,f in enumerate([".......",".#...#.","#.#.#.#","...#...",".......","#######"]): L.caja(1438,69+y,1522,69+y,[f])
    for x in (1438,1520): L.caja(x,83,x+2,103,0)
    L.caja(1372,93,1522,93,0); L.caja(1438,95,1522,95,0); n.rail(1435,60,1526,60,BORDE); poste(L,1374,91,107); n.rail(1372,93,1523,93)      # el de abajo sigue como cable hasta la pension
    L.caja(1562,28,1573,103,LADRILLO,0); L.caja(1561,26,1574,29,0); L.caja(1562,27,1573,27,1); n.obj(3,1567,25)
    L.pon(1596,92,AIRE_I,inv=True); L.pon(1603,92,AIRE_D,inv=True); [L.pon(x,92,AIRE_M,inv=True) for x in range(1610,1652,7)]; L.caja(1651,92,1651,103,0); n.rail(1596,92,1652,92,BORDE)
    # ---- objetos
    for x,y in ((245,104),(413,104),(777,98),(1120,108)): rompible(n,x,y,ANTENA,True)
    rompible(n,1512,60,ANTENA,True,True)                                       # la del tejado del deposito, en la punta: asi comparte columnas con el borde
    for x,y in ((36,26),(336,70),(568,44),(854,58),(1370,58)): n.obj(1,x,y)
    for t,x,y in (('EL TENDEDERO',174,104),('PATIO DE LUCES',336,96),('LA CLARABOYA',568,91),('EL PALOMAR',854,98),('PENSIoN LOLA',1234,108),('EL DEPoSITO',1484,104)): zona(n,t,x,y)
    bruma(n,118,129); return revisa(n)
