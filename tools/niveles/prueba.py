from nivel import *
def crea():
    n=Nivel('PRUEBA')
    n.curva(28,72,BASE,84,-1); n.suelo(0,84,28,84)
    n.curva(1720,1764,BASE,84,1); n.suelo(1764,84,1791,84)
    n.suelo(300,BASE,348,100); n.suelo(348,100,352,BASE)         # rampa con salto
    n.suelo(440,BASE,444,100); n.suelo(444,100,560,100); n.suelo(560,100,564,BASE); n.muros|={110,140}
    n.suelo(700,BASE,740,112); n.suelo(740,112,780,BASE)          # joroba
    n.suelo(900,BASE,960,96); n.suelo(960,96,1040,96); n.suelo(1040,96,1100,BASE)
    n.rellena_suelo(['#......','.......','...#...','.......'],2)
    for x0,x1,y in ((820,890,112),(1160,1300,110),(1330,1460,104),(1520,1640,112)):
        n.linea(x0,y,x1,y,1,2)
        for x in range(x0+6,x1,28): n.linea(x,y,x,BASE,1); n.linea(x+1,y,x+1,BASE,1)
        n.rail(x0,y,x1,y)
    n.rail(444,100,560,100,BORDE)
    for x in range(200,1700,210):                               # farolas
        n.caja(x,60,x+1,int(n.y(x))); n.caja(x-5,57,x+6,60)
    rng=np.random.RandomState(4)                                # fondo: bloques con ventanas
    x=0
    while x<280:
        w=rng.randint(18,40); h=rng.randint(30,62); y0=96-h
        n.f[y0:96,x:x+w-2]=0; n.f[y0,x:x+w-2]=1; n.f[y0:96,x:x+1]=1
        for yy in range(y0+4,92,6):
            for xx in range(x+4,min(278,x+w-5),5):
                if rng.rand()<.45: n.f[yy:yy+2,xx:xx+2]=1
        x+=w
    for _ in range(40): n.f[rng.randint(0,34),rng.randint(0,280)]=1
    return n
