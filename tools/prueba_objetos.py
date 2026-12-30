#!/usr/bin/env python3
"""Prueba de src/objetos.s en el emulador. Copia el proyecto a una carpeta temporal, pone un nivel con objetos en el
sitio de dos parques (uno de noche y otro de dia), lo compila y lo juega.
Uso: tools/prueba_objetos.py [carpeta para las capturas]     (EMU=build/hw/emuhw para el emulador fiel; MODO=floppy para arrancar del Disk II)
Comprueba: chapas, cosas rotas, gato, zonas, cifras, avisos, modos libre y pique, volver a empezar sin recargar, que la pantalla coincida siempre con el mundo y los ciclos."""
import os,sys,shutil,subprocess,tempfile,random
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); SAL=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else None
NIVEL='''
from nivel import *
FOTO=(300,56)
def crea():
    c=%d; n=Nivel('PRUEBA',c); n.zonas=[]
    n.curva(28,72,BASE,84,-1); n.suelo(0,84,28,84)
    n.suelo(640,BASE,700,104); n.suelo(700,104,800,104); n.suelo(800,104,860,BASE)
    n.rellena_suelo(['#......','.......','...#...','.......'],2)
    for x0,x1,y in ((900,1000,110),(1300,1460,104)):
        n.caja(x0,y,x1,y+1,1-c); n.rail(x0,y,x1,y)
        for x in range(x0+6,x1,28): n.caja(x,y,x+1,BASE,1-c)
    def cajon(x0,w,h):
        b=int(n.y(x0)); n.caja(x0,b-h,x0+w-1,b-1,1-c)
        for y in range(b-h+4,b-1,6): n.caja(x0+1,y,x0+w-2,y,c)
        n.linea(x0+1,b-2,x0+w-2,b-h+1,c,2); n.rompibles.append((x0,x0+w)); n.obj(2,x0+w//2,b,(x0+w-1)//7-x0//7+1)
    for x0,w,h in ((140,21,20),(224,28,28),(378,14,34),(735,30,16),(1120,42,40)): cajon(x0,w,h)
    for x,y in ((180,122),(280,80),(500,125),(750,80),(1230,90)): n.obj(1,x,y)
    n.obj(3,1390,104)
    n.zonas+=['LA CUESTA','LA BARRA']; n.obj(4,560,BASE,0); n.obj(4,950,BASE,1)
    x=0
    rng=np.random.RandomState(4)
    while x<280:
        w=rng.randint(18,40); y0=rng.randint(34,66); n.f[y0:96,x:x+w-2]=1-c; n.f[y0+1:96,x+1:x+w-3]=c
        for yy in range(y0+4,92,6):
            for xx in range(x+4,min(278,x+w-5),5):
                if rng.rand()<.45: n.f[yy:yy+2,xx:xx+2]=1-c
        x+=w
    return n
'''
PARQUE=('mollabao','puerto')                               # de noche y de dia: la pista de pruebas ocupa el sitio de estos dos parques
def monta():
    D=tempfile.mkdtemp(prefix='lemongrind-ob-'); C=D+'/j'; shutil.copytree(R,C,ignore=shutil.ignore_patterns('.git','t','wav','web','v','__pycache__'))
    for i,p in enumerate(PARQUE): open(f'{C}/tools/niveles/{p}.py','w').write(NIVEL%i)
    r=subprocess.run([sys.executable,'tools/construye.py'],cwd=C,capture_output=True,text=True); assert not r.returncode,r.stdout+r.stderr
    return D,C
