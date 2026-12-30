"""MOLLABAO, de noche: el skatepark de debajo del puente de la autopista. El tablero doble con su rendija de luz va en el fondo, que no se mueve (son rayas
iguales a lo ancho: parece que acompaña); los porticos de dos patas, en el mundo. De izquierda a derecha: las pistas viejas con su quarter gigante, el circuito
de educacion vial, la pista de granito, un coche mal aparcado y, contra la ultima pata, lo que queda del DIY.
Una pata de arriba abajo cuesta 1.000 ciclos por cada columna distinta: por eso cada portico lleva un mural y la otra pata, el hueco y lo que tenga delante se
repiten cada 7 puntos (columnas iguales, scroll gratis). Entre porticos, lo mismo: canto liso y pocas patas."""
from piezas_a import *
from piezas_b import LET
TECHO=38                                                                    # aqui acaba el tablero y empiezan los porticos
PISTA=['.......','...#...','.......','.......']+['.......','.......','...#...','.#...#.','#.###.#','#######','#######','#.###.#','.#...#.','...#...']      # filas 140-143 y 130-139: la raya de luz de la rendija, en el suelo
GRANITO=['...#...','.......','.....#.','.#.....']
CHAPA=['.......','.#...#.','.......','...#...']
LADRILLO=['.......','.......','.......','#######','...#...','...#...','...#...','#######']
LITRONA=['  ##          ','  ##     ##   ','  ..     ##   ','  ##     ..   ','  ##     ##   ',' ####    ##   ',' #..#   ####  ','#....#  #..#  ','#....# #....# ','###### #....# ','###### ###### ','#.##.# ###### ','###### #.##.# ','###### ###### ','#....# ###### ','#....# #....# ','###### ###### ']
ZONAS=['PISTAS VIEJAS DE MOLLABAO','TeTANOS INCLUIDO','EDUCACIoN VIAL','CEDA EL PASO AL PATiN','SUSPENSO EN ROTONDAS','TEMPORAL DESDE 2017','GRANITO DEL PAiS','APARCA COMO PUEDAS','RESTOS DEL DIY']
def fondo(n):
    """Tablero doble arriba y, por debajo, la ria a poniente: Lourizan a la izquierda y la pila en V"""
    f=n.f; F=Pin(f); r=np.random.RandomState(5); HZ=80
    F.r(0,13,279,17)
    for y,t in ((4,'#...#..'),(7,'.#.#.#.'),(9,'###.###'),(11,'#######'),(19,'#######'),(21,'###.###'),(23,'.#.#.#.'),(26,'#...#..')): F.r(0,y,279,y,[t])
    F.r(0,TECHO-3,279,TECHO-1)
    for _ in range(24): x,y=r.randint(0,280),r.randint(39,64); F.r(x,y,x,y)
    # luna baja y su reguero
    F.e(139,50,157,68,1); F.r(134,60,150,60,0); F.r(146,64,162,64,0)
    # monte y orilla
    M=[(0,74),(18,70),(40,72),(66,68),(88,73),(112,76),(140,77),(170,76),(196,73),(222,74),(252,69),(279,71)]
    F.p([(0,HZ)]+M+[(279,HZ)],0); F.l(M); F.r(0,HZ,279,97,0); F.r(0,HZ,279,HZ)
    for y,w in ((82,9),(84,5),(86,11),(88,6),(90,9),(92,4),(94,6)): F.r(148-w,y,148+w,y)
    for y,x,w in ((83,20,14),(86,66,10),(89,30,20),(84,186,12),(88,262,12),(92,196,10),(93,60,14)): F.r(x,y,x+w,y)
    # Lourizan: el bloque alto, las naves y las dos chimeneas con su penacho
    F.c(14,58,28,HZ,0,1)
    for y in range(61,78,4): F.r(17,y,25,y,['#.'])
    F.c(4,70,40,HZ,0,1); F.c(60,71,84,HZ,0,1); F.r(63,75,81,75,['##..'])
    for x,y in ((45,49),(55,54)):
        F.p([(x-3,HZ),(x-2,y),(x+2,y),(x+3,HZ)],0,1); F.r(x-1,y+1,x+1,HZ-1,1)
        for k in (4,10): F.r(x-2,y+k,x+2,y+k+2,0)
    for x,y,a,b,g in ((47,45,3,2,10),(52,43,5,3,9),(61,42,7,3,8),(73,42,9,3,6),(88,43,11,3,4),(104,44,11,2,3)): F.e(x-a,y-b,x+a,y+b,g)
    # la pila en V
    for s in (-1,1): F.p([(240+s*3,86),(240+s*26,TECHO),(240+s*38,TECHO),(240+s*10,86)],0,1); F.p([(240+s*5,86),(240+s*30,TECHO),(240+s*34,TECHO),(240+s*7,86)],1)
    F.r(198,TECHO,279,TECHO+1); F.r(208,TECHO+2,272,TECHO+2)
    F.c(228,86,252,91,1,1); F.r(224,93,256,93)
    niebla(f,86,99,0)
