"""EL METRO: la estacion de madrugada, con el ultimo tren parado en el anden. Vestibulo arriba, vias abajo y un gato en el semaforo."""
from piezas_b import *
TORNO=["   ########   ","  #........#  ","  #.##..##.#  ","  #........#  ","  ##########  ","  #...##...#  ","###..####..###","  #...##...#  ","  #..#..#..#  ","###.#....#.###","  #........#  ","  #.######.#  ","  #.#....#.#  ","  #.######.#  ","  #........#  ","  #........#  ","  ##########  ","  #........#  "," ############ ","##############"]
ANDEN=["#.#.#.#",".......",".......","..#....",".......",".......",".....#.","......."]
AZULEJO=["######.","######.","######.","######.","#####..","......."]
TREN=["#######","#######",".......","##.####","#######",".......",".#####.",".#####.",".#...#.",".#.#.#.",".#...#.",".#####.",".#####.",".#####.",".......","#######","#######",".......","###.###","###.###",".......","#######",".......","..#.#..","#######","#.....#","#.#.#.#",".......",".......","......."]
PUERTA=["##############","##############","..............","######..######","##############","..............","#.###.##.###.#","#.###.##.###.#","#.###.##.###.#","#.###.##.###.#","#.###.##.###.#","#.###.##.###.#","#.....##.....#","######..######","######..######","######..######","######..######","######..######","######..######","######..######","######..######","######..######","..............","##############","##############",".............."]
SEMAFORO=["  ##########  "," ############ "," ###......### "," ##..####..## "," ##..####..## "," ###......### "," ############ "," ###......### "," ##..#..#..## "," ##..#..#..## "," ###......### "," ############ ","  ##########  "]
CABINA=["###########   ","############  ","..........##  ","########...#  ","########.#.## ",".......#.#..# ","######.#.##.# ","#....#.#.##.# ","#.##.#.#.##.##","#.##.#.#.###.#","#....#.#.###.#","#.##.#.#.....#","######.#######",".......#######","#######.....##","#######.###.##",".......#.#.#.#","########.###.#","########.....#",".......#######","#######......#",".............#","############# ",".............."]
def fondo(n):
    """Boveda en fuga con sus lamparas y, al fondo, los faros del ultimo tren"""
    L=Lienzo(n,True); cx,cy=140,74
    def f(x,y):
        dx,dy=(x-cx)/1.45,(y-cy)*1.0; r=np.hypot(dx,dy)+.01; z=112/r; t=np.abs(np.arctan2(dx,-dy)); a=(z*1.6)%1
        v=.13+.36*np.exp(-np.abs(t-.62)*2.2)*(.5+.5*np.cos((a-.5)*2*np.pi))+.05*(y<cy)
        v=np.where(np.abs(t-.62)<.10,np.where((a>.3)&(a<.72)&(z>1.25),1.,v),v)                                  # tubos de luz
        v=np.where((a<.17)&(z<9),.62-.25*(t>1.2),v); v=np.where((a>=.17)&(a<.23)&(z<6),0,v)            # costillas
        v=np.where((np.abs(t-1.25)<.02)|(np.abs(t-1.42)<.015),.9,v)                                    # cenefa de azulejo
        v=np.where(z>10,0,v)
        return np.clip(v*np.clip((92-y)/14,0,1),0,1)
    L.gris(0,0,279,95,f)
    L.disco(cx,cy,10,0,None,9); L.aro(cx,cy,11,1,10)                                                  # la boca del tunel y el tren
    L.caja(cx-6,cy-6,cx+6,cy+6,0,1); L.caja(cx-4,cy-4,cx+4,cy-1,1); L.disco(cx-4,cy+3,1,1); L.disco(cx+4,cy+3,1,1); L.caja(cx-1,cy+2,cx+1,cy+2,1)
    def cartel(x,y,t,e=1):
        w=ancho(t,e); L.caja(x-w//2-5,y-1,x+w//2+4,y+7*e+5,0); L.caja(x-w//2-4,y,x+w//2+3,y+7*e+4,1); L.txt(x-w//2,y+2+e//2,t,0,e)
        for k in (-w//2+4,w//2-5): L.caja(x+k,0,x+k,y-1,1); L.caja(x+k-1,0,x+k-1,y-1,0); L.caja(x+k+1,0,x+k+1,y-1,0)
    cartel(44,8,'PUERTO LIJA'); L.caja(214,0,234,10,0); L.caja(216,0,216,14,1); L.caja(232,0,232,14,1)
    L.disco(224,20,13,0); L.disco(224,20,12,1); L.disco(224,20,10,0); L.disco(224,20,9,1); L.trazo([(224,20),(224,14)],0,1); L.trazo([(224,20),(228,22)],0,2)      # el reloj
    for k in range(12): L.caja(224+round(8*math.sin(k*math.pi/6)),20-round(8*math.cos(k*math.pi/6)),224+round(8*math.sin(k*math.pi/6)),20-round(8*math.cos(k*math.pi/6)),0)
    n.f[96:]=0
def escalera(n,x0,x1,L):
    """Peldanyos sobre una rampa: huella blanca y tabica negra"""
    for x in range(x0,x1):
        y=int(round(n.y(x))); L.caja(x,y,x,y+1,1); L.caja(x,y+2,x,y+2,0)
        if y%4==0: L.caja(x,y+3,x,y+3,1)
def baranda(n,L,x0,y0,x1,y1,h,paso=28):
    """Pasamanos (rail) y sus postes, h puntos por encima del suelo"""
    n.linea(x0,y0,x1,y1,1,2); n.rail(x0,y0,x1,y1)
    for x in range(x0+2,x1,paso): y=y0+(y1-y0)*(x-x0)//(x1-x0); L.caja(x,y+2,x+1,y+h,1)
def banco(n,L,x0,x1,y,yb):
    """Banco corrido de listones (borde)"""
    for x in range(x0,x1,7): L.pon(x,y,["#######","#######",".......","######.",".......","######.","......."])
    for x in (x0,x1-7): L.pon(x,y+7,["..###..","..#.#..","..#.#..","..#.#..","..#.#..",".#####.",".#####."][:yb-y-7])
    n.rail(x0,y,x1,y,BORDE)
def gato(n,L,x,y):
    """Cartel de SE BUSCA: 42 x 42"""
    L.caja(x,y,x+41,y+41,1,0); L.caja(x,y,x+41,y,1); L.caja(x+2,y+2,x+39,y+39,1,0); L.txt(x+9,y+5,'BUSCO',0); cx,cy=x+21,y+25
    L.disco(cx,cy,9,0,None,7); L.poli([(cx-9,cy-1),(cx-8,cy-11),(cx-2,cy-6)],0); L.poli([(cx+9,cy-1),(cx+8,cy-11),(cx+2,cy-6)],0)
    for d in (-1,1):
        L.caja(cx+d*4-1,cy-2,cx+d*4+1,cy,1); L.caja(cx+d*4,cy-2,cx+d*4,cy,0)
        for k in (1,4): L.trazo([(cx+d*4,cy+3),(cx+d*8,cy+k+1)],1); L.trazo([(cx+d*9,cy+k+1),(cx+d*13,cy+k)],0)
    L.caja(cx-1,cy+2,cx+1,cy+2,1); L.caja(x+8,y+35,x+33,y+35,["#.#.###"])
def crea():
    n=Nivel('METRO',0); n.zonas=[]; n.altos=[]; n.inicio=(100,1); L=Lienzo(n); fondo(n)
    # ---- suelo
    n.suelo(0,76,28,76); n.curva(28,72,120,76,-1); n.suelo(72,120,364,120); n.suelo(364,120,448,94); n.suelo(448,94,672,94); n.suelo(672,94,756,120)
    n.suelo(756,120,1036,120); n.suelo(1036,120,1072,130); n.suelo(1072,130,1288,130); n.suelo(1288,130,1324,120)
    n.suelo(1324,120,1372,120); n.suelo(1372,120,1416,107); n.suelo(1416,107,1468,107); n.suelo(1468,107,1512,120); n.suelo(1512,120,1720,120)
    n.curva(1720,1764,120,76,1); n.suelo(1764,76,1791,76); n.g[-1]=76
    for x0,x1,t,a in ((0,72,AZULEJO,120),(72,392,ANDEN,124),(364,756,AZULEJO,97),(756,1064,ANDEN,124),(1064,1288,ANDEN,124),(1288,1720,ANDEN,124),(1720,1792,AZULEJO,120)): terreno(n,x0,x1,t,2,1,a)
    escalera(n,364,448,L); escalera(n,672,756,L)
    # ---- anden 1
    banco(n,L,126,196,106,120); banco(n,L,231,301,106,120)
    baranda(n,L,364,103,448,77,17)
    gato(n,L,147,58)
    # ---- vestibulo: taquilla y tornos
    L.caja(462,78,517,93,["#######","#.....#","#.###.#","#.#.#.#","#.###.#","#.....#","#######","......."]); L.caja(462,78,517,79,1); n.rail(462,78,518,78,BORDE)
    baranda(n,L,616,77,672,77,17,99); baranda(n,L,672,77,756,103,17)
    # ---- el tren parado
    for x in range(735,1015,7): L.pon(x,90,TREN)
    for x in (770,868,966): L.pon(x,90,PUERTA)
    L.pon(735,90,[" ######","#######"]+["#......"]*24); L.pon(1001,90,CABINA)
    n.rail(735,90,1015,90,BORDE); banco(n,L,882,952,106,120)
    # ---- la via muerta
    L.caja(1043,78,1190,82,["#######",".......","##.####",".......","#######"][::-1]); n.rail(1043,78,1190,78)
    for x in (1043,1184): L.caja(x,78,x+5,83,1); L.caja(x+1,84,x+4,129,["#######","#######","#######","......."])
    L.caja(1078,124,1273,125,1); n.rail(1078,124,1274,124)
    for x in range(1078,1274,7): L.pon(x,126,["..###..","..###.."," ##### "," ##### "])
    L.pon(1232,42,SEMAFORO); L.caja(1238,55,1239,129,1); n.obj(3,1239,41)
    # ---- anden cerrado: la obra
    L.caja(1414,93,1469,100,["###....",".###...","..###..","...###.","....###","#....##","##....#"]); L.caja(1414,92,1469,93,1); L.caja(1414,100,1469,101,1)
    for x in (1416,1466): L.caja(x,102,x+1,106,1)
    gato(n,L,1575,58); n.rail(1414,92,1470,92); banco(n,L,1561,1631,106,120)
    # ---- objetos
    for x,y in ((329,120),(539,94),(1337,120),(1778,76)): rompible(n,x,y,TORNO)      # el ultimo, en lo alto del tubo
    rompible(n,1176,78,TORNO,alto=True)                                        # y este, en la punta de la viga
    for x,y in ((36,38),(406,50),(875,60),(1064,50),(1442,52)): n.obj(1,x,y)
    for t,x,y in (('ANDeN UNO',210,120),('EL VESTiBULO',560,94),('EL uLTIMO TREN',875,120),('ViA MUERTA',1176,130),('EN OBRAS',1442,107),('ANDeN CERRADO',1596,120)): zona(n,t,x,y)
    zocalo(n,132,ANDEN[1:]+ANDEN[:1]); return revisa(n)