def juega(C,cielo):
    from driver import Juego,mosaico
    m=os.environ.get('MODO','block'); g=Juego(m,emu='build/hw/emuhw' if m=='floppy' else None).entra(cielo,1); mal=[]            # con Iago, y sin que salga la patrulla: lo suyo y las gamberradas de Odin, en prueba_policia.py
    for v in ('puntos','combo'): [g.po(g.a(v)+i,0) for i in range(3)]
    def ok(n,c,x=''): print('  ',"bien" if c else "MAL ",n,x); c or mal.append(n)
    def mem(): g.c('dumpmem m.bin'); g.regs(); b=open('m.bin','rb').read(); return b[:65536],b[65536:131072]
    def texto():
        a=g.w('msg'); s=''
        while (k:=g.pk(a)): s+=chr(k); a+=1
        return s
    def casa():
        """la pagina recien dibujada, en las columnas sin sprites, es exactamente lo que dicen la camara y la auxiliar"""
        M,A=mem(); p=M[g.a('page')]; cam=M[g.a('cam')]; n=0
        for y in range(40):
            if M[g.a('dmax')+p*40+y]: continue
            x=cam+y; top=A[0xB000+x]
            for r in range(144):
                f=r+16; d=0x2000+p*0x2000+((f&7)<<10)+(((f>>3)&7)<<7)+(f>>6)*40+y
                n+=M[d]!=(A[0x0800+(r//6)*256+(r%6)*40+y] if r<top else A[0x2000+r*256+x])
        return n
    # ob_init a peticion: un desvio en el bucle, con la llamada en $0380
    b=g.a('bucle'); en=g.pk(b+1,2); ini=g.a('ob_init'); red=g.a('redraw_all'); k=0x380
    for i,v in enumerate([0xAD,0xBF,3,0xF0,9,0x9C,0xBF,3,0x20,ini&255,ini>>8,0x20,red&255,red>>8,0x4C,en[0],en[1]]): g.po(k+i,v)
    g.po(0x3BF,0); g.po(b+1,k&255); g.po(b+2,k>>8)
    def reinicia():
        g.po(0x3BF,1); g.hasta('bucle'); g.hasta('bucle')
    def va(x,y,v=3,st=0):
        g.hasta('bucle'); g.mando(der=1)
        for n,w in (('pxl',x&255),('pxh',x>>8),('pyl',y+64),('st',st),('vsl',0),('vsh',v),('vxh',v),('vyl',0),('vyh',0),('vert',0),('cam',max(0,min(216,x//7-13)))): g.po(n,w)
    co=[]; cd=[]; ct=[]; fs=[]; de=0; GATO=('CONSEGUIDO: GATO LIMoN','CONSEGUIDO: GATA SARDINA')[cielo]
    def anda(k,jit=None):          # k fotogramas midiendo y comparando la pantalla
        nonlocal de
        for i in range(k):
            g.hasta('bucle',90); g.po('po_e',255); t=g.regs()['cyc']; g.hasta('objetos',90); a=g.regs()['cyc']; g.hasta('camera'); co.append(g.regs()['cyc']-a)
            g.hasta('render')
            if jit: g.po('cam',jit(i))
            g.hasta('ob_dibuja'); a=g.regs()['cyc']; g.hasta('po_dibuja'); cd.append(g.regs()['cyc']-a)
            g.hasta('flip'); i>1 and ct.append(g.regs()['cyc']-t); e=casa(); de+=e>0   # los dos primeros, tras el salto, repintan toda la pantalla: no cuentan
            if e: print('     pantalla distinta:',e,'octetos, px',g.w('pxl'),'cam',g.pk('cam'))
    def foto():
        if SAL: f=f'{SAL}/ob{cielo}_{len(fs)}.ppm'; g.foto(f); fs.append(f)
    reinicia(); _,A0=mem(); est=lambda: (g.pk('n_chapas'),g.pk('n_rotos'),g.pk('obj_hechos'),g.pk('ob_avisos'))
    ok('ob_init deja todo a cero',est()==(0,0,0,0),est())
    va(90,128); anda(12); foto(); anda(4); ok('rompe el primero',g.pk('n_rotos')==1 and texto()=='1 DE 5 A TROZOS',texto()); foto(); anda(12); foto(); ok('coge la primera chapa',g.pk('n_chapas')==1 and texto()=='1 DE 5 CHAPAS',texto())
    _,A=mem(); ok('el TOP de lo roto baja a los cascotes',all(A[0xB000+c]==121 for c in (20,21,22)),[A[0xB000+c] for c in range(18,25)]); ok('las columnas de al lado no cambian',all(A[0x2000+r*256+c]==A0[0x2000+r*256+c] for r in range(144) for c in (*range(20),*range(23,256))))
    ok('encima y debajo de los cascotes, tampoco',all(A[0x2000+r*256+c]==A0[0x2000+r*256+c] for r in (*range(121),*range(128,144)) for c in (20,21,22)))
    va(230,60,2,1); anda(20); foto(); ok('cae encima y tambien lo rompe',g.pk('n_rotos')==2)
    va(262,100,2,1); anda(10); ok('segunda chapa, en el aire',g.pk('n_chapas')==2,texto())
    va(340,128); anda(16); va(470,128); anda(16); ok('van 3 y 3',est()[:2]==(3,3),est())
    va(520,128); anda(20); ok('zona anunciada',texto()=='LA CUESTA',texto()); n=g.pk('msgn'); va(545,128); anda(8); ok('y una sola vez',g.pk('msgn')==n)
    g.po('combo',1); va(925,128); anda(10); ok('con un combo a medias no molesta',g.pk('msgn')==n); g.po('combo',0); va(925,128); anda(10); ok('la otra zona',texto()=='LA BARRA',texto())
    va(690,104); anda(24); foto(); va(740,100,1,1); anda(6); ok('van 4 y 4 (encima de una meseta)',est()[:2]==(4,4),est())
    va(1090,128); anda(12); ok('los 5 rotos: objetivo y aviso',est()==(4,5,8,8) and texto()=='CONSEGUIDO: TODO ROTO',(est(),texto())); foto()
    va(1212,100,2,1); anda(8); ok('las 5 chapas: objetivo y aviso',est()==(5,5,12,12) and texto()=='CONSEGUIDO: 5 CHAPAS',(est(),texto()))
    g.po('ob_avisos',0); va(1340,104,3); anda(12); foto(); anda(6); foto(); ok('el gato: objetivo, aviso y su nombre',est()[2:]==(28,16) and texto()==GATO,(est(),texto())); n=g.pk('msgn'); va(1380,104,0); anda(20); foto(); ok('maulla una vez',g.pk('msgn')==n)
    g.po('ob_avisos',0); u=[g.pk(g.a('ob_umb')+cielo*6+i) for i in range(6)]
    def pts(b): [g.po(g.a('puntos')+i,v) for i,v in enumerate(b)]; g.cuadros(3); return est()[2:]
    pts([0x99,u[1]-0x10 if u[1]&0xF0 else u[1],u[2]]) if u[1] else None
    ok('por debajo de la cifra, nada',est()[2:]==(28,0),est()); ok('cifra justa: PUNTOS',pts(u[:3])==(29,1),texto()); n=int('%02x%02x%02x'%tuple(u[5:2:-1]))-1
    ok('una menos que la de LOCOS, nada',pts(bytes.fromhex(f'{n:06d}')[::-1])==(29,1)); ok('PUNTOS DE LOCOS',pts(u[3:])==(31,3),texto())
    pts([0,0,0]); reinicia(); pts(u[3:]); ok('un combo que pasa las dos cifras de golpe da las dos',est()[2:]==(3,3),est())
    va(90,128); anda(16); ok('y su aviso no lo tapa lo que se rompe despues',(g.pk('n_rotos'),texto())==(1,'CONSEGUIDO: PUNTOS DE LOCOS'),texto()); anda(40); va(340,128); anda(16); ok('pasados dos segundos, si',texto()[1:]==' DE 5 A TROZOS',texto())
    pts([0,0,0]); reinicia(); _,A=mem(); ok('volver a empezar sin recargar deja el mundo como estaba',A[0x800:0xBF00]==A0[0x800:0xBF00]); ok('y todo a cero',est()==(0,0,0,0)); anda(3)
    va(90,128); anda(16); ok('y se puede volver a romper',g.pk('n_rotos')==1); reinicia()
    rnd=random.Random(3)                                       # la camara va y viene una columna mientras se rompe
    for x,y in ((205,128),(355,128),(1090,128))*8: reinicia(); va(x,y,5); b=g.pk('cam'); anda(12,lambda i:b+rnd.randint(0,1))
    reinicia(); ok(f'pantalla igual al mundo en {len(co)} fotogramas',de==0,f'{de} distintos')
    g.po('modo',1); reinicia(); va(1340,104,3); anda(20); ok('en el modo libre el gato solo se presenta, y nada es un objetivo',texto()==GATO[12:] and est()[3]==0,(texto(),est())); pts(u[3:]); ok('ni las cifras',est()[2:]==(16,0),est()); pts([0,0,0])
    g.po('modo',2); reinicia(); va(90,128); anda(30); ok('en el pique se rompe, pero no hay chapas',est()[0]==0<est()[1],est()); va(1340,104); anda(18); ok('ni gato',est()[2]==0); foto(); g.po('modo',0)
    q=[]
    def dib():                                                 # chapas y gato (324 octetos seguidos): pares opaco, dato; y el paquete del patinador con la patrulla
        L=g.pk('S_CHAPA1',324); return [(a^127,b) for a,b in zip(L[::2],L[1::2])],g.pk(0x9800,0x2800)
    for v in (cielo,1-cielo,cielo): g.po(g.a('LVO')+5,v); reinicia(); q.append(dib())
    ok('chapas y gato cambian de color con el cielo, y vuelven; patinador y patrulla, siempre igual',q[0]==q[2] and q[0][1]==q[1][1] and all(a==c and d==a^b for (a,b),(c,d) in zip(q[0][0],q[1][0])))
    ok('ob_dibuja en 4.500 ciclos',max(cd)<=4500,f'media {sum(cd)//len(cd)}, max {max(cd)}'); print(f'       objetos: media {sum(co)//len(co)}, max {max(co)} (al romper); fotograma entero: media {sum(ct)//len(ct)}, max {max(ct)} de 40560')
    if SAL: mosaico(fs,f'{SAL}/objetos{cielo}.png',3); [os.remove(f) for f in fs]
    g.cierra(); return mal
if __name__=='__main__':
    if SAL: os.makedirs(SAL,exist_ok=True)
    m=[]; D,C=monta(); os.chdir(C); sys.path.insert(0,C+'/tools')
    try:
        for c in (0,1): print('de dia (cielo claro)' if c else 'de noche'); m+=juega(C,c)
    finally: os.chdir(R); shutil.rmtree(D)
    sys.exit(f'{len(m)} fallos' if m else 0)