# ---- murales: x = canto izquierdo de la pata (28 de ancho)
def bestia(P,x):
    """Bicho negro y peludo, con cuernos"""
    for s in (0,1):
        q=lambda a:x+(27-a if s else a)
        P.p([(q(6),66),(q(2),60),(q(1),50),(q(4),55),(q(9),60),(q(11),64)],1,0)
    pel=[(4,70),(1,68),(4,75),(0,76),(4,82),(0,85),(3,90),(0,95),(3,99),(0,105),(3,109),(0,116),(3,120),(1,127)]
    P.p([(x+13,61),(x+9,64),(x+6,63)]+[(x+a,y) for a,y in pel]+[(x+27-a,y) for a,y in pel[::-1]]+[(x+21,63),(x+18,64),(x+14,61)],0)
    for a in (8,19): P.e(x+a-3,70,x+a+3,77,1); P.r(x+a,73,x+a+1,75,0)
    P.p([(x+4,81),(x+23,81),(x+20,92),(x+7,92)],1)
    for k in range(5): P.p([(x+4+k*4,81),(x+7+k*4,81),(x+5+k*4,86)],0)
    P.r(x+8,88,x+19,91,0)
    for k in (9,13,17): P.p([(x+k,91),(x+k+2,91),(x+k+1,88)],1)
    for a,y in ((7,98),(13,96),(19,99),(10,106),(17,107),(6,113),(21,112),(13,116)): P.l([(x+a,y),(x+a+1,y+4)],1)
def risa(P,x):
    """El del tupe, todo dientes, asomado a la plataforma del DIY"""
    P.p([(x+3,64),(x+1,56),(x+5,49),(x+14,47),(x+24,49),(x+27,55),(x+24,60),(x+25,66),(x+21,60),(x+10,58),(x+5,66)],0); P.l([(x+6,55),(x+13,51),(x+21,53)],1); P.l([(x+10,55),(x+17,54)],1)
    P.l([(x+3,64),(x+3,82),(x+7,91)],0,2); P.l([(x+25,64),(x+25,82),(x+21,91)],0,2)
    for a in (8,18): P.l([(x+a-2,65),(x+a+3,64)],0,2); P.e(x+a-2,68,x+a+2,74,0); P.r(x+a,69,x+a,70,1)
    P.l([(x+14,70),(x+16,76),(x+13,77)],0)
    P.p([(x+5,79),(x+23,79),(x+20,88),(x+14,90),(x+8,88)],1,0); P.l([(x+5,84),(x+22,84)],0)
    for k in range(8,23,3): P.r(x+k,80,x+k,88,0)
