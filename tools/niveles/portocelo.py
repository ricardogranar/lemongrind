"""PORTOCELO (Marin), la noche de San Xoan. De la punta de Mogor (izquierda) a la de los eucaliptos (derecha): el paseo con su pretil, la rampa de pilotes, las
casetas con rejas bajo la barandilla de red, la escalera doble, la cacharela grande y, tras los escalones de piedra, los eucaliptos y la sardinada. El paseo va a y=96 y la arena a y=128.
Las hogueras son fosos: el suelo se hunde a 143 y encima solo se pinta el fuego (de BASE para abajo todo es igual y no hay que moverlo)."""
from piezas_a import *
Y=96                                                                        # el paseo
ARENA=['.......','..#...#','#...#..','..#....','.....#.','.#.....','....#.#','#......']
PIEDRA=['.#####.','#......','#......','#......','.......','##.####','..#....','..#....','.......','####.##','....#..','....#..','....#..','.......']                      # mampuestos, con luz por arriba
GRANO=['.......','..#....','.......','.....#.','#......','.......','...#...','.......']
RED=['#......','.#....#','..#..#.','...##..','...##..','..#..#.','.#....#','#......']
ROCA=['.......','...#...','......#','.#.....','.......','....##.','#......','.......','..#....','.......','##...#.','.......','...#...','......#','.#.....','.......']
SARDINA=['#....####.....','##.########...','.####.######..','.##########...','##.########...','#....####.....']
NEVERA=['   ########   ','  ##......##  ','  #........#  ',' ############ ','##############','##############','#............#','#.....#......#','#...#.#.#....#','#....###.....#','#...#.#.#....#','#.....#......#','#............#','##############']
MEIGA=['         ..          ','        ....         ','         .....       ','        ......       ','       .......       ','     ...........     ','        ....         ','        .....        ','       ......      . ','      ........  ... .',' ....................','.....................',' ...... .....       ','....    ..  ..       ','         ..  ..      ']
ZONAS=['PASEO A MOGOR','A RAMPLA DE MADEIRA','NOITE DE SAN XOaN','ESCALEIRA DE IDA E VOLTA','A CACHARELA GRANDE','SARDInADA','CHEIRA A EUCALIPTO']
def fondo(n):
    """La ria desde el paseo: orilla norte con luces, luna con meiga y, a la derecha, Tambo con su faro"""
    f=n.f; F=Pin(f); r=np.random.RandomState(24); HZ=62
    for _ in range(40): x,y=r.randint(0,280),int(r.rand()**1.3*36); F.r(x,y,x,y)
    for x,y in ((34,14),(92,9),(232,14)): F.l([(x-2,y),(x+2,y)]); F.l([(x,y-2),(x,y+2)])
    F.e(119,2,157,40,0); F.e(122,5,154,37,1); F.s(127,14,MEIGA)              # luna, y la meiga que pasa por delante
    # orilla norte
    M=[(0,47),(16,44),(34,46),(52,41),(70,43),(90,49),(112,51),(134,47),(152,46),(172,50),(196,53),(230,50),(262,46),(279,48)]
    F.p([(0,HZ)]+M+[(279,HZ)],0); F.l(M,['#.','.#'])
    for _ in range(64):
        x=int(r.choice((22,58,128,158,245))+r.normal()*13); y=HZ-1-int(abs(r.normal())*3.2)
        if 0<=x<280: F.r(x,y,x+(r.rand()<.3),y)
    F.r(0,HZ,279,HZ,['##.####'])
    for x in (9,24,41,60,73,128,136,157):                                    # las luces se alargan en el agua
        F.r(x,HZ-3,x+1,HZ-2)
        for k in range(3+x%3): F.r(x-(k&1),HZ+3+k*3,x+1-(k&1),HZ+3+k*3)
    for y in range(HZ+3,91,3):                                               # reguero de la luna y rizos
        d=y-HZ
        for _ in range(3-d//8 if d<24 else 0): x=int(138+r.normal()*(3+d*.28)); w=r.randint(1,4+d//8); F.r(x-w,y,x+w,y)
        if r.rand()<.9-d*.02: x=r.randint(0,270); F.r(x,y,x+r.randint(3,8),y)
    # Tambo: una loma cerrada de arboles y, en la punta baja, el faro
    t=lambda x:int(round(np.interp(x,(176,190,198,206,216,228,240,251,262,271,279),(HZ,HZ-1,58,50,42,36,34,37,45,55,60))-(x>198)*1.6*abs(math.sin(x*.62)+.5*math.sin(x*.37))))
    for x in range(176,280): F.r(x,t(x),x,HZ+3,0); F.r(x,min(t(x),t(x-1)+1 if t(x-1)<t(x) else t(x)),x,max(t(x),t(x-1)-1))
    F.r(180,HZ+4,279,HZ+4,['####.##']); F.r(170,HZ+5,279,HZ+10,0)
    F.r(184,51,187,HZ-1); F.r(182,50,189,50); F.r(184,46,187,49,0); F.r(185,45,186,49); F.r(183,44,188,44)
    for a,b in (((180,46),(168,43)),((180,49),(170,52)),((191,46),(203,43)),((191,49),(199,51)),((185,41),(185,36))): F.l([a,b])
    for k in range(5): F.r(184-(k&1)*2,HZ+7+k*4,187+(k&1),HZ+7+k*4)
def canto(P,x0,x1):
    """Losa del paseo vista de canto: lo que se pisa o se grinda"""
    P.r(x0,Y,x1,Y+1); P.r(x0,Y+2,x1,Y+2,0); P.r(x0,Y+3,x1,Y+4); P.r(x0,Y+5,x1,Y+6,0)
def almenas(n,P,x0,k,y,h=14):
    """Pretil almenado: murete corrido y dados de granito. Se repite cada dos columnas: 9 de dado y 5 de hueco"""
    x1=x0+14*k-6; P.r(x0,y-6,x1,y-1,GRANO); P.r(x0,y-6,x1,y-6); P.r(x0,y-6,x0,y-1); P.r(x1,y-6,x1,y-1)
    for x in range(x0,x1,14): P.c(x,y-h,x+8,y-6,GRANO,1); P.r(x,y-h,x+8,y-h+1)
    n.rail(x0,y-h,x1+1,y-h,BORDE)
def barandilla(n,P,c0,c1,chapas,y=Y-14):
    """Tubo y cabo con red de la columna c0 a la c1 (sin ella). chapas: donde van los dos postes unidos por la chapa del agujero redondo; si no acaba en una, poste"""
    for c in range(c0,c1):
        x=c*7
        if c in chapas: P.r(x,y-2,x+13,Y-1,0); P.r(x,y-2,x+2,Y-1); P.r(x+11,y-2,x+13,Y-1); P.r(x+3,y,x+10,y+11); P.e(x+4,y+2,x+9,y+8,0); P.r(x+3,y+4,x+10,y+6,0); P.r(x+3,y+3,x+3,y+7); P.r(x+10,y+3,x+10,y+7)
        elif c-1 not in chapas: P.r(x,y,x+6,Y-1,0); P.r(x,y,x+6,y+1); P.r(x,y+4,x+6,y+4); P.r(x,y+5,x+6,Y-1,RED)
    if c1-2 not in chapas: P.r(c1*7-6,y-2,c1*7-1,Y-1,0); P.r(c1*7-5,y-2,c1*7-1,Y-1)
    n.rail(c0*7,y,c1*7,y)
def casetas(P,c0,c1,pilares,vano=()):
    """Bajo el paseo: pilares, dintel y rejas de barrotes. vano: columnas sin reja"""
    for c in range(c0,c1):
        x=c*7
        if c in pilares: P.r(x,Y+7,x+13,BASE-1,GRANO); P.r(x,Y+7,x,BASE-1); P.r(x+13,Y+7,x+13,BASE-1)
        elif c-1 not in pilares: P.r(x,Y+7,x+6,BASE-1,0 if c in vano else ['...#...']); P.r(x,Y+7,x+6,Y+7); c in vano or P.r(x,Y+12,x+6,Y+12)
FU=[(-1,0),(-1.04,.2),(-.84,.42),(-.92,.62),(-.62,.5),(-.5,.7),(-.58,.88),(-.24,.7),(-.04,1),(.04,1),(.12,.76),(.34,.64),(.44,.84),(.56,.6),(.74,.46),(.9,.6),(.86,.38),(1.04,.18),(1,0)]
DE=[(-.8,0),(-.82,.2),(-.6,.44),(-.48,.34),(-.36,.62),(-.14,.5),(0,.82),(.14,.54),(.32,.44),(.44,.64),(.56,.36),(.8,.2),(.8,0)]
def hoguera(n,P,x0,x1,h):
    """Foso de x0 a x1 (multiplos de 4; x0, tambien de 7) con su cacharela: lenguas tramadas, corazon blanco y los troncos en negro, cruzados alrededor del palo central"""
    ya,yb=n.y(x0),n.y(x1); n.suelo(x0,ya,x0+4,143); n.suelo(x0+4,143,x1-4,143); n.suelo(x1-4,143,x1,yb)                    # de un solo escalon: si no, se rueda por dentro
    x1=x0+(x1-x0)//7*7; cx,w=(x0+x1)//2,(x1-x0)//2-1; q=lambda L,a=1:[(cx+u*w*a,BASE-1-v*h) for u,v in L]
    P.r(x0,BASE-h*.6,x1-1,BASE-1,0); P.p(q(FU,.95),9); P.p(q(DE),1); k=int(.44*h); v=w*.74; P.p([(cx-v,BASE-1),(cx-1,BASE-1-k),(cx+1,BASE-1-k),(cx+v,BASE-1)],0)
    for a in (-.74,-.3,.3,.74) if h>40 else (-.4,.4): P.l([(cx+a*v,BASE-1),(cx+a*2,BASE+1-k)],1,1+(h>40))
    P.r(cx-1,BASE-1-k*1.5,cx+1,BASE-1,0); P.r(cx,BASE-k*1.5,cx,BASE-1)
    for x in (x0,x1-6): P.e(x-1,BASE-5,x+6,BASE-1,0); P.e(x,BASE-4,x+5,BASE,1)                                       # las piedras del corro: de aqui no se pasa
def rampla(n,P,x0,x1):
    """Rampa de madera: tablero, muchos pilotes que se van acortando, aspas en los altos y pasamanos"""
    X=list(range(x0+8,x1-8,10)); t=lambda x:int(round(n.y(x)))
    for a,b in list(zip(X,X[1:]))[:6:2]: P.l([(a+1,t(a)+6),(b,BASE-2)]); P.l([(a+1,BASE-2),(b,t(b)+6)])
    for x in X: P.r(x,t(x)+4,x+1,BASE-1)
    for x in range(x0,x1+1): y=t(x); P.r(x,y,x,min(BASE-1,y+1)); P.r(x,min(BASE-1,y+2),x,min(BASE-1,y+3),0); P.r(x,min(BASE-1,y+4),x,min(BASE-1,y+5))
    pasamanos(n,P,x0+4,x1-4)
def pasamanos(n,P,a,b,h=12,paso=20):
    ya,yb=(int(round(n.y(x)))-h for x in (a,b)); k=max(1,round(abs(b-a)/paso))
    for i in range(k+1): x=a+(b-a)*i//k-(b>a and i==k); P.r(x,ya+(yb-ya)*i//k,x+1,int(n.y(x))-1)
    P.l([(a,ya),(b,yb)]); P.l([(a,ya+1),(b,yb+1)]); n.rail(a,ya,b,yb)
def peldanyos(n,P,x0,x1,c=1):
    k=abs(x1-x0)//5; s=x0>x1; a,b=min(x0,x1),max(x0,x1)
    for i in range(k):
        q0,q1=a+(b-a)*i//k,a+(b-a)*(i+1)//k-1; y=int(round(min(n.y(q0),n.y(q1+1)))); P.r(q0,y-1,q1,y-1,0); P.r(q0,y,q1,BASE-1,c); P.r(q0,y,q1,y+1); q=q1 if s else q0
        if y<BASE-4 and not 772<q0<884: P.r(q0,y+3,q1,y+3,1-(c==1)); P.r(q,y+3,q,y+5,1-(c==1))
def eucaliptos(P,x0,y0):
    """Tres troncos altos, claros y desnudos que salen casi juntos, y la copa abierta, a penachos caidos y vencida hacia el mar. Ocupa 49 puntos desde x0"""
    r=np.random.RandomState(9); T=(((24,0),(20,34),(12,57),(9,70)),((30,0),(31,39),(28,61),(31,78)),((36,0),(39,31),(42,47),(42,56)))
    for a,b in (((19,40),(8,50)),((30,51),(39,64)),((30,46),(21,62))): P.l([(x0+a[0],y0-a[1]),(x0+b[0],y0-b[1])],1,2)      # ramas
    for t,g in zip(T,(5,7,5)):
        X,H_=zip(*t)
        for h in range(H_[-1]):
            x=x0+np.interp(h,H_,X); w=g*(1-.6*h/H_[-1])+(max(0,5-h)*.8); a,b=round(x-w/2),round(x+w/2); P.r(a-1,y0-1-h,b+1,y0-1-h,0); P.r(a,y0-1-h,b,y0-1-h)
            if (h+g*3)%19 in (6,7,8,9): P.r(b-1,y0-1-h,b,y0-1-h,0)                                                       # corteza que se cae a tiras
            if (h+g)%23==12: P.r(a,y0-1-h,a+1,y0-1-h,0)
    for x,y,w,h in ((9,74,8,9),(7,55,6,8),(21,69,7,8),(29,85,9,8),(39,72,8,9),(41,56,6,8),(15,84,6,6)):                      # penachos: oscuros por arriba; por abajo, alumbrados desde el paseo y con la hoja colgando
        X,Z=x0+x,y0-y; P.e(X-w,Z-h//2-1,X+w,Z+h//3+1,0); P.e(X-w,Z-h//2,X+w,Z+h//3,5)
        for u in range(-w,w+1,2): k=1-abs(u)/(w+1); z=int(Z-h*.35*k+r.randint(0,3)); P.l([(X+u*.7,z),(X+u,z+h*(.45+.6*k)+r.randint(0,3))])
FOTO=(470, 50)                                              # esquina de la postal de 140x80 del menu (x en puntos, y en filas de campo)
def crea():
    n=Nivel('PORTOCELO'); n.zonas=ZONAS; P=Pin(n.b,n.m); n.inicio=(92,1); fondo(n)
    # ---- terreno
    n.suelo(0,52,28,52); n.curva(28,72,Y,52,-1)
    perfil(n,(72,Y),(332,Y),(428,BASE),(748,BASE),(800,Y),(856,Y),(908,BASE),(1224,BASE),(1260,114),(1296,114),(1332,BASE),(1388,BASE),(1440,108),(1720,108))
    n.curva(1720,1764,108,64,1); n.suelo(1764,64,W-1,64); n.g[-1]=64
    # ---- la punta de Mogor y el paseo
    mat(n,0,71,PIEDRA); P.r(72,Y,331,BASE-1,PIEDRA); canto(P,72,331); almenas(n,P,147,4,Y)
    P.r(289,44,290,Y-1); P.r(287,Y-3,292,Y-1); P.r(287,42,293,43); P.p([(290,44),(293,44),(293,48)],1); P.r(287,40,293,40,['#.#.#.#'])          # farola
    P.r(252,82,286,95,0); P.r(252,82,286,83); P.r(254,85,284,86); P.r(250,90,288,91); P.r(253,84,254,95); P.r(284,84,285,95); n.rail(252,82,287,82,BORDE)                                    # banco de listones
    P.e(29,93,59,123,0); P.e(31,95,57,121,0,1); P.e(35,99,53,117,0,1); P.e(39,103,49,113,0,1); P.r(43,107,45,109); P.l([(48,112),(56,120)])                                                 # petroglifo
    # ---- casetas y barandilla; delante, la rampa y la escalera
    P.r(332,Y,419,BASE-1,0); casetas(P,60,107,(60,82,92),range(73,82)); canto(P,332,799); rampla(n,P,332,428); barandilla(n,P,60,84,(60,82)); barandilla(n,P,92,107,(92,)); P.r(749,Y+7,799,BASE-1,0)
    P.r(857,Y+7,930,BASE-1,0); casetas(P,131,145,(131,143)); canto(P,857,1014); barandilla(n,P,131,145,(131,143)); n.rail(360,Y,800,Y,BORDE); n.rail(858,Y,1015,Y,BORDE)
    peldanyos(n,P,748,800); peldanyos(n,P,908,856); P.r(800,Y,856,BASE-1); P.r(800,Y+3,856,Y+3,0); P.t(829-largo('PORTOCELO',3)//2,111,'PORTOCELO',0,3)
    pasamanos(n,P,751,800); pasamanos(n,P,904,857); n.railes[-1]=(857,Y-12,904,n.railes[-1][1],RAIL)
    # ---- arena
    mat(n,1224,1332,ARENA)
    for x0,x1,h in ((532,568,24),(1092,1128,20),(1260,1296,56)): hoguera(n,P,x0,x1,h)
    P.r(1267,43,1301,45,0); P.r(1281,43,1301,44); P.p([(1267,39),(1267,48),(1281,45),(1281,41)],['.......','#######']); P.l([(1267,39),(1281,41)]); P.l([(1267,48),(1281,45)]); P.r(1281,40,1282,46)      # la escoba
    for x,y in ((1271,63),(1278,55),(1289,61),(1296,53),(1300,66)): P.r(x,y,x+(y&1),y)                                                                                                      # chispas
    P.r(598,115,641,121); P.r(602,118,641,118,['####.#.']); P.e(595,114,603,122,1,0); P.e(597,117,601,119,0); P.r(598,122,601,127); P.r(638,122,641,127); n.rail(596,114,642,114)          # tronco
    # ---- la punta: eucaliptos y sardinada
    mat(n,1440,W-1,ROCA); peldanyos(n,P,1388,1440,0); pasamanos(n,P,1392,1440); eucaliptos(P,1477,108)
    P.r(1624,86,1700,107,0); P.r(1624,86,1700,87); P.r(1624,86,1625,107); P.r(1671,86,1700,107); P.r(1624,97,1700,97); P.r(1626,98,1670,100,['#.#.#.#','.#.#.#.']); P.r(1624,101,1700,101); n.rail(1624,86,1701,86,BORDE)       # la parrilla
    for x in range(1628,1659,14): P.s(x,90,SARDINA)
    P.r(0,BASE,W-1,H-1,ARENA); P.r(0,BASE,W-1,BASE+1); P.r(0,BASE+2,W-1,BASE+2,0)
    for c,y in ((17,Y),(117,Y),(146,BASE),(196,BASE),(224,108)): romper(n,P,c,NEVERA,y)
    for x,y in ((380,60),(549,92),(828,48),(1545,58),(1752,32)): n.obj(1,x,y)
    n.obj(3,1278,42)
    for i,(x,y) in enumerate(((206,Y),(384,104),(560,BASE),(828,Y),(1190,BASE),(1648,108),(1490,108))): n.obj(4,x,y,i)
    return n
