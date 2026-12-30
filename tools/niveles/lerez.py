"""EL LÉREZ, Pontevedra: atardecer río arriba, del Ponte das Correntes a la Illa das Esculturas pasando por el Ponte do Burgo y el Ponte dos Tirantes. Tinta
negra sobre cielo claro. El agua corre por debajo de todo el sitio y es la misma textura en cada columna: no cuesta nada moverla.
Los fosos tienen el suelo en y=143 (FOSO en skater.s): quien lo toca se ha ido al río y reaparece. Todos miden 44 o 48 puntos."""
from piezas_a import *
AGUA=['#######','###.###','.#####.','##...##','#.###..','...#...','.##....','....#..','.......','#.....#','.......','...##..','.......','.......','##.....','.......','....##.','.......','.......','.#.....','.......','.......']   # de la fila 122 abajo
SILLAR=['#######','#######','###.###','###.###','.......']           # el muelle, de la 130 a la 134
GRANITO=['.......','##.####','##.####','##.####','.......','#####.#','#####.#','#####.#']
MUROS=['##.####','##.####','...####','####...','####.##','....###','###....','######.','######.','.......']
VALLA=['  ..      ..  ',' .##.    .##. ','  ..      ..  ','..............','.##...##...##.','.#...##...##..','....##...##...','...##...##...#','..............','  .        .  ','  .        .  ','..............','.##..##..##..#','..............','  .        .  ','  .        .  ',' ...      ... ']
VIEIRA=['      .......      ','      .......      ','      ...#...      ','    .#.#.#.#.#.    ','  ..##.#.#.#.##..  ',' .###.##.#.##.###. ','.###.###.#.###.###.','.###.##.###.##.###.','.##.###.###.###.##.',' ...###.###.###... ','   .###.###.###.   ','    ....###....    ','        ...        ']
FOTO=(1268,28)                                              # esquina de la postal de 140x80 del menu (x en puntos, y en filas de campo)
B0,B1,AR,YB,YP=392,812,84,100,91                              # Burgo: de donde a donde, ancho de cada arco con su pilar, y filas del suelo y del pasamanos
D0,D1,YT,PIE,YM=1184,1504,104,1378,39                        # Tirantes: tablero, su altura, pie del mástil y punta
HOYOS=((580,624,YB),(920,964,BASE),(1064,1112,BASE))         # el arco que falta y los dos del embarcadero
class Rio(Nivel):
    """Hasta donde hay que repintar, columna a columna: solo hasta la ultima fila en que se distingue de sus vecinas (la camara avanza 3 columnas por pagina como mucho)."""
    def datos(s):
        D=super().datos(); m=np.frombuffer(D['mundo'],np.uint8).reshape(H,COL); b=np.frombuffer(D['top'],np.uint8).astype(int)
        for d in range(1,5):
            q=m[:,d:]!=m[:,:-d]; u=np.where(q.any(0),H-1-np.argmax(q[::-1],0),0); b[d:]=np.maximum(b[d:],u); b[:-d]=np.maximum(b[:-d],u)
        for c,y in s.vallas: b[c-1:c+3]=np.maximum(b[c-1:c+3],y)
        return dict(D,bot=bytes(b.tolist()),lim=int(b.max()))
