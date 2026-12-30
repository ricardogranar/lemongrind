#!/usr/bin/env python3
"""Prueba de la patrulla (src/policia.s) y de las habilidades de los tres patinadores, en el emulador.
Uso, tras tools/construye.py: tools/prueba_policia.py [nombre...] [-v]     (EMU=build/hw/emuhw para el emulador fiel)
Deja en build/t/ un mosaico con la persecucion de noche y de dia (policia.png)."""
import sys,os; sys.path[:0]=['tools','tools/niveles']
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from driver import *
import recursos,policia as dibujos
from nivel import Nivel,BASE
ROLL,AIR,GRIND,BAIL=range(4); NADA,CORRE,PLOF,MULTA,VA=range(5); FOSO=206; OBJS=0x1D80+328; LEY=28
D='build/t/'
def pista():
    """llana, con los tubos de los extremos, un foso, un bordillo de 6 filas, un muro de 30 y un rail: que estas cuentas no dependan de como sean los parques"""
    n=Nivel('PISTA'); n.curva(28,72,BASE,84,-1); n.suelo(0,84,28,84); n.curva(1720,1764,BASE,84,1); n.suelo(1764,84,1791,84); n.suelo(1300,143,1340,143)
    n.suelo(1080,122,1120,122); n.suelo(1152,98,1192,98); n.muros|={269,280,287,298}; n.rail(900,104,1060,104); return n
