"""Parque 5: LA ALAMEDA de Marin, de noche. De la farola a la Escuela Naval: balaustrada, palco de la musica (se patina por dentro y por el tejado), fuente de la
pescadera, la porteria de troncos, la rotonda y la puerta con sus garitas; detras, la torre del reloj. Un solo monumento alto por pantalla: es lo que cuesta mover."""
from piezas_a import *
from piezas_b import zona,rompible,revisa,LET,ancho
LOSA=['.......','#..#..#','.......','...#...','.......','.#...#.','.......','.......']
SILLAR=['.......','######.','######.','######.','.......','##.####','##.####','##.####']
BALAUSTRE=['#######','#######','.......','.#####.','..###..','..#.#..','.##.##.','.#...#.','.#...#.','.##.##.','..#.#..','..###..','.#####.','.......','#######','#######','.#####.','#######']
BOLA=['    ######    ','   ########   ','  ##########  ','  ##########  ','  ##########  ','  ##.#######  ','   ##..####   ','    ######    ','    ......    ','     ####     ','##############','##############','..............']
BOMBILLAS=['#######','#######','...#...','..###..','..###..','...#...']
FAROL=['#..#..#','#######','.......','#######','#.###.#','.#.#.#.','.#.#.#.','..#.#..','..###..','...#...']
ESCAMA=['#.....#','##...##','.#####.','...#...','#..#..#','###.###']
PUNTILLA=['#######','.......','#.###.#','.#.#.#.','..#.#..','...#...']
FORJA=['#######','#######','.......','##.#.##','..###..','.#.#.#.','.#.#.#.','..###..','##.#.##','.......','#######']
CHORRO=['.###...','#...#..','#....#.','#....#.','#......','#.....#','#......','#.....#','#......','#......','#......','##.....']
LANZAS=['...#...','..###..','..###..','...#...','#######','#######','...#...','.#####.','...#...']+['...#...']*25+['#######','...#...','...#...','...#...','...#...','#######']
PAPELERA=['   ##    ##   ','  #..#.##..#  ','  #...#....#  ',' ############ ',' ############ ',' ............ ',' #.##.##.##.# ',' #.##.##.##.# ',' #.##.##.##.# ',' ############ ',' ............ ',' #.##.##.##.# ',' #.##.##.##.# ',' #.##.##.##.# ',' ############ ','  ..........  ','   ########   ']
CRIO=['#.....#','#.....#','#.###.#','#######','.#...#.','.##.##.','..###..','.#####.','..###..','..###..','..###..','..###..','..#.##.','..#..##','.##....']
PESCADERA=['   # #   # # #   ','   ###  ## ###   ',' ############### ',' #.#.#.#.#.#.#.# ','  #############  ','   ...........   ','     .#####. ##  ','    .#######.##  ','    .#.###.#.##  ','    .#######.##  ','     .#####.##   ','      .###.##    ','    ##########   ','   ##########    ','  ##.######.     ','  ##.#####.      ','  ##.#####.      ','  .########.     ','   .######.      ','    .......      ','    #######.     ','   #########.    ','   ###.#####.    ','   ###.###.##.   ','  ####.###.###   ','  ###.####.###   ','  ###.####.####  ',' ####.####.####  ',' ###.#####.##### ',' ############### ',' ............... ','    ###   ###    ']
MARINERO=['      #####      ','     #######     ','    #########    ','  #############  ','  .............  ','    .#######.    ','    .#.###.#.    ','    .#######.    ','    .##...##.    ','     .#####.     ','   ...........   ','  .###########.  ',' .#############. ',' .###.#####.###. ',' .###.##.##.###. ',' .###.#####.###. ',' .###.##.##.###. ',' .###.......###. ','  .#####.#####.  ','   ####...####   ','   ####. .####   ','   ####. .####   ','  #####. .#####  ']
def tira(P,x0,x1,y,F):
    """Filas F, de y hacia abajo: periodo 7 anclado al mundo"""
    for i,f in enumerate(F): P.r(x0,y+i,x1,y+i,[f])