def fondo(n):
    f=n.f; F=Pin(f)
    F.deg(0,0,279,34,5,16)
    for x,y,w in ((6,13,70),(120,9,60),(196,17,74),(60,24,52)): F.r(x,y,x+w,y+2,1); F.r(x+9,y-2,x+w*2//3,y,1); F.r(x+5,y+3,x+w-8,y+3,0); F.r(x+w//2,y+5,x+w-2,y+5,1)
    F.e(118,28,150,60,1,0); [F.r(120,y,148,y+k//2,0) for k,y in enumerate((40,44,48))]                  # el sol se pone detras del monte
    X=np.arange(280); y1=45+6*np.cos((X-138)/140*math.pi)+2.5*np.sin(X/280*6*math.pi+.4)
    for x in range(280): a=int(y1[x]-2.4*abs(math.sin(x*.31))-(x%5==0)); F.r(x,a,x,a+7,9); F.r(x,a+8,x,95,13); F.r(x,a,x,a+1,0)
    for x,h in ((14,9),(23,12),(44,8),(56,10),(212,9),(221,13),(229,10),(264,10)):                              # pinos y eucaliptos en la cresta
        y=int(y1[x]); F.r(x,y-h,x,y+1,0); [F.e(x-g+d,y-h+k,x+g+d,y-h+k+2,0) for k,g,d in ((-1,2,0),(2,3,1),(5,2,-2))]
    def casa(x,y,w=8,h=6): F.c(x,y,x+w,y+h,1,0); F.p([(x-1,y),(x+2,y-3),(x+w-2,y-3),(x+w+1,y)],0); F.r(x+2,y+2,x+3,y+3,0); F.r(x+w-3,y+2,x+w-2,y+3,0)
    for x,y in ((4,58),(20,62),(38,57),(56,63),(12,72),(33,71),(52,74),(120,58),(150,62),(130,72),(156,74),(214,66),(250,64),(268,60),(232,72),(262,74)): casa(x,y)
    niebla(f,66,88,1)
def arcos(P):
    """Ponte do Burgo: arcos rebajados de doble rosca, pilares con tajamar y una vieira de piedra encima de cada uno"""
    P.r(B0,YB,B1-1,121,1); P.r(B0,YB,B1-1,YB+1,0); t=np.linspace(0,math.pi,48)
    for c in range(B0+AR//2,B1,AR):
        for w,h,e,g in ((21,20,.8,0),(13,14,.95,1)): P.p([(c+(10 if a<math.pi/2 else -10)+w*math.cos(a),123-h*math.sin(a)**e) for a in t],g)   # clave llana: tres columnas iguales
    P.r(B0,122,B1-1,143,1)
    for c in range(B0,B1+1,AR):
        for y,g in ((116,8),(119,10)): P.r(c-g,y,c+g,y+2,1); P.r(c-g,y,c+g,y,0); P.r(c-g,y,c-g,y+2,0); P.r(c+g,y,c+g,y+2,0)
        P.s(c-9,YB+2,VIEIRA)
def arbol(P,x,y):
    """Chopo de ribera, solo contorno y dos columnas de ancho (x multiplo de 7)"""
    P.r(x+5,y+34,x+8,127,1); P.r(x+5,y+34,x+5,127,0); P.r(x+7,y+34,x+8,127,0)
    for g,c in ((0,0),(1,1)): P.e(x+3+g,y+g,x+10-g,y+20-g,c); P.e(x+1+g,y+9+g,x+9-g,y+30-g,c); P.e(x+4+g,y+7+g,x+12-g,y+29-g,c); P.e(x+1+g,y+20+g,x+12-g,y+37-g,c)
    for a,b in ((5,9),(3,17),(7,20),(4,27)): P.a(x+a-2,y+b-2,x+a+3,y+b+3,20,160,0)
def piragua(P,x):
    """Un K1 con su palista: el casco es el raíl que cruza el foso"""
    P.p([(x-22,128),(x+22,128),(x+14,132),(x-14,132)],1,0); P.r(x-8,128,x+8,129,0)
    P.p([(x-6,128),(x-4,117),(x+4,117),(x+6,128)],1,0); P.e(x-4,107,x+4,116,1,0); P.r(x-3,108,x+3,110,0)
    P.l([(x-20,112),(x+20,126)],0,2); P.p([(x-26,107),(x-20,109),(x-17,114),(x-23,113)],0); P.p([(x+26,131),(x+20,129),(x+17,124),(x+23,125)],0)
def crea():
    n=Rio('EL LEREZ',1); n.vallas=[]; n.inicio=(100,1); P=Pin(n.b,n.m); fondo(n)
    def agua(a,b,y0=122): [P.r(a,y,b,y,[AGUA[y-122]]) for y in range(y0,H)]
    def muelle(a,b): P.r(a,BASE,b,BASE+1,0); [P.r(a,130+i,b,130+i,[t]) for i,t in enumerate(SILLAR)]
    # ---- suelo
    cuartos(n)
    perfil(n,(312,BASE),(B0,YB),(B1,YB),(892,BASE)); perfil(n,(1120,BASE),(D0,YT),(D1,YT),(1568,BASE))
    for a,b,y in HOYOS: perfil(n,(a,y),(a+8,143),(b-8,143),(b,y))
    # ---- agua y muelles
    for a,b in ((0,312),(892,920),(1112,1120),(1568,W-1)): muelle(a,b)
    P.r(964,BASE,1064,133,1); P.r(964,BASE,1064,BASE+1,0); P.r(964,133,1064,133,0); [P.r(x,130,x+6,133,0) for x in range(966,1060,14)]
    mat(n,0,72,GRANITO); mat(n,1720,1791,GRANITO)
    for a,b in ((312,B0-1),(B1,892),(1120,D0-1),(D1,1568)): mat(n,a,b,MUROS,2,134,2)
    # ---- Ponte das Correntes: arco de celosia
    Y=lambda x:98+27*((x-182)/98)**2
    for x in range(84,281): y=int(round(Y(x))); P.r(x,y,x,y+1,0); P.r(x,min(127,y+9),x,min(127,y+9),0)
    for i,x in enumerate(range(98,267,7)): P.l([(x,min(127,Y(x)+(9 if i&1 else 0))),(x+7,min(127,Y(x+7)+(0 if i&1 else 9)))],0)
    for x in range(112,259,14): P.r(x,int(Y(x))+10,x,127,0)
    q=[(x,int(round(Y(x)))) for x in (92,120,150,182,214,244,272)]; [n.rail(*a,*b) for a,b in zip(q,q[1:])]
    # ---- Ponte do Burgo
    arcos(P); a,b,_=HOYOS[0]; n.m[:122,a:b+1]=False
    for x,g in ((a-1,-1),(b,1)): [P.r(x+g*k*(y//3%2),y,x+g*k*(y//3%2),y,int(k==0)) for y in range(YB+4,122) for k in (0,1)]      # el corte, mellado
    def lamas(a,b): P.r(a,YP,b,YP+1,0); P.r(a,YP+2,b,YB-1,['###.###']); n.rail(a,YP,b,YP)
    lamas(B0,545); lamas(651,B1-1)
    P.r(565,72,638,75,1); P.r(565,72,638,73,0); P.r(565,75,638,75,0); n.rail(565,72,639,72,BORDE)
    for x in (567,624): P.r(x,76,x,YB-1,0); P.r(x+12,76,x+12,YB-1,0); P.l([(x,76),(x+12,88),(x,YB)],0); P.l([(x+12,76),(x,88),(x+12,YB)],0); P.r(x,88,x+12,88,0)      # andamio
    n.rail(316,127,B0-1,YB,BORDE); barra(n,P,840,98,888,115,RAIL); [P.r(x,int(n.y(x))-11,x+1,int(n.y(x))-1,0) for x in (844,882)]
    # ---- embarcadero
    barra(n,P,1008,114,1057,114,RAIL,BASE,36,6)
    agua(921,963,130); agua(1065,1111,130); piragua(P,1088); n.rail(1056,128,1120,128)
    # ---- Ponte dos Tirantes
    P.r(D0,YT,D1,YT+1,0); P.r(D0,YT+2,D1,YT+3,1); P.r(D0,YT+4,D1,YT+4,0)
    h=YT-YM; izq=lambda y:PIE-8+(YT-y)*.37; der=lambda y:PIE+9+(YT-y)*.2; an=lambda i,k:YT-h*(.48+.48*i/k); X0=PIE-20-9*11
    for i in range(10): P.l([(PIE-20-i*11,YT),(izq(an(i,9)),an(i,9))],0,2 if i==9 else 1)
    for i in range(6): P.l([(PIE+33+i*3,YT-8),(der(an(i,5)),an(i,5))],0)
    P.p([(izq(YT),YT),(izq(YM),YM),(der(YM),YM),(der(YT-20),YT-20),(der(YT)+3,YT-6),(der(YT)+8,YT)],1,0); P.p([(der(YT-20)-5,YT-20),(der(YM)-2,YM),(der(YM),YM),(der(YT-20),YT-20),(der(YT)+3,YT-6),(der(YT)+8,YT),(der(YT),YT)],0)
    P.p([(PIE+24,YT),(PIE+29,YT-9),(PIE+50,YT-9),(PIE+55,YT)],1,0); n.rail(PIE+28,YT-9,PIE+51,YT-9,BORDE); P.r(PIE+17,64,PIE+35,67,1); P.r(PIE+17,64,PIE+35,65,0); P.r(PIE+17,68,PIE+35,68,0); n.rail(PIE+17,64,PIE+35,64,BORDE)
    yt=lambda x:int(round(YT-(x-X0)*(YT-an(9,9))/(izq(an(9,9))-X0))); n.rail(X0+8,yt(X0+8),PIE+8,yt(PIE+8))
    a,b=D0+28,D0+69; P.r(a,YT-12,b,YT-11,0); P.r(a,YT-10,b,YT-1,['.######']); n.rail(a,YT-12,b,YT-12); n.rail(D1-28,YT,D1,YT,BORDE); n.rail(D1+1,YT,1564,127,BORDE)      # y el canto, hasta abajo
    # ---- Illa das Esculturas
    arbol(P,1624,74); P.r(1604,117,1652,119,1); P.r(1604,117,1652,118,0); P.r(1604,120,1652,120,0); P.c(1610,121,1616,127,1,0); P.c(1640,121,1646,127,1,0); n.rail(1604,117,1653,117,BORDE)
    for x in (1669,1690): P.c(x,102,x+11,127,1,0); P.r(x+9,103,x+10,127,0)
    P.c(1664,95,1706,102,1,0); P.r(1664,95,1706,96,0); P.r(1665,101,1705,101,['.#.#.#.']); n.rail(1664,95,1707,95,BORDE); [P.t(1673,104+i*6,q,0) for i,q in enumerate('ILLA')]
    # ---- el agua, por debajo de todo; y las cosas
    agua(0,W-1,135); agua(332,870); agua(1138,1549)
    for c,y in ((42,BASE),(79,YB),(91,YB),(141,BASE),(226,BASE)): n.vallas.append((c,y)); romper(n,P,c,VALLA,y)
    for x,y in ((38,52),(182,66),(602,40),(1088,92),(1753,52)): n.obj(1,x,y)
    n.obj(3,PIE+22,YM)
    for t,x,y in (('PONTE DAS CORRENTES',182,BASE),('PONTE DO BURGO',470,YB),('O ARCO QUE FALTA',602,YB),('BO CAMInO, PEREGRINO',742,YB),('OLLO COA PIRAGUA',1014,BASE),('PONTE DOS TIRANTES',1290,YT),('ILLA DAS ESCULTURAS',1640,BASE)): n.zonas.append(t); n.obj(4,x,y,len(n.zonas)-1)
    return n