class Partida(Juego):
    def __init__(s,parque=0,quien=0,modo=0,suya=False):
        """suya: con el suelo y los railes del parque; si no, los de `pista` (el dibujo no cambia)"""
        super().__init__(); s.entra(parque,quien,modo)
        if not suya: n=pista(); D=n.datos(); s.c(*[f'poke {0x1A00+i:x} {v:x}' for i,v in enumerate(D['suelo']+D['pend']+n.tabla_objetos()[:328])])
        s.gh=s.pk('gh',448); s.tapa(); s.po('obj_hechos',31)                       # sin avisos de objetivos de por medio
    def tapa(s):
        """nada de chapas, gato, zonas ni cosas que romper: solo el patinador y la patrulla"""
        for i in range(52): a=OBJS+i*6; s.po(a,s.pk(a)|0x80)
    def cm(s): s.hasta('bucle',60)
    def v(s,n): return s.pk(n)
    def sig(s,n): v=s.pk(n); return v-256*(v>127)
    def bcd(s,n): return int(''.join(f'{x:02x}' for x in reversed(s.pk(n,3))))
    def pun(s,n):
        for i in range(3): s.po(s.a('puntos')+i,int(str(n//100**i%100),16))
    def msg(s): a=s.w('msg'); return bytes(s.pk(a,28)).split(b'\0')[0].decode('ascii') if a else ''
    def pon(s,x,v=0,y=None,st=ROLL,face=0,cam=None):
        """el patinador, en el suelo y quieto o en marcha, con la camara en su sitio"""
        s.cm(); s.mando(); y=(s.gh[x//4] if y is None else y+64)
        for n,w in (('pxl',x&255),('pxh',x>>8),('pxf',0),('pyl',y),('pyf',0),('st',st),('stt',20),('face',128 if face else 0),('vsl',0),('vsh',v),('vxl',0),('vxh',v),('vyl',0),('vyh',0),('vert',0),('blq',0),('blt',0),('crch',0),('ang',0),
            ('enf',0),('parp',0),('msgp',0),('mult',0),('tcob',0),('man',0),('equi',0),('fase',0),('cam',max(0,min(216,(x-(192 if face else 88))//7)) if cam is None else cam),('camf',0),('camv',0),('t_min',1),('t_seg',0x30)): s.po(n,w)
        for i in range(3): s.po(s.a('combo')+i,0)
    def poli(s,x,est=CORRE,cara=0,**k):
        """la patrulla con el centro en x"""
        c=(x-7)//7; z=dict(po_st=est,po_c=c,po_s=x-7-c*7,po_h=0,po_y=s.gh[x//4],po_f=128 if cara else 0,po_ds=0,po_t=50,po_p=0,po_q=150,po_l=0,po_r=0,po_b=0); z.update(k)
        s.po('po_x',x&255); s.po(s.a('po_x')+1,x>>8); [s.po(n,w) for n,w in z.items()]; s.po('po_ds',128 if s.w('pxl')<x else 0)
    def px(s): return s.w('po_x')
def exige(c,*a): 
    if not c: raise AssertionError(' '.join(map(str,a)))
P=[]
def prueba(f): P.append(f); return f
@prueba
def aparicion():
    """Sale sola a los 25 s, por detras, sobre suelo firme, con sirena y aviso; y corre hacia el patinador"""
    o=[]
    for q,cara in ((1,0),(1,1)):
        g=Partida(0,q); n=0; g.pon(560 if not cara else 1500,0,face=cara); t0=g.v('t_min')*60+30
        while g.v('po_st')==NADA:
            n+=1; g.cm(); exige(n<700,'no sale')
            if n%200==0: g.pon(560 if not cara else 1500,0,face=cara)
        c,cam=g.v('po_c'),g.v('cam'); exige(610<n<640,'sale en el fotograma',n); exige(abs(c-(cam+40 if cara else cam-2))<=1,'columna',c,cam); exige(g.v('po_y')==g.gh[g.px()//4]<FOSO); exige(g.v('po_f')==(128 if cara else 0))
        exige(g.msg()=='{OJO, QUE VIENE LA LOCAL!',g.msg()); exige(g.v('sfx_p')==6,'sin sirena'); d=g.v('po_d'); g.cuadros(12); exige(g.v('po_d')<d-25,'no se acerca',d,g.v('po_d')); o.append(f'{n} fotogramas, a {d} puntos'); g.cierra()
    return '; '.join(o)
@prueba
def cuando_no():
    """Ni en la cuenta atras, ni con el patinador por los suelos, ni sin sitio o tiempo por delante, ni en los ultimos 10 s, ni en la prorroga; el aviso de un objetivo manda"""
    g=Juego().entra(0,1,0,quieto=True); g.po('po_e',0)
    while g.v('p_cta') if hasattr(g,'v') else g.pk('p_cta'): exige(g.pk('po_st')==NADA,'en la cuenta atras'); g.cuadros(1)
    g.cierra(); g=Partida(0,1)
    def sale(**k):
        g.pon(k.pop('x',600),0,face=k.pop('face',0)); g.po('po_st',0); g.po('po_e',0); f=k.pop('cada',None)
        for n,w in k.items(): g.po(n,w)
        for _ in range(9):
            if f: f()
            g.cm()
            if g.v('po_st'): return True
        return False
    exige(sale(),'aqui si'); exige(not sale(t_min=0,t_seg=0x20),'a 20 s del final'); exige(not sale(t_min=0,t_seg=0,mult=3,cada=lambda:g.po('tcob',0)),'prorroga'); exige(not sale(x=1600),'con el final del parque encima'); exige(not sale(x=200,face=1),'con el principio encima')
    exige(not sale(cada=lambda:g.po('msgp',50)),'tapa el aviso de un objetivo'); exige(not sale(cada=lambda:(g.po('st',BAIL),g.po('stt',5),g.po('msgp',0))),'con el patinador por los suelos'); exige(not sale(cada=lambda:g.po('parp',20)),'mientras reaparece')
    g.pon(600,0); g.poli(500); g.po('t_min',0); g.po('t_seg',0x10); g.po('p_fr',20); g.cuadros(3); exige(g.v('po_b')&2 and g.v('po_st')==PLOF and g.v('po_esq')==1,'a 10 s del final no se retira'); g.cierra()
    g=Partida(0,1)                                                # con un foso entre medias, tampoco
    g.pon(1400,0); g.po('cam',181); g.po('po_e',0); r=[]
    for _ in range(9): g.po('cam',181); g.cm(); r.append(g.v('po_st'))
    exige(not any(r),'sale al otro lado del foso'); g.cierra()
@prueba
def multa():
    """Lo alcanza: caida corta, su motivo, 1.000 puntos menos (sin bajar de 0) y se marcha tan contento"""
    g=Partida(0,0); o=[]
    for tiene,queda in ((5000,4000),(12300,11300),(100000,99000),(1000,0),(300,0),(0,0)):
        g.pon(600,0); g.pun(tiene); g.po('po_mul',0); g.poli(560); n=0
        while g.v('st')!=BAIL: n+=1; g.cm(); exige(n<40,'no lo pilla'); 
        exige(g.bcd('puntos')==queda,tiene,'->',g.bcd('puntos')); exige(g.msg()=='MULTA: -1.000',g.msg()); exige(g.v('po_mul')==1 and g.v('po_st')==MULTA); exige(g.v('sfx_p')==8); f=0
        while g.v('st')==BAIL: f+=1; g.cm()
        exige(15<=f<=30,'por los suelos',f); o.append(n)
        while g.v('po_st')==MULTA: g.cm()
        exige(g.v('po_st')==VA); k=0
        while g.v('po_st'): k+=1; g.cm(); exige(k<80,'no se va'); 
        exige(g.v('po_mul')==1 and g.v('po_e')>150,'espera',g.v('po_e'))
    g.pon(600,0); g.pun(5000); g.poli(592); g.po('mult',4); g.po('combo',0); g.po(g.a('combo')+1,2); g.po('tcob',0); g.cm(); g.cm(); exige(g.bcd('puntos')==4800,'el combo a medias se cobra antes',g.bcd('puntos'))
    g.pon(600,0); g.pun(5000); g.poli(592); m=g.v('msgn'); g.po('msgp',50); g.cm(); g.cm(); exige(g.v('st')==BAIL and g.v('msgn')==m,'tapa el aviso de un objetivo'); g.cierra()
    return f'lo alcanza en {o[0]} fotogramas a 40 puntos'
@prueba
def intocable():
    """En un rail, en el aire, por el suelo o reapareciendo no lo toca; al que se levanta le deja un respiro"""
    g=Partida(0,1); r=pista().railes[0]; x=r[0]+10
    g.po('po_rec',1); g.pon(x,3,y=r[1]-6,st=AIR); g.po('vyh',2); g.mando(salto=1); g.cuadros(4); exige(g.v('st')==GRIND,'no se engancha al rail',g.v('st')); k=0
    while g.v('st')==GRIND: g.poli(g.w('pxl')); g.po('equi',5); g.cm(); k+=1; exige(g.v('po_mul')==0,'multa en un rail')
    exige(k>8,k)
    g.pon(600,3,y=60,st=AIR); g.poli(600); k=0
    while g.v('st')==AIR: k+=1; g.po('po_st',CORRE); g.po('po_b',1); g.cm()
    exige(k>8 and g.v('po_mul')==0,'multa en el aire')
    g.pon(600,0); g.poli(560); g.po('st',BAIL); g.po('stt',2); g.po('crch',1); n=m=0
    while g.v('st')==BAIL: n+=1; g.cm(); exige(g.v('po_mul')==0,'multa por los suelos')
    while not g.v('po_mul'): m+=1; g.po('vsl',0); g.po('vsh',0); g.cm(); exige(m<90,'ya no lo pilla')
    exige(m>=30,'respiro de',m,'fotogramas')
    g.pon(600,0); g.poli(600); g.po('po_mul',0); g.po('parp',30); g.cm(); g.cm(); exige(g.v('po_st')==PLOF,'reapareciendo'); g.cuadros(40); exige(g.v('po_mul')==0,'multa al que reaparece'); g.cierra()
    return f'{m} fotogramas de respiro'
@prueba
def por_encima():
    """Se planta si se le viene encima; saltarlo es POR ENCIMA DE LA LEY, una vez por persecucion, y lo deja patidifuso"""
    g=Partida(0,1); g.po('po_rec',1); g.pon(560,4); g.poli(660,cara=1); g.mando(der=1,salto=1); g.cuadros(6); exige(g.v('po_p')>0,'no se planta'); c=g.v('po_c')
    g.mando(der=1); k=0
    while g.v('po_st')==CORRE: k+=1; g.cm(); exige(k<40 and g.v('po_mul')==0,'no lo salta'); 
    exige(g.v('po_c')==c,'se ha movido'); exige(g.v('po_st')==PLOF and g.msg()=='POR ENCIMA DE LA LEY',g.msg()); v=g.bcd('combo'); exige(g.v('mult')>=1 and v>=500,v); n=0
    while g.v('po_st')==PLOF: n+=1; g.cm(); g.po('po_q',150)
    exige(45<=n<=52,'patidifuso',n); exige(g.v('po_st')==CORRE,'no sigue'); u=g.v(g.a('usos')+LEY); exige(u==1,u)
    g.pon(600,4,y=70,st=AIR); g.poli(616,po_b=1); g.cuadros(8); exige(g.v('po_st')==PLOF and g.v(g.a('usos')+LEY)==1,'suma dos veces'); g.cierra(); return f'{v} puntos de base, {n} fotogramas patidifuso'
@prueba
def esquinazo():
    """A los 12 s, o si se queda muy atras: +500, algo de especial, un mensaje y vuelta a empezar"""
    g=Partida(0,1); g.pon(400,0); g.pun(0); g.po('especial',0); g.poli(330); n=0
    while not g.v('po_esq'):
        n+=1; g.po('po_r',9); g.cm(); exige(n<320)
        if n%50==0: g.po('t_seg',0x30)
    exige(295<=n<=303,'a los',n,'fotogramas'); exige(g.bcd('puntos')==500 and 10<=g.v('especial')<=12,g.bcd('puntos'),g.v('especial')); exige(g.msg()=='LE DAS ESQUINAZO: +500',g.msg()); exige(g.v('po_mul')==0); k=0
    while g.v('po_st'): k+=1; g.cm(); exige(k<130,'no se va')
    exige(g.v('po_e')>120); g.pon(1200,0); g.poli(500); g.po('po_esq',0); m=0
    while not g.v('po_esq'): m+=1; g.po('po_c',70); g.po('po_x',500&255); g.po(g.a('po_x')+1,1); g.cm(); exige(m<60)
    exige(35<=m<=45,m); g.cierra(); return f'{n} fotogramas; muy lejos, {m}'
@prueba
def se_va():
    """Cuando se marcha, se marcha: ni acompana al que rueda ni se queda dando vueltas, vaya este hacia donde vaya"""
    g=Partida(0,1); o=[]
    for v in (4,-4,0):
        for x0 in (-60,0,60):
            g.pon(800,v,face=v<0); g.poli(800+x0,est=VA,cara=v<0); n=0; g.mando(der=v>0,izq=v<0)
            while g.v('po_st'): n+=1; g.cm(); exige(n<90,'sigue ahi',v,x0)
            o.append(n)
    g.pon(110,3); g.poli(140,est=VA); g.mando(der=1); n=0
    while g.v('po_st'): n+=1; g.cm(); exige(n<120,'junto al tubo')
    g.cierra(); return f'en {min(o)}-{max(o)} fotogramas; al lado del tubo, {n}'
@prueba
def foso():
    """No cruza los fosos: se queda en el borde, sobre suelo firme, y desde alli se le da esquinazo"""
    g=Partida(0,1); F=[i for i in range(447) if g.gh[i]>=FOSO]; a=F[0]*4; o=[]
    for x0,x1,cara in ((a-90,a+190,0),(a+130,a-110,1)):
        g.pon(x1,0,face=0); g.poli(x0,cara=cara); g.po('po_esq',0); X=[]
        for _ in range(80):
            g.po('po_l',0); g.cm(); x=g.px(); X.append(x); exige(g.gh[x//4]<FOSO and g.v('po_y')<FOSO,'dentro del foso',x); exige(g.v('po_st')==CORRE)
        exige(len(set(X[-20:]))==1 and abs(X[-1]-x0)>30,'no se para en el borde',X[-20:]); exige(g.v('po_p')>0,'silbando'); o.append(a-X[-1] if not cara else X[-1]-a)
    g.po('po_l',0); n=0
    while not g.v('po_esq'): n+=1; g.cm(); exige(n<230)
    g.cierra(); return f'se para a {o} puntos del borde de entrada'
@prueba
def escalones():
    """Un bordillo lo sube y lo baja corriendo; ante un muro se queda, por los dos lados"""
    g=Partida(0,1); o=[]
    g.po("po_rec",1)
    for x0,x1,cara,pasa in ((1040,1140,0,1),(1140,1040,1,1),(1125,1220,0,0),(1220,1125,1,0)):
        g.pon(x1,0); g.poli(x0,cara=cara); g.po('po_mul',0); Y=set(); n=0
        while n<60 and not g.v('po_mul'): n+=1; g.po('vsh',0); g.po('vsl',0); g.po('po_l',0); g.cm(); Y.add(g.v('po_y')-64)
        exige(bool(g.v('po_mul'))==bool(pasa) and Y==({128,122} if pasa else {128}),x0,x1,Y,'en',g.px()); o.append(n)
    g.cierra(); return f'los pasa y multa en {o[:2]} fotogramas; al muro no se sube'
@prueba
def terreno():
    """Sigue el suelo por rampas y lomas de los seis parques, sin entrar en los tubos de los extremos"""
    o=[]
    for p in range(6):
        g=Partida(p,1,suya=True); X=set(); m=0; hay=[i*4 for i in range(447) if g.gh[i]>=FOSO]
        for x0,x1 in ((110,900),(900,1700),(1690,900),(900,110)):
            while any(abs(x0-h)<24 for h in hay): x0+=4
            c=x1<x0; g.pon(max(80,min(1720,x1)),0,face=c); g.poli(x0,cara=c)
            for _ in range(150):
                g.po('po_l',0); g.po('po_q',150); g.po('po_r',5); g.cm(); x=g.px(); X.add(x); m=max(m,abs(g.v('po_y')-g.gh[x//4])); exige(60<x<1750,'en un tubo',x)
        exige(m<=6,'despegado del suelo',p,m); o.append(m); g.cierra()
    return f'separacion maxima del suelo, en filas: {o}'
@prueba
def habilidades():
    """ODIN, el gamberro; IAGO recurre la primera multa; G.RICH la para de un grito y luego toma aire; a TONY JAUKS lo deja a mitad de camino"""
    g=Juego().entra(0,0); r=[i for i in range(g.pk(g.a('LVO')+1)) if g.pk(OBJS+i*6)==2][0]; o=g.pk(OBJS+r*6,6); x=o[1]+256*(o[2]&7)
    def rompe(g):
        for n,w in (('pxl',x&255),('pxh',x>>8),('pyl',o[3]),('st',0),('vsh',2),('cam',max(0,x//7-12)),('po_e',100),('especial',0),('msgp',0)): g.po(n,w)
        a=g.pk('puntos',3); g.cuadros(3); b=g.pk('puntos',3); return [int(f'{q[2]:02x}{q[1]:02x}{q[0]:02x}') for q in (a,b)],g.pk('po_e'),g.pk('especial'),g.pk('n_rotos')
    (a,b),e,s,n=rompe(g); m=bytes(g.pk(g.w('msg'),28)).split(b'\0')[0].decode(); exige(n==1 and b-a==500 and e<=76 and s>=11 and m=='1 DE 5 GAMBERRADAS: +500',a,b,e,s,n,m); g.cierra()
    g=Juego().entra(0,2); (a,b),e,s,n=rompe(g); exige(n==1 and a==b and e>95 and s==0,'los demas no cobran por romper'); g.cierra()
    g=Partida(0,1); g.pon(600,0); g.pun(5000); g.poli(560); k=0
    while g.v('po_st')==CORRE: k+=1; g.cm(); exige(k<40)
    exige(g.v('st')==ROLL and g.bcd('puntos')==5000 and g.msg()=='IAGO RECURRE LA MULTA' and g.v('po_mul')==0 and g.v('po_st')==PLOF,g.msg())
    while g.v('po_st'): g.cm(); exige(g.v('po_mul')==0)
    g.pon(600,0); g.poli(560); g.cuadros(40); exige(g.v('po_mul')==1 and g.bcd('puntos')==4000,'la segunda si'); g.cierra()
    g=Partida(0,2); g.pon(600,0); g.poli(530); k=0
    while g.v('po_st')==CORRE: k+=1; g.cm(); exige(k<60)
    d=g.v('po_d'); exige(30<=d<=42 and g.msg()=='{G.RICH PEGA UN GRITO!' and g.v('sfx_p')==7,d,g.msg()); n=0; c=g.v('po_c')
    while g.v('po_st')==PLOF: n+=1; g.po('po_q',150); g.cm(); exige(g.v('po_c')==c)
    exige(70<=n<=77,n); t=n; m=g.v('msgn')
    while g.v('po_g'): t+=2; g.pon(600,0); g.poli(500); g.cm(); exige(g.v('msgn')==m); exige(t<400)
    exige(360<=t<=380,'recarga',t); g.poli(565); g.cuadros(3); exige(g.v('po_st')==PLOF,'el segundo grito'); g.cierra()
    o=[]
    for q in 1,3:
        g=Partida(0,q); g.pon(600,0); g.po('po_e',0); k=0
        while not g.v('po_st'): k+=1; g.cm(); exige(k<9)
        k=0
        while not g.v('po_esq'): k+=1; g.po('po_r',9); g.cm(); exige(k<310)
        o.append(k); exige(g.msg()==('}ERES Tu? ANDA, TIRA: +500' if q==3 else 'LE DAS ESQUINAZO: +500') and g.bcd('puntos')==500,g.msg()); g.cierra()
    exige(abs(o[0]-2*o[1])<4,o); return f'grito a {d} puntos, {n} fotogramas clavada, recarga en {t}; persecucion de {o[0]} fotogramas, y a Jauks de {o[1]}'
@prueba
def modos():
    """En los modos LIBRE y PIQUE no hay patrulla; empezar de nuevo la quita y pone las cuentas a cero"""
    for m in 1,2:
        g=Partida(0,1,m); g.mando(der=1)
        for _ in range(60): g.po('po_e',0); g.po('t_seg',0x15); g.cm(); exige(g.v('po_st')==NADA,'modo',m)
        g.cierra()
    g=Partida(0,1); g.pon(600,0); g.poli(520); g.po('po_mul',3); g.po('po_esq',2); g.po('po_rec',1); g.po('po_g',9)
    b=g.a('bucle'); en=g.pk(b+1,2); i=g.a('po_init')                # po_init a peticion
    for k,v in enumerate([0x20,i&255,i>>8,0xA9,en[0],0x8D,(b+1)&255,(b+1)>>8,0xA9,en[1],0x8D,(b+2)&255,(b+2)>>8,0x4C,en[0],en[1]]): g.po(0x380+k,v)
    g.po(b+1,0x80); g.po(b+2,3); g.cm(); g.cm(); exige([g.v(n) for n in ('po_st','po_mul','po_esq','po_rec','po_g')]==[0]*5 and g.v('po_e')>=150); g.cierra()
def sprite():
    M=np.frombuffer(dibujos.paquete(),np.uint8); return M[:576],M[576:]
def rastros(cielo):
    """La pantalla coincide siempre con el mundo mas la patrulla: ni rastros, ni trozos de menos en los bordes"""
    p=(0,1)[cielo]; assert recursos.nivel(recursos.PARQUES[p]).cielo==cielo; g=Partida(p,1,suya=True); MM,DD=sprite(); fs=[]; f=f'/tmp/pol{os.getpid()}.bin'; T=dict(n=0,borde=0,quietas=0,poses=set())
    fil=np.arange(144); sr=fil+16; dir_=((sr&7)<<10)+(((sr>>3)&7)<<7)+(sr>>6)*40; R,C=np.meshgrid(fil,np.arange(40),indexing='ij'); bus,pie=g.a('po_tb'),g.a('po_tp'); tb,tp=g.pk(bus,6),g.pk(pie,6)
    def mira(ojo=True):
        g.hasta('dibuja',60); g.c(f'dumpmem {f}'); g.regs(); b=np.fromfile(f,np.uint8); m,a=b[:65536],b[65536:131072]; z=lambda n:int(m[g.a(n)])
        if not ojo: return
        pg=z('page'); cam=z('cam'); V=m[0x2000+pg*0x2000+dir_[:,None]+np.arange(40)]; top=a[0xB000+cam+np.arange(40)]
        W=np.where(R<top[None,:],a[0x0800+(R//6)*256+(R%6)*40+C],a[0x2000+R*256+cam+C]).copy(); e=z('po_st'); s=z('po_c')-cam
        if e and -1<=s<=39:
            if e==VA or e==CORRE and not z('po_p'):
                k=(z('po_c')&1)*2+(z('po_s')>=4); i,j=(k&1,k) if z('po_f')<128 else (2+(k^3&1)%2,4+(k^3))
                if z('po_f')>=128: i=2+((k^3)&1)
            else: q=(e-1)*2+(z('frame')>>2&1); i,j=tb[q],tp[q]
            t=(z('po_y')&0xFE)-64-28; T['poses'].add((i,j))
            for c in 0,1:
                if 0<=s+c<=39:
                    x=np.concatenate([np.arange(i*32+c*16,i*32+c*16+16),np.arange(288+j*24+c*12,288+j*24+c*12+12)]); W[t:t+28,s+c]=W[t:t+28,s+c]&MM[x]|DD[x]
            T['borde']+=s in(-1,39)
        T['n']+=1; y,x=np.nonzero(V!=W); exige(not len(y),len(y),'octetos distintos: filas',set(y.tolist()),'columnas',set(x.tolist()),'patrulla en',s,'estado',e)
    # la patrulla recorre la pantalla entera, por los dos lados, con la camara quieta y en marcha
    for cara,v in ((0,0),(1,0),(0,4),(1,-4)):
        for st in (VA,CORRE,PLOF,MULTA):
            x=700; g.pon(x,v,face=v<0,cam=80); g.poli(560 if not cara else 842,est=st,cara=cara,po_t=200,po_b=2 if st==PLOF else 1)
            for i in range(44 if st==VA else 17):
                g.po('st',ROLL); g.po('po_r',9); g.po('po_q',99); g.po('t_seg',0x30); g.po('msgp',0)
                if st!=VA: k=max(0,i-3)*3-1; c=(80+(k if not cara else 38-k)) if not v else g.v('po_c'); g.po('po_c',max(1,c)); 
                mira(i>2)
    g.pon(420,0); g.poli(340); g.mando(der=1)                    # y una persecucion de verdad, a saltos
    for i in range(150):
        g.mando(der=1,salto=int(i%31<9)); g.po('po_r',2 if i<100 else 0); mira(i>2)
        if i%10==5: g.hasta('flip',60); n=f'{D}pol{cielo}_{len(fs)}.ppm'; g.cuadros(1); g.foto(n); fs.append(n)
    os.remove(f); g.cierra(); exige(T['borde']>10 and len(T['poses'])>=14,T); return f"{T['n']} fotogramas, {T['borde']} de ellos en el borde, {len(T['poses'])} poses"
@prueba
def rastros_noche(): return rastros(0)
@prueba
def rastros_dia(): return rastros(1)
def coste(p,con,n=420):
    g=Juego().entra(p,quien=1); T=[]; V=[]; der=1
    for i in range(n):
        x=g.w('pxl'); der=0 if x>1700 else 1 if x<90 else der; f=i%31; g.mando(der=int(der),izq=int(not der),salto=int(f<8 or 14<f<30),truco=int(f in (11,12)))
        if con and g.pk('po_st') and abs(g.pk('po_c')*7-x)>330: g.po('po_st',0)              # la ha dejado atras, casi siempre en el borde de un foso: que salga otra, para medir todo el parque
        if con and not g.pk('po_st'): g.po('po_e',0)
        for a,v in (('po_q',150),('po_r',2),('po_b',1),('po_l',0)) if con else (('po_e',99),): g.po(a,v)
        g.hasta('bucle',60); a=g.regs()['cyc']; g.hasta('flip',60); T.append(g.regs()['cyc']-a); V.append((g.pk('po_st') and -1<=g.pk('po_c')-g.pk('cam')<=39,x))
    g.cierra(); return T,V
@prueba
def ciclos():
    """Lo que anade tenerla en pantalla: la misma partida con ella y sin ella (de lo que sale, 400 ciclos los ahorra `objetos` mirando la tabla un fotograma si y otro no)"""
    o=[]
    for p in range(6):
        (T,V),(S,W)=coste(p,1),coste(p,0); exige([v[1] for v in V]==[w[1] for w in W],'no son la misma partida'); k=[i for i in range(len(T)) if V[i][0]]; d=sorted(T[i]-S[i] for i in k); m=sum(d)//len(d); t=100*sum(T[i]>40560 for i in k)/len(k)
        o.append(f'{recursos.PARQUES[p]} +{m} (95 %: {d[int(len(d)*.95)]}), tarde {t:.1f} %'); exige(len(k)>100 and m<=3100 and t<=9,o)
    return '; '.join(o)
def corre(i):
    f=P[i]
    try: r=f(); return True,r or ''
    except Exception as e: return False,f'{type(e).__name__}: {e}' if not isinstance(e,AssertionError) else str(e)
if __name__=='__main__':
    os.makedirs(D,exist_ok=True); A=[a for a in sys.argv[1:] if a[0]!='-']; q=[i for i,f in enumerate(P) if not A or f.__name__ in A]; mal=0
    with ProcessPoolExecutor(3) as ex:
        for i,(b,t) in zip(q,ex.map(corre,q)): mal+=not b; print('  bien ' if b else '  MAL  ',f'{P[i].__name__:14s}',t if t or not P[i].__doc__ else P[i].__doc__,flush=True)
    fs=[f'{D}pol{c}_{i}.ppm' for c in (0,1) for i in range(2,14,2)]
    if all(map(os.path.exists,fs)): mosaico(fs,D+'policia.png',3)
    for c in (0,1): [os.remove(f'{D}pol{c}_{i}.ppm') for i in range(20) if os.path.exists(f'{D}pol{c}_{i}.ppm')]
    print('TODO BIEN' if not mal else f'{mal} pruebas mal'); sys.exit(bool(mal))
