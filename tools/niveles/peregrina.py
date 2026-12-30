"""LA PEREGRINA de Pontevedra, noche de fiesta: San Francisco, la fuente y los soportales da Ferreria, el escenario, la feria (que en la vida real se monta en la
Alameda), el loro Ravachol y la iglesia. Las torres se ven desde el principio, asomando sobre los tejados del fondo; en la plaza las tapa un cielo negro pintado
de la fila CIE abajo (columnas iguales = scroll gratis), colgado de las guirnaldas, y sale la iglesia de verdad. Los fuegos del fondo quedan por encima de CIE.
Lo que sale caro es una columna alta que no se repita: por eso los edificios van a mas de 170 puntos unos de otros, y lo de entre medias, cada 7."""
from piezas_a import *
K=BASE; CIE=42                                                              # CIE: hasta aqui, fuegos del fondo; de aqui abajo, los tejados
LOSA=['.......','.......','...#...','.......','.......','.......','#......','.......']
BALAUSTRE=['.......','..###..','...#...','..###..','.#####.','..###..','...#...','..###..']
BOMBILLAS=['#######','...#...','..###..','.#####.','.#####.','..###..']
TOLDO=['#######','#######']+['###....']*7+['#######','.###...','.###...','..#....']
LATAS=['.'.join([q]*k).center(14) for k in (1,2,3) for q in ('....','####','####','#..#','####','####')]
ZONAS=['SAN FRANCISCO','A FONTE, SEN SALPICAR','SOPORTAIS DA FERRERiA','PROBANDO: UN, DOUS','TRES TIROS, CERO PREMIOS','CABALInOS DESBOCADOS','RAVACHOL: NON DAR DE COMER','PRAZA DA PEREGRINA','MEDIA VOLTA, PEREGRINO']
SANTO={3:[' ### ',' ### ','  #  ',' ### ','#####','#####',' ### ',' ### ',' ### '],4:['  ###  ','  ###  ','   #   ',' ##### ','#######','#######',' ##### ',' ##### ','#######','#######']}
CUPULA=['      #      ','     ###     ','      #      ','     ###     ','     ###     ','      #      ','    #####    ','   #######   ','  #########  ','  #########  ',' ########### ','  .........  ']
# ---- la iglesia: x = centro, y = pie, k = escala (1 = 113 de alto y 53 de ancho)
def iglesia(P,x,y,k=1.,det=True):
    """Cuerpo en curva, estrecho y alto, partido por dos cornisas voladas; torres gemelas, fronton partido y la Fe en medio. Blanca de focos"""
    X=lambda a:x+int(round(a*k)); Y=lambda h:y-int(round(h*k)); R=lambda a,h0,b,h1,c:P.r(X(a),Y(h1),X(b),Y(h0)-1,c)          # a,b: puntos desde el eje; h: altura sobre el pie
    R(-26,0,26,72,1)
    def cornisa(h,v,g):                                                      # vista desde abajo, sube en medio: eso la hace redonda
        for q in range(X(-v),X(v)+1):
            t=Y(h)+int(round(4*k*((q-x)/(v*k))**2)); P.r(q,t,q,t+g-1,1); P.r(q,t+g,q,t+g,0)
            if abs(q-x)<=27*k: P.r(q,t-1,q,t-1,0)
    for s in (-1,1):                                                         # torres
        c=17*s; T=lambda a,h0,b,h1,v:R(c+a,h0,c+b,h1,v)
        T(-9,70,9,94,1); T(-10,91,10,93,1); T(-10,93,10,94,0); T(-6,94,6,104,1)
        for a in (-9,9): P.r(X(c+a),Y(98),X(c+a),Y(94),1)                       # pinaculos
        if det:
            P.s(X(c)-6,Y(113)-1,CUPULA)
            for a in (-7,7): T(a,76,a,90,0)
            P.r(X(c-3),Y(86),X(c+3),Y(77),0); P.r(X(c-2),Y(88),X(c+2),Y(87),0)
            for a in (-3,0,3): P.r(X(c+a),Y(100),X(c+a),Y(96),0)
            if s<0: P.e(X(c)-4,Y(87),X(c)+4,Y(87)+8,1,0); P.l([(X(c),Y(87)+4),(X(c),Y(87)+2)],0); P.r(X(c),Y(87)+4,X(c)+2,Y(87)+4,0)       # el reloj, en la izquierda
            else: P.r(X(c)-1,Y(86),X(c)+1,Y(82),1); P.r(X(c)-2,Y(82),X(c)+2,Y(80),1); P.r(X(c),Y(79),X(c),Y(79),1)                         # campana
        else: P.e(X(c-5),Y(109),X(c+5),Y(99),1); P.r(X(c-1),Y(111),X(c+1),Y(109),1); P.r(X(c),Y(115),X(c),Y(109),1); P.r(X(c-3),Y(87),X(c+3),Y(77),0); P.r(X(c),Y(101),X(c),Y(96),0)
    # remate: dos rampas y la Fe
    for s in (-1,1): P.p([(X(s*8),Y(74)),(X(s*8),Y(77)),(X(s*3),Y(82)),(X(s*3),Y(74))],1)
    R(-2,74,2,84,1); P.r(X(-1),Y(92),X(1),Y(84),1); P.r(X(0),Y(95),X(0),Y(92),1); P.l([(X(-1),Y(90)),(X(-3),Y(92))],1); P.r(X(3),Y(94),X(3),Y(86),1); P.r(X(2),Y(92),X(4),Y(92),1)
    cornisa(76,30,3); cornisa(52,31,3)
    if not det:
        for a in (-13,0,13): P.r(X(a)-2,Y(68),X(a)+2,Y(58),0)
        return
    # cuerpo alto: tres hornacinas entre columnas
    for a,w,h in ((0,4,70),(-15,3,68),(15,3,68)):
        P.r(X(a-w),Y(h-2),X(a+w),Y(57),0); P.r(X(a-w+1),Y(h),X(a+w-1),Y(h-1),0); P.s(X(a)-w+1,Y(57)-len(SANTO[w]),SANTO[w])
    for a in (-24,-21,-9,-7,7,9,21,24): P.r(X(a),Y(70)+(abs(a)>20),X(a),Y(57),0)
    # cuerpo bajo: pilastras, puerta con medio punto, ventana de fronton triangular y dos de fronton curvo
    for a in (-25,-23,-11,-9,9,11,23,25): P.r(X(a),Y(46)+(abs(a)>20),X(a),Y(0)-1,0)
    P.r(X(-5),Y(18),X(5),Y(0)-1,0); P.e(X(-5),Y(23),X(5),Y(13),0); P.r(X(-4),Y(17),X(4),Y(17),1); P.r(X(0),Y(16),X(0),Y(0)-1,1); P.r(X(0),Y(22),X(0),Y(18),1)
    P.l([(X(-6),Y(37)),(X(0),Y(42)),(X(6),Y(37))],0); P.r(X(-6),Y(36),X(6),Y(36),0); P.r(X(-3),Y(34),X(3),Y(26),0); P.r(X(0),Y(34),X(0),Y(26),1); P.r(X(-3),Y(30),X(3),Y(30),1)
    for s in (-1,1): a=17*s; P.a(X(a)-4,Y(38),X(a)+4,Y(38)+6,180,360,0); P.r(X(a)-4,Y(34),X(a)+4,Y(34),0); P.r(X(a)-2,Y(32),X(a)+2,Y(23),0); P.r(X(a),Y(32),X(a),Y(23),1)
