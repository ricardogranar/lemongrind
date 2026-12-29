"""Parque 3: EL BALNEARIO. Cerrado y sin agua, de noche frente al mar: piscinas vacias, tobogan, trampolin, casetas y patitos de goma.
La terraza esta a y=100 y el fondo de las piscinas a y=128: por eso aqui todo pasa 28 puntos mas arriba que en los demas."""
from piezas_a import *
Y=100                                                                       # terraza
AZUL=['#######']+['#......']*6                                             # alicatado de las piscinas (7x7)
OBRA=['.......','..#....','.......','.......','.......','.....#.','.......','.......']                        # hormigon cortado
CASETA=['####...']
PATO=['     ....     ','    .####.    ','   .##.###.   ','  ..######.   ',' .........    ','   .#####.  . ',' ...####.....#',' .##########..','.############.','.##..#####..#.','.###.....####.',' .##########. ','  ..........  ']
ZONAS=['LA CORCHERA SECA','SIN SOCORRISTA','TOBOGaN AL REVeS','SALTO DE TRAMPOLIN','LAS CASETAS','LA OLA DE AZULEJO','TINA TERMAL']
def fondo(n):
    f=n.f; F=Pin(f); r=np.random.RandomState(7); HZ=66
    for _ in range(60): x,y=r.randint(0,280),r.randint(0,56); F.r(x,y,x,y)
    for x,y in ((100,14),(116,30),(232,12)): F.l([(x-2,y),(x+2,y)]); F.l([(x,y-2),(x,y+2)])
    F.e(140,8,168,36,1); F.e(133,4,159,30,0)                                  # luna creciente
    for x,y,w in ((150,42,60),(166,45,46),(184,22,40),(196,25,28),(92,28,30)): F.r(x,y,x+w,y); F.r(x+6,y+1,x+w-10,y+1,[ '##.'])
    F.r(0,HZ,279,97,0); F.r(0,HZ,279,HZ)                                     # mar con el reguero de la luna
    for y in range(HZ+2,97,2):
        d=y-HZ
        for _ in range(3+d//2): x=int(156+r.normal()*(6+d*.7)); w=r.randint(2,4+d//3); F.r(x-w,y,x+w,y)
        for _ in range(3): x=r.randint(0,276); F.r(x,y,x+r.randint(2,7),y)
    for x,h in ((184,9),(209,6)): F.p([(x-7,HZ-1),(x+7,HZ-1),(x+9,HZ-4),(x-9,HZ-4)],0,1); F.l([(x,HZ-4),(x,HZ-4-h)]); F.p([(x+1,HZ-5),(x+1,HZ-4-h),(x+6,HZ-5)],1)     # barcas
    # acantilado con faro
    F.p([(226,97),(230,74),(238,70),(246,60),(262,56),(279,54),(279,97)],0); F.l([(226,97),(230,74),(238,70),(246,60),(262,56),(279,54)])
    for _ in range(60):
        x,y=r.randint(232,280),r.randint(58,97)
        if y>54+max(0,(262-x)*.6)+3: F.l([(x,y),(x+3,y+2)])
    F.p([(256,57),(258,26),(266,26),(268,57)],1); F.r(258,33,267,37,0); F.r(257,45,268,50,0); F.r(255,24,269,25); F.c(258,17,266,24,0,1); F.r(261,19,263,22); F.p([(257,16),(267,16),(262,11)],1)
    for a,b in ((-6,-13),(2,8)):                                             # haz de luz
        q,x,y=F._d([(257,20),(150,20+a*3),(150,20+b*3)] if a<0 else [(267,20),(279,18),(279,24)],lambda d,Q:d.polygon(Q,1)); F._p(q,x,y,3 if a<0 else 6)
    # el hotel del balneario, con sus cupulas (a la izquierda de donde suele ir el patinador: x=80-115)
    F.r(0,42,76,97,0); F.l([(0,42),(76,42),(76,97)]); F.r(0,44,76,44); F.r(0,58,76,58); F.r(0,60,76,60,['#.'])
    for x0,x1,y in ((58,80,34),(12,44,30)):
        F.r(x0,y,x1,97,0); F.l([(x0,97),(x0,y),(x1,y),(x1,97)]); F.r(x0-2,y,x1+2,y+1); F.r(x0,58,x1,58); F.r(x0,60,x1,60,['#.'])
        w=(x1-x0)//2; cx=(x0+x1)//2; bola(f,cx,y-1,w-1,.5,-.4,.05); F.r(x0,y+2,x1,y+4,0); F.a(cx-w+1,y-w,cx+w-1,y+w-2,180,360); F.r(x0,y,x1,y+1); F.l([(cx,y-w),(cx,y-w-6)]); F.r(cx-1,y-w-3,cx+1,y-w-3)
        F.r(x0+1,y+2,x1-1,57,0)
        for x in range(x0+3,x1-4,8 if x1-x0<30 else 9): F.r(x,y+8,x+4,55,(x//3)%2 or 0); F.a(x,y+6,x+4,y+10,180,360); F.l([(x,y+8),(x,55),(x+4,55),(x+4,y+8)])
    for x in (2,47,53): F.c(x,47,x+3,54,x==47,1)
    for x0 in range(2,76,12): F.r(x0,66,x0+7,94,0 if x0%36!=2 else 1); F.a(x0,62,x0+7,70,180,360); F.l([(x0,66),(x0,94)]); F.l([(x0+7,66),(x0+7,94)])
    # palmeras
    for x,y,k in ((128,50,1),(138,59,-1),(222,50,-1)):
        F.l([(x-4*k,97),(x-2*k,75),(x,y)],1,2)
        for dx,dy in ((-14,5),(-11,-4),(-4,-9),(5,-8),(12,-3),(14,6),(7,11),(-8,11)):
            F.l([(x,y),(x+dx*.6,y+dy*.6-3),(x+dx,y+dy)]); F.l([(x,y+1),(x+dx*.6,y+dy*.6-1),(x+dx,y+dy+1)],[ '#.','.#'])
        F.r(x-1,y+2,x+2,y+3)
    niebla(f,78,98,0)
def corchera(n,P,x0,x1,y):
    """Cuerda de flotadores tendida: rail"""
    P.r(x0,y,x1-1,y); P.r(x0,y+1,x1-1,y+1,['.#####.']); P.r(x0,y+2,x1-1,y+2,['.#...#.']); P.r(x0,y+3,x1-1,y+3,['..###..']); n.rail(x0,y,x1,y)
def piscina(n,P,x0,x1,h,l=36,l1=None):
    """Vaso de x0 a x1 y h de hondo, con las paredes en cuesta (se entra y se sale rodando)"""
    perfil(n,(x0,Y),(x0+l,Y+h),(x1-(l1 or l),Y+h),(x1,Y))
    P.r(x0,Y,x1-1,BASE-1,AZUL); P.r(x0,Y,x1-1,Y+1,0)
def escalerilla(P,x,h):
    """Escalerilla de piscina"""
    for q in (0,7): P.a(x+q-3,Y-9,x+q+3,Y-1,180,360); P.r(x+q-3,Y-5,x+q-3,Y-1); P.r(x+q+3,Y-5,x+q+3,Y+h)
    for y in range(Y+3,Y+h,5): P.r(x+3,y,x+10,y)
def crea():
    n=Nivel('EL BALNEARIO'); n.zonas=ZONAS; P=Pin(n.b,n.m); n.inicio=(92,1); fondo(n); n.g[:]=Y
    # ---- terreno
    cuartos(n,56,yb=Y); piscina(n,P,240,400,16,40); piscina(n,P,504,812,28,72,36); piscina(n,P,968,1120,28,32,72); loma(n,1288,1400,20,Y); piscina(n,P,1500,1608,14,28)
    # ---- detras: torre con garita y palanca, casetas, barra
    P.r(868,76,937,99,['#......','#......','#..#...','#......']); P.r(868,76,868,99); P.r(937,78,937,99)
    P.r(854,76,965,77); P.r(854,78,867,Y-1,0); P.r(868,78,937,79,['#.#.#.#']); P.r(868,80,937,80); n.rail(854,76,966,76,BORDE); P.r(938,78,965,Y-1,0)
    P.r(924,26,937,75,0); P.c(924,28,937,75,0,1); P.r(924,26,937,27); P.r(925,30,936,38,1); P.t(926,32,'SOS',0); P.r(924,40,937,40)                        # garita
    P.c(927,44,934,56,1,1); P.r(930,44,930,56,0); P.r(927,50,934,50,0); P.r(928,63,933,75,1)
    P.r(1148,64,1245,99,CASETA); P.r(1148,64,1245,65); P.r(1148,66,1245,67,0); P.r(1148,68,1245,69); P.r(1148,70,1245,71,['#....##']); P.r(1148,72,1245,72,['.#..#..'])      # el tejado, a 36 del suelo: lo de encima no se rompe de un cabezazo al pasar por debajo
    P.r(1148,69,1148,99); P.r(1245,69,1245,99); n.rail(1148,64,1246,64,BORDE)
    # ---- suelo y materiales
    base(n,OBRA)
    M=lambda x0,x1:mat(n,x0,x1,OBRA)
    M(72,1720); mat(n,1288,1400,AZUL,2,Y+1)
    for a,b in ((0,72),(1720,1791)): mat(n,a,b,AZUL,2,Y-1); P.r(a,Y,b,BASE-1,OBRA)
    for x in range(56,1737):                                                                                          # el pie de los tubos, hasta la terraza
        if (x<72 or x>1719) and round(n.y(x))>=Y: P.r(x,Y,x,Y+1)
    for a,b in ((72,239),(401,503),(813,967),(1121,1499),(1609,1719)): P.r(a,Y+2,b,Y+4,['.#####.']); P.r(a,Y+5,b,Y+5)
    # ---- cosas
    barra(n,P,119,88,189,88,BORDE); P.r(119,90,189,99,['.......','.##.##.','.#...#.','...#...','.#...#.','.##.##.','.......']); P.r(119,90,119,99); P.r(189,90,189,99)
    corchera(n,P,245,399,Y); escalerilla(P,256,12)
    corchera(n,P,518,644,Y); corchera(n,P,686,798,Y);
    P.r(571,104,640,120,0); P.c(573,105,638,119); P.t(577,108,'SIN AGUA',1,2); escalerilla(P,670,20)                        # la chapa del cartel, con su marco, y la escalerilla
    P.l([(413,90),(441,90),(455,82)],1,2); P.r(413,92,452,92); n.rail(413,90,442,90,BORDE)                                       # tumbona
    for x in (418,446): P.l([(x,92),(x-4,99)]); P.l([(x,92),(x+4,99)])
    for x in (798,819,840): y=int(116-(x-784)*36/70); P.r(x,y,x+1,Y-1 if x>811 else BASE-1)                                   # tobogan
    q=[(784,114),(853,77)]; P.p(q+[(853,82),(784,119)],0); P.l(q,1,2); P.l([(a,b+4) for a,b in q]); P.l([(a,b+5) for a,b in q]); n.rail(784,114,853,78)
    barra(n,P,1078,88,1126,88,BORDE); P.r(1121,90,1126,99); P.p([(1106,90),(1114,90),(1110,96)],1); P.l([(1110,96),(1121,99)])        # palanca baja
    corchera(n,P,994,1057,112)
    P.r(1155,89,1239,93,0); barra(n,P,1155,90,1239,90,BORDE)
    barra(n,P,1407,86,1491,86,RAIL); P.r(1407,88,1490,99,['...#...']); P.r(1407,98,1490,98)
    barra(n,P,1512,98,1596,98,RAIL); P.r(1512,100,1596,101); P.r(1512,96,1514,103); P.r(1594,96,1596,103)
    for x in (1554,):                                                                                                 # vapor
        for k in range(5): P.r(x+(k&1),94-k*4,x+(k&1),96-k*4)
    barra(n,P,1646,86,1702,86,BORDE); P.r(1648,88,1700,99,['#...#..','.#.#...','..#....','.#.#...']); P.r(1648,88,1648,99); P.r(1700,88,1700,99); P.r(1649,89,1699,90,0)
    for c,y in ((29,Y),(66,Y),(232,Y),(176,64),(0,56)): romper(n,P,c,PATO,y)                                             # el cuarto, en el tejado de las casetas; el quinto, en lo alto del tubo
    for x,y in ((320,114),(1034,60),(1344,44),(806,52),(1752,22)): n.obj(1,x,y)
    n.obj(3,931,26)
    for i,(x,y) in enumerate(((320,Y),(664,Y),(819,94),(1034,76),(1197,64),(1344,80),(1554,98))): n.obj(4,x,y,i)
    return n