def letrero(P,x,y,t):
    """Letras negras de 7 filas"""
    for ch in t: P.s(x,y,[f.replace('.',' ').replace('#','.') for f in LET[ch]]); x+=len(LET[ch][0])+1
def fondo(n):
    f=n.f; F=Pin(f); r=np.random.RandomState(5)
    for _ in range(30): x,y=r.randint(0,280),r.randint(1,46); f[y,x]=1
    F.e(56,8,70,22,1); F.e(60,6,74,20,0)                                                             # luna
    # la otra orilla de la ria: montes y lucecitas
    M=[(0,70),(20,64),(44,58),(66,63),(84,69),(104,66),(126,72)]
    F.p(M+[(126,97),(0,97)],2); F.l(M,6)
    for _ in range(26): x,y=r.randint(0,96),r.randint(74,84); f[y,x]=1
    # el puerto: dos gruas
    def grua(x,y,k):
        F.l([(x,97),(x,y+14)],1); F.l([(x+10*k,97),(x+10*k,y+14)],1); F.l([(x-3*k,y+14),(x+13*k,y+14)],1,2); F.l([(x+2*k,y+30),(x+10*k,y+14)],1); F.l([(x,y+30),(x+10*k,y+30)],1)
        F.l([(x+5*k,y+13),(x+5*k,y+6)],1,2); F.l([(x+5*k,y+6),(x-14*k,y-8)],1); F.l([(x+5*k,y+9),(x-14*k,y-8)],1); F.l([(x-14*k,y-8),(x-14*k,y+12)],1); F.r(x-14*k-1,y+12,x-14*k+1,y+13,1)
    grua(22,44,1); grua(52,50,-1)
    # la Escuela Naval y su torre del reloj
    F.r(100,66,180,97,0); F.p([(96,66),(103,59),(177,59),(184,66)],10); F.r(97,66,183,66,1); F.r(100,67,100,97,1); F.r(180,67,180,97,1); F.r(100,79,180,79,8)
    for x in range(104,178,8): F.r(x,70,x+3,75,1)
    F.c(126,53,154,98,0,1); F.r(125,52,155,53,1); F.e(133,60,147,74,1); F.r(133,67,147,98,1); F.e(135,62,145,72,0); F.r(135,67,145,98,0)
    F.c(131,34,149,52,0,1)
    for x in (135,140,145): F.r(x,37,x,49,1)
    F.r(129,33,151,34,1); F.c(130,18,150,33,0,1); F.e(134,20,146,32,1); F.l([(140,26),(140,22)],0); F.l([(140,26),(143,28)],0)
    F.r(129,17,151,18,1); F.c(134,10,146,17,0,1); F.r(138,11,138,16,1); F.r(142,11,142,16,1); F.e(135,5,145,13,1); F.r(134,10,146,10,1); F.r(134,11,146,13,0); F.r(134,11,134,16,1); F.r(146,11,146,16,1); F.r(138,11,138,16,1); F.r(142,11,142,16,1); F.r(140,0,140,5,1)
    # las casas del pueblo; una, de esquina redonda
    def casa(x0,x1,y,h=9,w=8):
        F.c(x0,y,x1,98,0,1); F.r(x0-1,y,x1+1,y,1)
        for yy in range(y+4,80,h):
            for xx in range(x0+3,x1-3,w): F.r(xx,yy,xx+3,yy+4,1 if r.rand()<.5 else 3)
    casa(204,220,54); casa(262,282,44); casa(222,258,36)
    F.r(222,36,258,36,0); F.p([(222,40),(228,33),(240,30),(252,33),(258,40)],0); F.l([(222,40),(228,33),(240,30),(252,33),(258,40)],1); F.r(222,40,258,40,1)
    niebla(f,80,97,0)