# ---- fondo
def cohete(F,cx,cy,R,n,fase=0.,cae=.25):
    """Palmera: rayos finos que se abren y caen un poco, con su chispa en la punta"""
    for i in range(n):
        a=2*math.pi*(i+fase)/n; u,v=math.cos(a),math.sin(a)
        for d in range(int(R*.25),R):
            if d<R*.7 or d%2: F.r(round(cx+u*d),round(cy+v*d*.95+cae*d*d/R),round(cx+u*d),round(cy+v*d*.95+cae*d*d/R),1)
        x,y=round(cx+u*R),round(cy+v*R*.95+cae*R); F.r(x-1,y,x+1,y); F.r(x,y-1,x,y+1)
def noria(F,cx,cy,R):
    """Doce cabinas con techo y patas en A"""
    F.e(cx-R,cy-R,cx+R,cy+R,0); F.l([(cx,cy),(cx-15,cy+R+6)],1,2); F.l([(cx,cy),(cx+15,cy+R+6)],1,2)
    for i in range(12): a=math.pi*(i+.5)/6; F.l([(cx,cy),(cx+R*math.cos(a),cy+R*math.sin(a))],1)
    F.a(cx-R,cy-R,cx+R,cy+R,0,360); F.a(cx-R+4,cy-R+4,cx+R-4,cy+R-4,0,360); F.e(cx-4,cy-4,cx+4,cy+4,1); F.e(cx-1,cy-1,cx+1,cy+1,0)
    for i in range(12): a=math.pi*(i+.5)/6; x,y=round(cx+R*math.cos(a)),round(cy+R*math.sin(a)); F.s(x-3,y-2,['  .#.  ',' .###. ','.#####.','.#...#.','.#####.',' ..... '])
