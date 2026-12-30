"""Parque 1: EL PUERTO de Marin. Amanece sobre la ria, con Tambo y su faro enfrente: el paseo de los bolardos y la cadena, las letras, la darsena del bote,
la nave de los frontones, la lonja, los contenedores bajo la grua, las redes y un arrastrero. Tinta negra sobre cielo claro.
El muelle es una losa sobre el agua, y el agua (de la fila 132 abajo) es igual en todas las columnas: solo cambia al llegar al foso."""
from piezas_a import *
LOSA=['######.','######.']                                                                                      # canto del muelle, filas 130-131
AGUA=['.......','.......','.......','..###..','.......','.......','##...##','.......','.......','..###..','.......','.......']      # filas 132-143
SILLAR=['.......','######.','######.','######.','######.','######.','.......','##.####','##.####','##.####','##.####','##.####']
ONDA=['..#####']; ONDA2=['.######']; ONDA3=['.######','#######']                                                          # chapas de contenedor
CAJA=['   ..    ..   ',' .##.  .##... ','.#.##..##.##..','..#######..#..','.##.####.###..','..............','.############.','.#..........#.','.############.','..............','.############.','.#..........#.','.############.','..............']
GAVIOTA=['  ...       ',' .###.      ','..#.#.      ',' .####....  ','  .######.. ','  .#####..  ','   .....    ','    . .     ']
SARD=['.##..##','......#','#...#.#','......#','.##..##']; COLA=['#.###.#','#..#..#','##...##','###.###','###.###','###.###']; OJOS=['##...##','#.....#','#.....#','#.....#','##...##']      # en fila, uno por columna: sardinas, colas y portillos
ZONAS=['PASEO ALCALDE BLANCO','MARiN, EN MAYuSCULAS','A DaRSENA: NON TE MOLLES','TEJADO CON OLEAJE','A LONXA: POXA OU PATINA','GATA EN LATA','UN MAR DE REDES','POR LA BORDA','MEDIA VUELTA O AL AGUA']
def grua(F,x,y,k=1.,c=0):
    """Grua portico, a contraluz: patas, viga de atras, pluma recogida casi de pie y tirantes. (x,y) = pie de la pata de delante"""
    q=lambda a,h:(x+a*k,y-h*k); g=max(1,round(2*k))
    for a in (0,20): F.r(x+round(a*k),y-round(34*k),x+round(a*k)+g,y,c); F.r(x+round(a*k)-2,y-1,x+round(a*k)+g+2,y,c)
    F.r(x,y-round(12*k),x+round(20*k),y-round(12*k)+1,c); F.l([q(1,34),q(20,13)],c)
    F.r(x-round(5*k),y-round(38*k),x+round(46*k),y-round(35*k),c); F.r(x+round(22*k),y-round(46*k),x+round(34*k),y-round(39*k),c); F.r(x-round(9*k),y-round(34*k),x-round(4*k),y-round(29*k),c)
    F.l([q(1,38),q(-9,80)],c,g+1); F.l([q(1,38),q(5,64)],c,g); F.l([q(12,38),q(5,64)],c,1)
    F.l([q(5,64),q(-7,76)],c,1); F.l([q(5,64),q(-4,60)],c,1); F.l([q(5,64),q(45,38)],c,1)