def farola(n,P,x):
    """La de cinco brazos; el reborde del pedestal es el banco"""
    P.r(x-1,40,x+1,99,1)
    for y,w in ((46,3),(60,2),(72,3),(88,3),(96,4)): P.r(x-w,y,x+w,y+1,1); P.r(x-w,y+2,x+w,y+2,0)
    for d,y in ((15,42),(8,34)):
        for s in (-1,1): P.l([(x,y+18),(x+s*d*2//3,y+16),(x+s*d,y+10)],1); P.s(x+s*d-3,y,FAROL)
    P.s(x-3,26,FAROL); P.r(x,36,x,40,1)
    P.p([(x-6,100),(x+6,100),(x+8,113),(x-8,113)],0,1); P.r(x-8,99,x+8,100,1); P.c(x-3,104,x+3,109,0,1)
    P.r(x-21,114,x+20,116,1); P.r(x-19,117,x+18,117,0); P.r(x-14,118,x+13,127,SILLAR); P.r(x-16,125,x+15,127,1); n.rail(x-21,114,x+21,114,BORDE)
def pilar(P,x,y,bola=1):
    """Pilar de granito (14 de ancho), con su bola o con sitio para una farola"""
    P.s(x,y-31 if bola else y-21,BOLA if bola else BOLA[-3:]); P.r(x+1,y-18,x+12,y-1,1); P.c(x+3,y-15,x+10,y-5,1,0); P.r(x,y-3,x+13,y-1,1)
def banco(n,P,x0,x1,y=128):
    """Banco de forja: se desliza por el respaldo"""
    P.r(x0,y-18,x1-1,y-17,1); tira(P,x0+3,x1-4,y-16,['.......','#######','.......','#######','.......']); P.r(x0,y-10,x1-1,y-9,1)
    for x in (x0,x1-7): P.s(x,y-8,['  ###  ','  .#.  ','  .#.  ','  .#.  ','  ###  ',' ##.## ',' #...# ','##...##'])
    for x in (x0+1,x1-3): P.r(x,y-16,x+1,y-9,1)
    n.rail(x0,y-18,x1,y-18,BORDE)
def escalones(n,P,x0,x1):
    """Cuatro peldanyos de piedra sobre la cuesta de 16 puntos"""
    for x in range(x0,x1):
        y=int(round(n.y(x))); P.r(x,y,x,127,1)
        for k in range(116,128,4):
            if y+2<=k: P.r(x,k,x,k,0)
def palco(n,P,cx):
    """Zocalo de silleria (suelo a 112), barandilla, columnas, alero con puntilla y cupula de escamas"""
    mat(n,cx-36,cx+35,SILLAR,2,luz=1); escalones(n,P,cx-80,cx-36); escalones(n,P,cx+36,cx+80)
    for u in range(-42,42):
        y=round(52+13*abs((u+.5)/42)**1.9); P.r(cx+u,y,cx+u,y+1,1); P.r(cx+u,y+2,cx+u,66,ESCAMA); P.r(cx+u,y+2,cx+u,y+2,0)
    for s in (-1,1):                                                                                   # aristas del octogono
        A=[(cx-(s<0)+s*18*t/8,53+12*(t/8)**1.6) for t in range(9)]; P.l([(x-1,y) for x,y in A],0); P.l([(x+1,y) for x,y in A],0); P.l(A,1)
    P.r(cx-42,65,cx+41,66,1); tira(P,cx-42,cx+41,67,PUNTILLA[1:]); P.r(cx-42,73,cx+41,111,0)
    for u in (-22,21): P.r(cx+u,73,cx+u,99,['#','.'])                                                  # las de atras
    P.r(cx-1,73,cx,76,['#.','.#']); P.r(cx-3,77,cx+2,78,1); P.r(cx-2,79,cx+1,81,1)                          # la lampara
    tira(P,cx-36,cx+35,100,FORJA)
    for u in (-34,-12,11,33): P.r(cx+u-1,67,cx+u+1,111,1); P.r(cx+u-2,74,cx+u+2,75,1); P.r(cx+u-2,95,cx+u+2,96,1); P.r(cx+u-2,107,cx+u+2,111,1)
    P.r(cx-1,46,cx,52,1); P.r(cx-2,47,cx+1,48,1)
    n.rail(cx-36,100,cx+36,100)
    for a,b,c,d in ((-42,65,-21,56),(-21,56,0,52),(0,52,21,56),(21,56,42,65)): n.rail(cx+a,b,cx+c,d,BORDE)
def fuente(n,P,x):
    """Pilon redondo con chorros, dos marineros con sueste, la copa y la pescadera"""
    tira(P,x-49,x-22,102,CHORRO); tira(P,x+21,x+48,102,[f[::-1] for f in CHORRO]); P.r(x-56,114,x+55,116,1); P.r(x-55,117,x+54,117,0); P.r(x-54,118,x+53,127,['######.']*3); P.r(x-54,124,x+53,124,0)
    for s in (-1,1):
        for k in range(8): P.r(x+s*(56-k)-(s>0),118+round(10*(1-(1-k/8)**2)**.5),x+s*(56-k)-(s>0),127,0)              # el pilon es redondo
    P.r(x-21,102,x+20,113,0); P.r(x-3,91,x+2,112,1)
    P.s(x-21,90,MARINERO); P.s(x+4,90,MARINERO,True); P.c(x-6,100,x+5,112,1,0)
    P.r(x-21,83,x+20,85,1); P.p([(x-19,86),(x+18,86),(x+9,91),(x-10,91)],['.......','#######']); P.l([(x-19,86),(x-10,91)],1); P.l([(x+18,86),(x+9,91)],1)
    P.s(x-9,51,PESCADERA); n.rail(x-56,114,x+56,114,BORDE); n.rail(x-21,83,x+21,83,BORDE)
def porteria(n,P,x0,x1):
    """Los troncos de los scouts, con un crio colgado"""
    P.r(x0,88,x1-1,93,1); P.r(x0+3,91,x1-4,91,['####..#']); P.r(x0,88,x0,88,0); P.r(x1-1,88,x1-1,88,0)
    for x in (x0,x1-7): P.r(x,94,x+6,127,1); P.r(x+3,98,x+3,124,['#','.','.','.'])
    P.s(x1-14,94,CRIO); P.r(x0+7,94,x0+7,96,1); n.rail(x0,88,x1,88)
def garita(P,x):
    """21 x 56, de silleria y con cupula gallonada"""
    P.r(x+9,72,x+11,74,1); P.p([(x+2,84),(x+4,79),(x+8,75),(x+12,75),(x+16,79),(x+18,84)],1)
    for a,b in ((7,5),(13,15)): P.l([(x+(8 if a<10 else 12),77),(x+b,84)],0)
    P.r(x+10,77,x+10,84,0); P.r(x,85,x+20,86,1); P.r(x+1,87,x+19,87,0); P.r(x+2,88,x+18,91,1); P.r(x+3,89,x+17,90,['#..']); P.r(x+1,92,x+19,92,0)
    P.p([(x+3,93),(x+17,93),(x+19,121),(x+1,121)],1)
    for y in range(97,121,5): P.r(x+2,y,x+18,y,0)
    P.e(x+6,99,x+14,107,0); P.r(x+6,103,x+14,121,0); P.r(x,122,x+20,127,1); P.r(x+1,122,x+19,122,0)
def puerta(n,P,x):
    """Arco entre dos cuerpos de columnas (84 de ancho)"""
    P.r(x,69,x+83,127,1); P.r(x+7,58,x+76,59,1); P.r(x+9,60,x+74,69,1); P.r(x+7,60,x+8,68,0); P.r(x+75,60,x+76,68,0); t='ESCVELA NAVAL'; letrero(P,x+42-ancho(t)//2,61,t)
    P.r(x,77,x+83,77,0); P.r(x+24,69,x+59,127,1); P.r(x,69,x+1,76,0); P.r(x+82,69,x+83,76,0); P.r(x+9,69,x+23,69,0); P.r(x+60,69,x+74,69,0)
    for a in (7,68): P.c(x+a,70,x+a+8,76,1,0)
    P.e(x+23,79,x+60,116,0); P.r(x+23,98,x+60,127,0); P.e(x+25,81,x+58,114,1); P.e(x+27,83,x+56,112,0); P.r(x+25,98,x+58,127,0); P.r(x+25,98,x+26,127,1); P.r(x+57,98,x+58,127,1)
    for a in (0,61):
        P.r(x+a,81,x+a+22,82,0)
        for b in (2,16): P.r(x+a+b-1,83,x+a+b-1,121,0); P.r(x+a+b+5,83,x+a+b+5,121,0); P.r(x+a+b-1,85,x+a+b+5,85,0)
        P.r(x+a+8,83,x+a+14,121,1); P.e(x+a+8,100,x+a+14,106,0); P.r(x+a+8,103,x+a+14,121,0); P.r(x+a,122,x+a+22,122,0)
    P.r(x+34,51,x+49,57,1); P.r(x+36,53,x+47,53,0); P.r(x+36,53,x+36,56,0); P.r(x+47,53,x+47,56,0); n.rail(x+7,58,x+77,58,BORDE)      # el bloque liso, con gato en vez de escudo
FOTO=(602, 45)                                              # esquina de la postal de 140x80 del menu (x en puntos, y en filas de campo)
def crea():
    n=Nivel('LA ALAMEDA',0); n.zonas=[]; n.altos=[]; n.inicio=(100,1); P=Pin(n.b,n.m); fondo(n)
    # ---- suelo
    cuartos(n); C=672; perfil(n,(C-80,BASE),(C-36,112),(C+36,112),(C+80,BASE)); perfil(n,(1156,BASE),(1180,118),(1228,118),(1252,BASE))
    mat(n,0,72,SILLAR); mat(n,1720,1791,SILLAR); mat(n,1156,1252,['.......','..#....','.......','.....#.'])
    # ---- de la farola al palco: la balaustrada, con una guirnalda encima
    banco(n,P,119,189); farola(n,P,252)
    for a,b in ((322,441),(455,C-80),(C+80,868)): tira(P,a,b-1,110,BALAUSTRE); n.rail(a,110,b,110,BORDE)
    for x in (308,441): pilar(P,x,BASE,0); P.r(x+6,70,x+7,109,1); P.r(x+4,106,x+9,109,1); P.r(x+3,77,x+10,77,1); P.s(x+3,60,FAROL)
    tira(P,315,447,78,BOMBILLAS); n.rail(313,78,450,78); pilar(P,868,BASE)
    P.r(C-82,110,C-81,127,1); P.r(C+80,110,C+81,127,1); palco(n,P,C)
    # ---- la fuente y los troncos
    fuente(n,P,966); porteria(n,P,1057,1127)
    # ---- la rotonda
    P.r(1179,110,1227,112,1); P.r(1181,113,1225,117,['#.#.#.#','.......']); n.rail(1178,110,1229,110,BORDE)
    P.p([(1197,109),(1199,91),(1202,84),(1205,81),(1208,88),(1209,109)],0,1); P.l([(1203,87),(1202,95)],1); P.r(1197,104,1209,109,1); P.r(1198,104,1208,104,0)
    # ---- la Escuela Naval
    G=1428; tira(P,1260,G-22,84,LANZAS); tira(P,G+105,1679,84,LANZAS); P.r(1678,84,1679,127,1); n.rail(1260,88,G-21,88); n.rail(G+105,88,1680,88)
    pilar(P,1253,BASE); garita(P,G-21); puerta(n,P,G); garita(P,G+84)
    base(n,LOSA)
    # ---- objetos
    for x,y in ((7,84),(210,BASE),(889,BASE),(1694,BASE),(1771,84)): rompible(n,x,y,PAPELERA)
    for x,y in ((36,46),(402,42),(C,30),(966,47),(1600,55)): n.obj(1,x,y)
    n.obj(3,G+42,50)
    for t,x in (('ALAMEDA ROSALiA DE CASTRO',150),('A BALAUSTRADA',370),('PALCO DA MuSICA',C),('A PEIXEIRA DA FONTE',966),('MONUMENTO AOS SCOUTS',1092),('PORTA DE CARLOS I',1390),('ZONA MILITAR: DISIMULA',1610)): zona(n,t,x,round(n.y(x)))
    return revisa(n)