def pulpo(P,x):
    """Pulpo a la feria, version pilar"""
    P.e(x+3,46,x+24,74,0); P.r(x+6,66,x+21,82,0)
    for a in (9,18): P.e(x+a-3,66,x+a+3,73,1); P.r(x+a-1,69,x+a+1,70,0)
    P.a(x+10,72,x+17,78,20,160,1); P.l([(x+8,53),(x+11,50)],1); P.r(x+7,56,x+7,58,1)
    for T in ([(8,78),(2,88),(3,100),(8,108),(5,118),(1,121)],[(12,80),(10,94),(14,106),(11,118),(14,127)],[(16,80),(18,92),(15,104),(19,116),(22,127)],[(20,78),(26,86),(24,97),(20,104),(25,113),(27,121)]):
        P.l([(x+a,y) for a,y in T],0,5)
        for (a,y),(b,z) in zip(T,T[1:]): P.r(x+(a+b)//2,(y+z)//2,x+(a+b)//2+1,(y+z)//2+1,1)
def ovni(P,x):
    """Se llevan una vaca"""
    P.r(x,TECHO,x+27,127,0); P.e(x+8,48,x+19,58,1); P.e(x+1,52,x+26,61,1,0); P.r(x+10,50,x+12,51,0); P.r(x+15,50,x+17,51,0)
    for k in (5,12,19): P.r(x+k,56,x+k+2,57,0)
    P.p([(x+9,63),(x+18,63),(x+27,127),(x,127)],3)
    P.p([(x+5,80),(x+20,78),(x+22,88),(x+6,90)],1); P.r(x+7,89,x+8,95,1); P.r(x+11,90,x+12,96,1); P.r(x+17,88,x+18,94,1); P.r(x+20,87,x+21,93,1)
    P.p([(x+18,72),(x+25,74),(x+26,80),(x+20,82)],1); P.l([(x+19,72),(x+17,69)],1); P.l([(x+24,73),(x+26,70)],1); P.r(x+21,76,x+21,77,0); P.r(x+24,77,x+24,77,0)
    P.e(x+8,81,x+12,86,0); P.e(x+15,83,x+18,87,0); P.l([(x+5,81),(x+2,86),(x+3,90)],1)
def limon(P,x):
    """El limon de la casa, con gafas y en tabla"""
    P.r(x,TECHO,x+27,127,0); P.e(x+2,60,x+25,91,1); P.p([(x+10,62),(x+12,57),(x+16,57),(x+18,62)],1); P.p([(x+10,89),(x+13,94),(x+15,94),(x+18,89)],1)
    P.l([(x+14,57),(x+15,53)],1,2); P.p([(x+15,55),(x+19,50),(x+26,50),(x+23,55)],1); P.l([(x+17,54),(x+23,51)],0)
    P.r(x+4,69,x+23,69,0); P.p([(x+4,69),(x+12,69),(x+11,75),(x+6,75)],0); P.p([(x+15,69),(x+23,69),(x+21,75),(x+16,75)],0); P.l([(x+6,73),(x+9,70)],1); P.l([(x+17,73),(x+20,70)],1)
    P.a(x+7,72,x+20,86,20,160,0,2)
    for a,y in ((8,65),(13,63),(19,65),(5,80),(22,81),(10,89),(17,88),(21,77)): P.r(x+a,y,x+a,y,0)
    P.l([(x+4,82),(x,89)],1,2); P.l([(x+23,81),(x+27,73)],1,2); P.l([(x+11,93),(x+8,106)],1,3); P.l([(x+17,93),(x+20,106)],1,3)
    P.l([(x+1,105),(x+4,108),(x+23,108),(x+26,105)],1,2); P.e(x+5,110,x+9,114,1); P.e(x+18,110,x+22,114,1)
def pintada(P,x,y,t,kx=1,ky=2):
    """Letras a brocha, con su sombra"""
    for ch in t:
        g=np.array([[q=='#' for q in f] for f in LET[ch]]).repeat(ky,0).repeat(kx,1); h,w=g.shape; m=np.zeros((h+2,w+2),bool)
        for a in range(3):
            for b in range(3): m[a:a+h,b:b+w]|=g
        P._p(m,x-1,y-1,0); P._p(g,x,y,1); x+=w+kx
# ---- porticos
def friso(*F):
    """Columna de 144 filas y 7 puntos: F = (fila, dibujo) sobre hormigon con chorretones"""
    t=['#######']*144
    for y in range(TECHO+9,TECHO+21): t[y]='###.###' if y<TECHO+16 else '.######'
    for y,d in F:
        for k,q in enumerate(d.split('/')): t[y+k]=q
    return t
SUCIO='#.###.#/.#.#.#./#.#.#.#/.#...#./#...#../..#...#/......./.#...#./......./...#...'+'/......./.....#./......./.#.....'*5     # el pie de la pata, a oscuras
CASA='###.###/##...##/#.....#/......./#.###.#/#.#.#.#/#.###.#/#.....#'; GENTE='##...##/##...##/###.###/......./##...##/#.....#/##.#.##/##.#.##'; ARBOL='##...##/#.....#/#.....#/##...##/###.###/###.###'
AUTO='##...##/#.#.#.#/......./......./#.###.#'; CALAVERA='##...##/#.....#/#.#.#.#/#.....#/##...##/##.#.##'; PEZ='##..##./#....#./.#...../#....#./##..##.'; PLATO='###.###/##...##/.#.#.#./#.....#'
LIMA='##...##/#.....#/......./......./#.....#/##...##/###.###'; R='.......'; RAYAS='/'.join(('####...'*3)[k%7:k%7+7] for k in range(14))
HUESOS=friso((70,R),(72,CALAVERA),(80,CALAVERA),(88,R),(98,SUCIO)); SARDINAS=friso((68,R),(71,PEZ),(78,PEZ),(85,R),(98,SUCIO)); PLATILLOS=friso((66,R),(69,PLATO),(75,PLATO),(81,PLATO),(87,R),(98,SUCIO))
PARVULOS=friso((58,CASA),(67,R),(71,ARBOL),(78,R),(82,GENTE),(91,R),(95,AUTO),(101,R),(104,SUCIO)); LIMAS=friso((66,R),(69,LIMA),(77,LIMA),(85,R),(92,R),(94,RAYAS),(109,R),(110,SUCIO[80:]))
def pata(P,x,m,y1=BASE-1):
    """Pata de 28: m = friso, o mural con toda la pata para el"""
    if isinstance(m,list): P.r(x,TECHO,x+27,y1,m); return
    P.r(x,TECHO,x+27,y1,1)
    for a,h in ((3,5),(5,3),(12,7),(20,4),(22,6)): P.r(x+a,TECHO+9,x+a,TECHO+9+h,0)
    m(P,x)
def portico(P,x,a,b):
    """Dos patas de 28, 35 de hueco y la viga"""
    P.r(x,TECHO,x+90,BASE-1,0); pata(P,x,a); pata(P,x+63,b); P.r(x,TECHO,x+90,TECHO+7,1); P.r(x,TECHO+8,x+90,TECHO+8,0)
def panel(n,P,x,w,y=100):
    """La valla de chapa perforada, asomando por detras"""
    P.r(x,y,x+w-1,BASE-1,CHAPA); P.r(x,y,x+w-1,y); P.r(x,y+1,x+w-1,y+2,0); P.r(x,BASE-6,x+w-1,BASE-6); n.rail(x,y,x+w,y,BORDE)
# ---- piezas de la pista: x0 multiplo de 7 y c columnas de largo
def banco(n,P,x0,c,y):
    """Losa de granito sobre tres apoyos"""
    x1=x0+7*c-1; P.r(x0,y,x1,y+5,1); P.r(x0,y+4,x1,y+4,['..#....'])
    for x in (x0,x0+c//2*7,x1-6): P.r(x,y+7,x+6,BASE-1,['#######','##.####','#######','####.##'])
    n.rail(x0,y,x1+1,y,BORDE)
def tubo(n,P,x0,c,y):
    """Rail negro redondo de tres patas"""
    x1=x0+7*c-1; P.r(x0,y,x1,y+4,1); P.r(x0+1,y+2,x1-1,y+3,0)
    for x in (x0+2,x0+c//2*7+2,x1-4): P.r(x,y+5,x+2,BASE-1); P.r(x+1,y+5,x+1,BASE-3,0); P.r(x-2,BASE-2,x+4,BASE-1)
    n.rail(x0,y,x1+1,y)
def bloque(n,P,x0,c,y,t=GRANITO):
    x1=x0+7*c-1; P.r(x0,y,x1,BASE-1,t); P.r(x0,y,x1,y+2); n.rail(x0,y,x1+1,y,BORDE)
def poyo(n,P,x0,x1,h,c):
    """Escalon bajo: se sube y se baja rodando"""
    n.suelo(x0,BASE-h,x1,BASE-h); n.g[x0//CEL-1]=n.g[x1//CEL+1]=BASE; n.muros|={x0//CEL-1,x1//CEL}; P.r(x0,BASE-h,x1-1,BASE-1,c); P.r(x0,BASE-h,x1-1,BASE-h+1); n.rail(x0,BASE-h,x1,BASE-h,BORDE)
def caseta(n,P,x):
    """La del circuito: bloque y tejado de teja. 9 columnas"""
    P.p([(x,108),(x+12,98),(x+50,98),(x+62,108)],['#.#.###','#.#.###','#.#.###','.#.....']); P.l([(x,108),(x+12,98)]); P.l([(x+50,98),(x+62,108)]); P.r(x+12,98,x+50,99); P.r(x,108,x+62,109)
    P.r(x+4,110,x+58,BASE-1,LADRILLO); P.r(x+4,110,x+4,BASE-1); P.r(x+58,110,x+58,BASE-1); P.c(x+10,112,x+21,BASE-1,0,1); P.r(x+18,119,x+19,120)
    P.c(x+31,112,x+51,121,0,1); P.r(x+41,112,x+41,121); P.r(x+29,122,x+53,122); n.rail(x+9,98,x+54,98,BORDE)
def coche(P,o):
    """Utilitario mal aparcado; se patina por encima. 72 de largo desde el parachoques"""
    q=lambda *L:[(x+o,y) for x,y in L]
    P.p(q((0,114),(8,113),(28,103),(48,103),(68,113),(72,115),(72,123),(0,123)),5,1); P.p(q((13,112),(28,105),(35,105),(35,112)),0,1); P.p(q((38,105),(48,105),(62,112),(38,112)),0,1)
    P.r(o+36,113,o+36,122); P.r(o+40,115,o+44,115)
    for x in (13,58): P.e(o+x-8,115,o+x+8,131,0); P.e(o+x-6,117,o+x+6,129,1); P.e(o+x-3,120,o+x+3,126,0)
    P.e(o+66,115,o+72,120,1); P.r(o,115,o+2,118,1); P.r(o-2,122,o+4,124,1); P.r(o+68,122,o+74,124,1)
FOTO=(100, 14)                                              # esquina de la postal de 140x80 del menu (x en puntos, y en filas de campo)
def crea():
    n=Nivel('MOLLABAO'); n.zonas=ZONAS; P=Pin(n.b,n.m); n.inicio=(14,1); fondo(n); sur=lambda x:int(round(n.y(x)))
    # ---- terreno: quarter gigante a la izquierda, transicion del DIY a la derecha
    n.suelo(0,72,28,72); n.curva(28,76,BASE,72,-1); n.curva(1708,1756,BASE,92,1); n.suelo(1756,92,W-1,92); n.g[-1]=92
    perfil(n,(276,BASE),(320,107),(372,107),(420,BASE)); perfil(n,(680,BASE),(712,116),(816,116),(848,BASE))
    perfil(n,(1584,BASE),(1612,113),(1620,112),(1640,102),(1660,102),(1680,112),(1684,113),(1708,BASE))
    # ---- porticos y lo que tienen entre las patas
    portico(P,133,bestia,HUESOS); portico(P,434,pulpo,SARDINAS); portico(P,721,PARVULOS,PARVULOS); portico(P,1085,ovni,PLATILLOS); portico(P,1372,limon,LIMAS)
    pata(P,1764,risa); P.r(1764,TECHO,1791,TECHO+7,1); P.r(1764,TECHO+8,1791,TECHO+8,0)
    P.r(147,114,195,127,GRANITO); P.r(147,114,195,116); n.rail(147,114,196,114,BORDE)                                 # murete
    P.r(434,117,524,127,['.#####.','.#####.','.#####.','.#.###.','.#####.','.###.#.']); P.r(434,115,524,115,['..###..']); P.r(434,116,524,116,['.#####.']); n.rail(434,115,525,115,BORDE)     # troncos clavados
    panel(n,P,1113,35); panel(n,P,1400,35); P.r(1386,114,1434,127,GRANITO); P.r(1386,114,1434,116); n.rail(1386,114,1435,114,BORDE)
    # ---- pistas viejas
    mat(n,0,76,CHAPA,3); P.r(0,58,27,71,['#......']); P.r(0,57,27,58); P.r(0,64,27,64); pintada(P,2,108,'MOLLABAO')
    mat(n,276,420,0,3)
    for x in range(287,420,14):
        y=sur(x)+5
        if y<BASE-3 and not 316<=x<=372: P.r(x,y,x+1,BASE-1)
    P.r(322,112,370,112); P.r(322,113,370,127,['...#...']); P.r(322,93,370,94); P.r(322,95,370,106,['...#...']); n.rail(322,93,371,93)
    # ---- educacion vial
    poyo(n,P,588,672,6,['####...'])
    P.r(643,90,644,121); P.e(637,76,650,89,1); P.r(639,81,648,84,0)                                                    # direccion prohibida
    for x in range(680,849): y=sur(x); P.r(x,y,x,BASE-1,['####...']); P.r(x,y+2,x,min(BASE-1,y+4),0) if y+2<BASE else None; P.r(x,y,x,min(BASE-1,y+1))
    P.r(909,90,911,127); P.r(903,64,916,90,0); P.c(904,64,916,89,0,1); P.r(906,62,914,63)
    for y,c in ((66,0),(74,0),(82,1)): P.e(907,y,913,y+6,c,1)
    caseta(n,P,917)
    # ---- la pista
    poyo(n,P,1088,1176,6,GRANITO); banco(n,P,1190,11,114); tubo(n,P,1295,9,112); bloque(n,P,1477,8,118); bloque(n,P,1533,4,106)
    # ---- aparcamiento y DIY
    rampa(n,1584,1611); rampa(n,1684,1707); mat(n,1612,1683,0); coche(P,1612)
    P.r(1624,94,1672,96); P.r(1625,96,1671,96,0); n.rail(1624,94,1673,94,BORDE); P.r(1642,97,1643,101); P.r(1656,97,1657,101)
    mat(n,1708,1791,CHAPA,3); pintada(P,1753,103,'DIY',3,3)
    base(n,PISTA)
    for c in (17,77,153,182,224): romper(n,P,c,LITRONA)
    for x,y in ((40,36),(346,58),(766,62),(1417,68),(1746,52)): n.obj(1,x,y)
    n.obj(3,910,62)
    for i,(x,y) in enumerate(((60,96),(346,107),(630,122),(766,116),(946,128),(1130,122),(1228,128),(1650,102),(1736,110))): n.obj(4,x,y,i)
    return n