def fondo(n):
    """Los tejados de la Ferreria, la noria, las torres de la Peregrina iluminadas y los fuegos"""
    F=Pin(n.f); r=np.random.RandomState(8)
    for _ in range(34): x,y=r.randint(0,280),r.randint(1,70); F.r(x,y,x,y)
    cohete(F,34,17,14,10); cohete(F,104,13,10,8,.5); cohete(F,203,18,16,12); cohete(F,228,12,9,8,.5); cohete(F,262,19,13,10,.3)
    cohete(F,221,59,14,10)
    noria(F,40,72,28)
    iglesia(F,143,129,.76,False)
    # tejados: caserio bajo, con pocas luces
    x=0
    for w,h,t in ((22,84,0),(17,88,1),(20,83,1),(24,87,0),(16,84,1),(18,88,1),(49,143,0),(20,83,1),(18,87,0),(22,84,1),(16,88,0),(20,82,1),(20,86,1)):
        F.r(x,h,x+w-1,143,0)
        if t: F.p([(x,h),(x+w//2,h-5),(x+w-1,h)],0,1)
        else: F.r(x,h,x+w-1,h); F.r(x+w-6,h-4,x+w-4,h-1)
        if h<99: F.r(x,h,x,97)
        [F.r(q,h+4,q+1,h+6) for q in range(x+4,x+w-3,6) if r.rand()<.5]; x+=w
    niebla(n.f,88,99,0)
# ---- piezas
def franja(P,x0,x1,y,F):
    for i,f in enumerate(F): P.r(x0,y+i,x1,y+i,[f])
def guirnalda(n,P,x0,x1,y):
    """Bombillas en su cable, que se patina"""
    P.r(x0,y+1,x1-1,K-1,0); franja(P,x0,x1-1,y,BOMBILLAS); P.r(x0,y,x1-1,y+1); n.rail(x0,y,x1,y)
def sanfran(P):
    """Fachada lisa a dos aguas con su roseton, en alto tras el muro. Ocho columnas"""
    c=27; P.p([(0,49),(c,27),(55,49),(55,K-1),(0,K-1)],0); P.r(0,49,0,K-1); P.r(55,49,55,K-1); P.l([(0,49),(c,27),(55,49)],1,2); P.r(c,17,c,27); P.r(c-2,20,c+2,20)
    P.e(c-14,42,c+14,70,1); P.e(c-12,44,c+12,68,0)
    for i in range(12): a=math.pi*i/6; P.l([(c+4*math.cos(a),56+4*math.sin(a)),(c+11*math.cos(a),56+11*math.sin(a))],1)
    P.e(c-4,52,c+4,60,1); P.e(c-2,54,c+2,58,0)
    for q in (17,13,9): P.a(c-q,92-q,c+q,92+q,180,360); P.r(c-q,92,c-q,K-1); P.r(c+q,92,c+q,K-1)
    P.r(48,86,51,102); P.r(49,88,50,100,0)
def fuente(n,P,x):
    """La de las dos tazas: pilon redondo, balaustre, taza grande, taza chica y remate. x = eje"""
    P.r(x-42,112,x+41,K-1,0); P.p([(x-42,112),(x+41,112),(x+38,118),(x+38,124),(x-39,124),(x-39,118)],0,1); P.r(x-42,112,x+41,114); P.r(x-40,125,x+39,127); n.rail(x-42,112,x+42,112,BORDE)
    P.r(x-7,104,x+6,111,1); P.p([(x-5,104),(x-3,100),(x-6,97),(x+5,97),(x+2,100),(x+4,104)],1)
    P.p([(x-20,90),(x+19,90),(x+13,96),(x-14,96)],1); P.r(x-20,90,x+19,91); n.rail(x-21,90,x+21,90,BORDE)
    P.r(x-3,78,x+2,89,1); P.r(x-1,79,x,88,0); P.p([(x-11,72),(x+10,72),(x+6,77),(x-7,77)],1); P.p([(x-4,71),(x-1,58),(x,58),(x+3,71)],1); P.e(x-3,53,x+2,58,1)
    for s in (-1,1):                                                          # chorros
        for a,y0,y1 in ((9,73,89),(15,93,111)):
            for y in range(y0,y1,3): q=x-(s<0)+s*(a+int(2*math.sqrt((y-y0)/3))); P.r(q,y,q,y+1)
def banco(n,P,x0,x1,y):
    P.r(x0,y,x1-1,y+3); P.r(x0,y+4,x1-1,K-1,0)
    for x in (x0+7,x1-14): P.r(x,y+4,x+6,K-1)
    n.rail(x0,y,x1,y,BORDE)
def ocho(n,P,x):
    """El modernista: seis arcos, dos balcones y el fronton redondo con su ventanal en tres. 84 de ancho: lo de los lados se repite cada 14"""
    m=x+42; P.r(x,58,x+83,K-1,0)
    P.e(m-14,45,m+13,72,0,1); P.e(m-10,49,m+9,68,1); P.r(m-14,59,m+13,71,0)
    for a in (-4,3): P.r(m+a,46,m+a,57,0)
    P.r(x,58,x+83,60); P.r(m-5,40,m-3,46); P.r(m+2,40,m+4,46); P.r(m-5,42,m+4,43)
    for a in range(x,x+84,14):
        for y in (63,79): P.r(a+5,y,a+9,y+9); P.r(a+7,y,a+7,y+9,0)
        P.r(a,98,a+13,K-1); P.r(a+2,107,a+11,K-1,0); P.e(a+2,102,a+11,111,0)
    P.r(m-14,75,m+13,76); P.r(m-14,77,m+13,78,['.#.#.#.']); n.rail(m-14,75,m+14,75,BORDE)
    P.r(x,95,x+83,99,0); P.r(x,92,x+83,93); P.r(x,94,x+83,96,['.#.#.#.']); P.r(x,97,x+83,97)
    n.rail(x,58,x+84,58,BORDE); n.rail(x,92,x+84,92,BORDE)
def galeria(n,P,x0,x1,y):
    """Casa baja de galeria corrida, con el soportal a oscuras: todo a 7 puntos"""
    P.r(x0,y,x1-1,K-1,0); P.r(x0,y,x1-1,y+1); P.r(x0,y+2,x1-1,y+4,['#.#.#.#','.#.#.#.']); P.r(x0,y+5,x1-1,y+5); P.r(x0,y+6,x1-1,y+17,['#.....#']); P.r(x0,y+12,x1-1,y+12); P.r(x0,y+18,x1-1,y+19)
    P.r(x0,y+20,x0,K-1); P.r(x1-1,y+20,x1-1,K-1); n.rail(x0,y,x1,y,BORDE)
def escenario(n,P,m,y):
    """Tarima con faldon y rotulo, cubierta de celosia a dos aguas y muro de altavoces. m = eje; 84 de ancho"""
    P.r(m-42,64,m+41,y-1,0)
    for q in range(m-42,m+42): t=int(round(58-8*(1-abs(q-m)/42))); P.r(q,t,q,67,['#.....#','.#...#.','..#.#..','...#...','..#.#..','.#...#.']); P.r(q,t,q,t+1); P.r(q,t+2,q,t+2,0); P.r(q,67,q,68)
    n.rail(m-42,58,m,50,BORDE); n.rail(m,50,m+42,58,BORDE)
    for x in (m-42,m+35): P.r(x+1,69,x+5,y-1,['#######','##...##','#.#.#.#','#..#..#','#.#.#.#','##...##'])
    for x in (m-21,m):
        for h in (y-28,y-14): P.c(x,h,x+20,h+13,0,1); P.e(x+2,h+3,x+9,h+10,1); P.e(x+4,h+5,x+7,h+8,0); P.e(x+11,h+3,x+18,h+10,1); P.e(x+13,h+5,x+16,h+8,0)
    P.r(m-21,y-28,m+20,y-27); n.rail(m-21,y-28,m+21,y-28,BORDE)
def caseta(n,P,x0,x1,y):
    """Tiro a las latas: toldo de rayas, baldas llenas y mostrador"""
    P.r(x0,y+10,x1-1,K-1,0)
    for x in range(x0,x1,7): P.s(x,y,TOLDO)
    for b in (y+16,y+25): franja(P,x0,x1-1,b,['.#####.','.#...#.','.#####.','.#####.','.......','#######'])
    P.r(x0,112,x1-1,113); P.r(x0,115,x1-1,K-1,['#.#.#.#','.#.#.#.']); n.rail(x0,y,x1,y,BORDE); n.rail(x0,112,x1,112,BORDE)
CABALLO=['              .##.  ','             .####. ','            .######.','           .####.##.','          .####. .. ',' ..........####.    ','.##############.    ','################.   ','#.#############.    ','#..###########.     ','#. ##........##.    ',' . #.        .##.   ','  .#.          .#.  ','  .##.         ##.  ']
def tiovivo(n,P,x):
    """Toldo en cono, cenefa y tres caballos. 70 de ancho"""
    m=x+35; P.r(x,72,x+69,K-1,0); P.p([(m,51),(x,70),(x+69,70)],0)
    for i in range(-3,2): P.p([(m,51),(m+i*14+3,70),(m+i*14+10,70)],1)
    P.l([(x,70),(m,51),(x+69,70)],1,2); P.r(m-1,45,m,51); P.p([(m+1,45),(m+6,47),(m+1,49)],1)
    P.r(x,70,x+69,71); franja(P,x,x+69,72,['.#####.','.#####.','..###..','...#...'])
    P.r(m-3,76,m+3,117,['#.#.#.#','.#.#.#.']); P.r(x,118,x+69,120); P.r(x+3,121,x+66,K-1,['.#####.'])
    for q,h in ((x+2,95),(x+25,101),(x+47,94)):
        if q!=x+25: P.r(q+8,77,q+8,117)
        P.s(q,h,CABALLO)
    n.rail(x,70,m,51,BORDE); n.rail(m,51,x+70,70,BORDE); n.rail(x,118,x+70,118,BORDE)
def loro(P,x,y):
    """El loro en lo alto de su tallo. El dibujo es nuestro, no el de la escultura. (x,y) = donde se posa"""
    q=lambda *L:[(x+a,y+b) for a,b in L]
    P.p([(x-14,K-1),(x-10,K-4),(x+9,K-4),(x+13,K-1)],1); P.l([(x-1,K-4),(x+3,K-17),(x+3,K-30),(x-2,y)],1,3); P.r(x-10,y,x+6,y+1)
    P.p(q((-8,-4),(-20,18),(-16,19),(-12,15),(-11,18),(-7,16),(1,0)),1); P.p(q((-12,-14),(-6,-22),(4,-24),(8,-16),(6,-6),(0,0),(-8,0),(-12,-6)),1); P.e(x-6,y-34,x+9,y-18,1)
    P.p(q((7,-29),(12,-27),(14,-22),(12,-16),(10,-20),(7,-20)),1); P.l(q((8,-30),(7,-24),(9,-19)),0); P.r(x+3,y-28,x+5,y-26,0); P.r(x+4,y-27,x+4,y-27,1)
    P.l(q((-10,-14),(-8,-4),(-1,-2),(3,-10),(1,-16)),0); P.l(q((-7,-10),(-2,-8)),0); P.l(q((-9,4),(-16,15)),0)
def vieira(P,x,y,r):
    """La concha del Camino, que tambien es la planta de la iglesia. (x,y) = charnela"""
    P.p([(x,y)]+[(x+(r+(1 if i%2 else -1))*math.cos(math.pi*i/16)*.98,y-(r+(1 if i%2 else -1))*math.sin(math.pi*i/16)) for i in range(1,16)],1); P.r(x-6,y-1,x+6,y+1)
    for i in range(3,14,2): a=math.pi*i/16; P.l([(x+6*math.cos(a),y-6*math.sin(a)),(x+(r-2)*math.cos(a),y-(r-2)*math.sin(a))],0)
def balaustrada(n,P,x0,x1,y,yb):
    P.r(x0,y,x1-1,yb-1,0); franja(P,x0,x1-1,y+2,BALAUSTRE); P.r(x0,y,x1-1,y+1); P.r(x0,yb-3,x1-1,yb-1); n.rail(x0,y,x1,y,BORDE)
FOTO=(1417,2)                                               # esquina de la postal de 140x80 del menu (x en puntos, y en filas de campo)
def crea():
    n=Nivel('LA PEREGRINA'); n.zonas=ZONAS; P=Pin(n.b,n.m); n.inicio=(90,1); fondo(n); XI=1487; A=114; Q=118; XE=763
    # ---- terreno
    cuartos(n); perfil(n,(676,K),(712,A),(812,A),(848,K)); perfil(n,(1256,K),(1284,Q),(1720,Q)); n.curva(1720,1764,Q,75,1); n.suelo(1764,75,W-1,75); n.g[-1]=75
    # ---- San Francisco, la fuente y los soportales
    sanfran(P); fuente(n,P,273); banco(n,P,336,392,114)
    ocho(n,P,455); galeria(n,P,539,588,84)
    escenario(n,P,XE,A)
    # ---- la feria: caseta, tiovivo y guirnalda hasta el loro
    caseta(n,P,903,987,76); tiovivo(n,P,987); guirnalda(n,P,1057,1176,76)
    loro(P,1189,84)
    # ---- la plaza: cielo negro bajo la guirnalda alta, hasta mas alla de donde el fondo tiene sus torres
    a,b=1302,1680; P.r(a,CIE,b-1,Q-1,0); franja(P,a,b-1,CIE,BOMBILLAS)
    for x in (a,b-7): P.r(x,CIE+2,x+6,Q-1,0); P.r(x+2,CIE-4,x+4,Q-1); P.e(x,CIE-9,x+6,CIE-3,1,0)
    for x0,x1 in ((a+7,XI-31),(XI+32,b-7)): franja(P,x0,x1-1,74,BOMBILLAS); n.rail(x0,74,x1,74); n.rail(x0,CIE,x1,CIE); balaustrada(n,P,x0,x1,104,Q)
    iglesia(P,XI,Q); n.rail(XI-31,69,XI+32,69,BORDE); n.rail(XI-30,45,XI+31,45,BORDE)
    # ---- suelo
    mat(n,0,72,['.......','######.','######.','######.','######.','######.','.......','##.####','##.####','##.####','##.####','##.####'],3); mat(n,712,811,0); mat(n,1284,W-1,0)
    for a,b in ((676,712),(812,848),(1256,1284)): escalera(n,a,b,0)
    P.t(XE-34,A+3,'PEREGRINA',1,2)
    for x in range(XI-23,XI+24): t=120+int(round(6*((x-XI)/23)**2)); P.r(x,t,x,K-1,0); P.r(x,t,x,t+1); P.r(x,K-3,x,K-1)              # la fuente del atrio: arco rebajado, tres canyos y pila
    for x in (-9,0,9): P.r(XI+x,122,XI+x,K-3)
    vieira(P,1771,K-5,21); base(n,LOSA)
    for x in (119,175,413,1218,1771): romper(n,P,x//7,LATAS,int(n.y(x)))
    for x,y in ((273,46),(497,26),(1022,36),(XI,20),(1752,36)): n.obj(1,x,y)
    n.obj(3,1191,52)
    for i,(x,y) in enumerate(((60,100),(273,112),(497,110),(XE,100),(945,110),(1022,110),(1190,110),(XI,100),(1750,90))): n.obj(4,x,y,i)
    return n