def fondo(n):
    """La ria al amanecer. El patinador va casi siempre en x=80-115 o 170-205: ahi, monte liso de Tambo y el sol"""
    f=n.f; F=Pin(f); HZ=84
    F.deg(0,0,279,22,4,16)
    for x,y,w in ((6,30,52),(128,27,60),(98,34,34),(226,12,40)): F.r(x,y,x+w,y,0); F.r(x+w//4,y-2,x+w*2//3,y-2,0); F.r(x+w//2,y+2,x+w+8,y+2,0)                      # nubes de estrato
    # sol que asoma tras los montes
    for a in range(180,361,15): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); [F.l([(199+c*r,60+s*r),(199+c*(r+5),60+s*(r+5))],0) for r in ((23,) if a%30 else (23,31))]
    F.e(181,42,217,78,1,0); F.e(182,43,216,77,1,0)
    # montes de la otra orilla
    M=[(0,62),(14,57),(30,54),(48,58),(64,63),(84,60),(104,53),(122,49),(140,52),(158,58),(176,63),(192,62),(208,58),(226,52),(246,48),(262,51),(279,56)]
    X=np.arange(280); mo=np.interp(X,[a for a,_ in M],[b for _,b in M])+.8*np.sin(X*.5); mo=np.convolve(np.pad(mo,3,mode='edge'),np.ones(7)/7,'valid')
    for x in X: y=int(mo[x]); F.r(x,y,x,HZ,1); F.r(x,y,x,y,0)
    def casa(x,y,w=7): F.r(x,y-4,x+w,y,1); F.l([(x,y),(x,y-4)],0); F.l([(x+w,y),(x+w,y-4)],0); F.p([(x-1,y-4),(x+w//2,y-8),(x+w+1,y-4)],0); F.r(x+2,y-2,x+3,y,0); w>6 and F.r(x+w-2,y-2,x+w-2,y-1,0)
    for x,y,w in ((48,82,6),(56,79,6),(189,82,7),(199,79,6),(205,83,6)): casa(x,y,w)
    for a,b,y in ((0,18,75),(22,42,76)):                                                                          # los pabellones largos de la Escuela Naval
        F.r(a,y,b,HZ,1); F.p([(a-3,y),(a+1,y-5),(b-1,y-5),(b+3,y)],0); F.l([(b,y),(b,HZ)],0); F.l([(a,y),(a,HZ)],0); [F.r(x,y+3,x+1,y+5,0) for x in range(a+3,b-2,4)]
    F.r(0,HZ,279,HZ,0)
    # Tambo: joroba de bosque, y a su izquierda, suelta y pelada, la punta del faro
    x0,x1,h=94,185,23; T=[(x0-3,HZ),(x0-1,HZ-3)]; u=np.linspace(0,1,24)
    for i,v in enumerate(u): T.append((x0+(x1-x0)*v,HZ-3-h*math.sin(math.pi*v**.85)**.75-(1.8 if i%2 else 0)))
    F.p(T+[(x1+3,HZ)],15); F.l([(a,b+3) for a,b in T[2:-1]],13,3); F.l(T+[(x1+3,HZ)],0,2)
    for a,b,w in ((13,77,9),(27,71,11),(44,66,9),(56,74,11),(72,72,9),(34,80,9),(79,80,8),(17,69,7),(63,65,7)): F.a(x0+a-w//2,b-3,x0+a+w//2,b+4,190,350,0); F.r(x0+a-w//2+2,b,x0+a+w//2-1,b+1,13)      # copas
    F.p([(65,HZ),(69,HZ-3),(75,HZ-4),(86,HZ-4),(91,HZ-1),(94,HZ)],1,0); F.r(71,HZ-1,85,HZ-1,0)
    F.c(76,HZ-9,86,HZ-4,1,0); F.p([(78,HZ-9),(79,HZ-27),(83,HZ-27),(84,HZ-9)],1,0); F.l([(79,HZ-14),(83,HZ-17)],0); F.l([(79,HZ-20),(83,HZ-23)],0); F.r(77,HZ-28,85,HZ-28,0); F.r(79,HZ-32,83,HZ-29,0); F.r(80,HZ-31,81,HZ-30,1); F.r(81,HZ-34,81,HZ-33,0)
    # gruas del muelle comercial y torre de luz
    grua(F,252,HZ,.62); grua(F,227,HZ,.94); F.r(213,34,213,HZ,0); F.r(210,33,216,34,0); F.r(211,31,215,31,0)
    # agua: rayas sueltas que se pierden en la bruma, y el sol en ella
    r=np.random.RandomState(3)
    for y in range(HZ+2,98,2):
        for _ in range(9): x=r.randint(0,276); F.r(x,y,x+r.randint(3,9),y,0)
        w=17-(y-HZ)//2; F.r(199-w,y,199+w,y,1); F.r(199-w+r.randint(0,6),y,199+w-r.randint(0,6),y,0)
    for x,y in ((60,40),(70,35),(150,40),(262,22)): F.a(x-6,y,x,y+5,190,345,0); F.a(x,y,x+6,y+5,195,350,0)       # gaviotas
    niebla(f,87,98,1)
# ---- piezas del puerto
def franja(P,x0,x1,y,F):
    """Dibujo que se repite cada columna de 7, con su primera fila en y"""
    for i,f in enumerate(F): P.r(x0,y+i,x1,y+i,[f])
def bolardo(P,x):
    """Bolardo de piedra: tronco de cono, collarin y casquete aplastado. x = centro"""
    P.p([(x-6,107),(x+5,107),(x+8,127),(x-9,127)],1,0); P.r(x-8,105,x+7,107,0); P.r(x-7,106,x+6,106,1); P.p([(x-6,105),(x-8,102),(x-5,99),(x+4,99),(x+7,102),(x+5,105)],1,0); P.l([(x+3,109),(x+5,125)],0); P.l([(x+1,109),(x+3,125)],['.','#'])
def cadena(n,P,x0,x1,y,f):
    """Cadena de ancla colgando entre dos bolardos: eslabon de canto, eslabon de frente con su travesanyo. Dos railes por vano"""
    xm=(x0+x1)//2; Y=lambda x:y+f*(1-abs(2*(x-x0)/(x1-x0)-1)**1.4); X=range(x0+7,x1-8,8)
    for x in X[::2]: P.l([(x-1,Y(x)+2),(x+9,Y(x+8)+2)],0,3)
    for x in X[1::2]: a,b=int(round(Y(x+1))),int(round(Y(x+7))); k=(a+b)//2; P.e(x-1,k-2,x+9,k+6,0); P.e(x+1,k,x+7,k+4,1); P.r(x+4,k,x+4,k+4,0)
    n.rail(x0,y,xm,y+f); n.rail(xm,y+f,x1,y)
def letras(n,P,x,y):
    """MARIN en letras corporeas de 32 de alto: cara blanca, filo fino y canto en sombra. Se patina por arriba"""
    L=[(35,[(0,31),(0,0),(9,0),(15,11),(21,0),(30,0),(30,31),(22,31),(22,14),(18,21),(12,21),(8,14),(8,31)],None),(28,[(0,31),(6,0),(18,0),(24,31),(16,31),(15,25),(9,25),(8,31)],[(11,18),(13,18),(12,10)]),
       (28,[(0,0),(17,0),(23,4),(23,14),(18,18),(24,31),(15,31),(10,20),(8,20),(8,31),(0,31)],[(9,8),(14,8),(15,9),(15,11),(14,12),(9,12)]),(14,[(0,0),(9,0),(9,31),(0,31)],None),(28,[(0,0),(8,0),(16,16),(16,0),(24,0),(24,31),(16,31),(8,15),(8,31),(0,31)],None)]
    x0=x
    for w,Q,h in L:
        im=Image.new('1',(40,40)); d=ImageDraw.Draw(im); d.polygon([(a+4,b+4) for a,b in Q],1,1); h and d.polygon([(a+4,b+4) for a,b in h],0,0); q=np.array(im); c=q.copy()
        for a in (-1,0,1):
            for b in (-1,0,1,2): c&=np.roll(q,(b,a),(0,1))
        for a in (3,2,1,0): P._p(q,x-4+a,y-4,0)
        P._p(c,x-4,y-4,1); x+=w
    P.p([(x-41,y-4),(x-36,y-12),(x-29,y-12),(x-34,y-4)],0); n.rail(x0,y,x-3,y,BORDE)
def bote(n,P,x0,x1,y,yb):
    """Bote de la darsena, proa a la derecha, con su cinton y el arco del toldo a popa: la borda se patina"""
    P.p([(x0,y),(x1-9,y),(x1+2,y-4),(x1-2,y+4),(x1-10,yb),(x0+5,yb)],1,0); P.l([(x0,y),(x1-9,y),(x1+2,y-4)],0,2); P.l([(x0+2,y+5),(x1-9,y+5),(x1-1,y+2)],0)
    P.a(x0+3,y-13,x0+17,y+7,180,360,0,2); P.r(x0+3,y-3,x0+4,y,0); P.r(x0+16,y-3,x0+17,y,0); P.p([(x0+4,y-9),(x0+7,y-12),(x0+13,y-12),(x0+16,y-9)],0); n.rail(x0,y,x1-6,y,BORDE)
def frontones(n,P,x,y,k=4,w=35,h=6):
    """Nave de frontones en arco: cada modulo, su ventanal en reticula y su porton. El tejado, a olas, son dos railes por modulo"""
    for i in range(k):
        a=x+i*w; m=a+(w+1)//2; Y=lambda q:y-h*(1-abs((q-m)/(w/2))**1.5)
        for q in range(a,a+w):
            t=int(round(Y(q))); P.r(q,t,q,BASE-1,1); P.r(q,t,q,t+1,0)
            if a+4<=q<a+w-3 and t+5<=y+6: P.r(q,t+4,q,y+7,1 if (q-a)%7 else 0); P.r(q,t+4,q,t+4,0)
        P.r(a+4,y+7,a+w-4,y+7,0); P.r(a+4,y+1,a+w-4,y+1,0); P.r(a+4,y,a+4,y+7,0); P.r(a+w-4,y,a+w-4,y+7,0)
        P.c(a+9,y+13,a+w-9,BASE-1,1,0); [P.r(a+9,q,a+w-9,q,0) for q in range(y+17,BASE-2,4)]
        for q in (a+4,a+w-6): P.r(q,y+13,q+1,y+22,0)
        P.r(a,y,a,BASE-1,0); n.rail(a,y,m,y-h,BORDE); n.rail(m,y-h,a+w,y,BORDE)
    P.r(x+k*w-1,y,x+k*w-1,BASE-1,0)
RED=['.#####.','#.###.#','##.#.##','###.###','##.#.##','#.###.#']
def redes(n,P,x0,x1):
    """Monton de redes a secar, con sus corchos"""
    mat(n,x0,x1,RED)
    for q in range(x0+12,x1-8,14): t=int(n.y(q)); P.e(q-3,t-2,q+2,t+3,1,0)
def arrastrero(n,P,x,y=106):
    """Arrastrero de casco blanco, proa a la derecha: portico en A a popa, puente adelantado y proa lanzada, que se patina como un trampolin"""
    K=BASE; z=lambda q:y-15*max(0,(q-x-147)/42)**1.5
    for q in range(x,x+190):
        t=int(round(z(q))); b=K-1 if q<x+172 else int(K-1-(q-x-172)*2)
        if b>t: P.r(q,t,q,b,1); P.r(q,t,q,t+1,0); P.r(q,t+5,q,t+5,0); b<K-1 and P.r(q,b-2,q,b,0)
    P.r(x,y,x+1,K-1,0); P.t(x+150,y+7,'XOUBA',0)
    for a,b in ((9,14),(32,27)):                                                                                  # portico en A
        P.p([(x+a-2,y),(x+b-2,y-42),(x+b+2,y-42),(x+a+2,y)],1,0); m=(a+b)/2; P.p([(x+a-2,y),(x+m-2,y-21),(x+m+2,y-21),(x+a+2,y)],0)
    P.c(x+7,y-46,x+34,y-41,1,0); P.r(x+10,y-22,x+31,y-20,0); [P.e(x+a,y-41,x+a+4,y-36,0) for a in (14,23)]
    a=x+98                                                                                                        # puente (columnas enteras: las ventanas no cuestan)
    P.r(a+1,y-32,a+33,y-1,1); P.r(a+1,y-32,a+1,y-1,0); P.r(a+33,y-32,a+33,y-1,0); P.r(a,y-34,a+34,y-32,0); P.r(a+7,y-28,a+27,y-22,['#.....#'])
    P.r(a+1,y-17,a+33,y-16,0); franja(P,a+7,a+27,y-11,OJOS); P.r(a+3,y-28,a+4,y-22,0); P.r(a+30,y-28,a+31,y-22,0)
    P.r(a+2,y-56,a+3,y-35,0); P.r(a,y-50,a+6,y-49,0); P.r(a,y-43,a+6,y-41,0)
    n.rail(x,y,x+147,y,BORDE); n.rail(x+147,y,x+189,y-15,BORDE)
def contenedor(P,x0,x1,y,t,h=24): P.r(x0,y,x1-1,y+h-1,t); P.r(x0,y,x1-1,y+1,0); P.r(x0,y+2,x1-1,y+2,['.######']); P.r(x0,y+h-2,x1-1,y+h-1,0)
def lonja(n,P,x0,x1):
    """La lonja, larga y baja: chapa, alero que se patina, ventanas en fila y su porton. A los lados, las mesas del pescado.
    Todo lo que se repite va por columnas; los cantos de las mesas y del porton comparten las pocas que cambian"""
    K=BASE; P.r(x0,76,x1-1,86,['######.','#######']); P.r(x0,74,x1-1,75,0); P.r(x0,88,x1-1,89,0); P.r(x0,87,x1-1,87,1); P.r(x0,90,x1-1,K-1,1); P.r(x0,92,x1-1,92,0); P.r(x0,97,x1-1,105,['##..###'])
    P.r(x0,74,x0+1,K-1,0); P.r(x1-2,74,x1-1,K-1,0); n.rail(x0,88,x1,88,BORDE)
    a=x1-77; b=a+21; P.r(a,93,b-1,K-1,['######.']); P.r(a,93,b-1,95,0); P.r(a,93,a+2,K-1,0); P.r(b-3,93,b-1,K-1,0)
    P.r(a,78,b-1,86,0); P.t(a+1,80,'L'); P.t(a+4,80,'ONXA')
    for p,q in ((x0,a+2),(b-3,x1-1)):
        P.r(p,111,q,K-1,1); P.r(p,111,q,112,0); franja(P,p+3,q-3,115,SARD); P.r(p,122,q,122,0); P.r(p,111,p+1,K-1,0); P.r(q-1,111,q,K-1,0); n.rail(p,111,q+1,111,BORDE)
FOTO=(382,50)                                               # esquina de la postal de 140x80 del menu (x en puntos, y en filas de campo)
def crea():
    n=Nivel('EL PUERTO',1); n.zonas=ZONAS; P=Pin(n.b,n.m); n.inicio=(88,1); fondo(n); K=128
    # ---- terreno
    cuartos(n); A,B=584,656
    perfil(n,(556,K),(A,120)); n.suelo(A,120,A+8,143); n.suelo(A+8,143,B-8,143); n.suelo(B-8,143,B,120); perfil(n,(B,120),(684,K))        # rampas de varada y darsena
    perfil(n,(1064,K),(1120,106),(1232,106),(1288,K))                                                                                      # chapas y contenedor
    loma(n,1316,1404,17)                                                                                                                 # monton de redes
    # ---- el muelle y el agua
    P.r(0,K,W-1,K+1,0); P.r(0,K+2,W-1,K+3,LOSA); P.r(0,K+4,W-1,H-1,AGUA)
    n.m[:K+4,A:B]=False; n.b[:K+4,A:B]=0
    mat(n,0,72,SILLAR); mat(n,1720,1791,SILLAR)
    for a,b in ((556,A-1),(B,684)): mat(n,a,b,1)
    P.r(A-2,120,A-1,K+3,0); P.r(B,120,B+1,K+3,0)
    # ---- paseo: bolardos y cadena
    for i in range(3): cadena(n,P,112+70*i,182+70*i,106,11)
    for i in range(4): bolardo(P,112+70*i)
    letras(n,P,385,96); bote(n,P,594,646,121,K+3); frontones(n,P,714,99); lonja(n,P,882,1029)
    # ---- contenedores bajo la grua portico. El que lleva colgado es una lata de sardinas
    mat(n,1064,1288,1); [P.r(q,int(n.y(q))+2,q+1,K-1,0) for q in (1081,1102,1250,1271)]
    P.r(1169,6,1231,14,['##...##','#.###.#']); P.r(1169,6,1231,7,0); P.r(1169,14,1231,15,0)
    for x,y1 in ((1169,82),(1225,K)):
        for y in range(6,y1): q=abs(y%12-6)//2; P.r(x,y,x+6,y,0); y%12 and P.r(x+1+q,y,x+2+q,y,1)
    contenedor(P,1120,1225,106,ONDA,22); contenedor(P,1120,1225,82,ONDA2); contenedor(P,1176,1225,58,ONDA3)
    P.r(1176,16,1224,57,1); franja(P,1176,1224,24,COLA); franja(P,1176,1224,38,SARD)
    for y in (30,31,34,47,50,51): P.r(1176,y,1224,y,0)
    for a,y in ((1120,82),(1176,58),(1176,30)): n.rail(a,y,1225,y,BORDE)
    redes(n,P,1316,1404); arrastrero(n,P,1470)
    P.r(1778,61,1784,83,0); P.r(1779,62,1783,69,1); P.r(1779,76,1783,83,1); P.r(1778,59,1784,60,0); P.r(1779,55,1783,58,1); P.l([(1779,58),(1779,55),(1781,53),(1783,55),(1783,58)],0)      # baliza de fin de muelle
    P.s(107,91,GAVIOTA); P.s(1485,52,GAVIOTA,1)
    # ---- objetos
    for c,y in ((75,K),(99,K),(148,K),(2,84),(241,K)): romper(n,P,c,CAJA,y)
    for x,y in ((217,74),(620,68),(955,50),(1360,72),(1752,46)): n.obj(1,x,y)
    n.obj(3,1200,30)
    for i,(x,y) in enumerate(((180,110),(451,96),(620,110),(784,90),(955,88),(1176,90),(1360,110),(1568,100),(1750,90))): n.obj(4,x,y,i)
    return n
