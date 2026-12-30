#!/usr/bin/env python3
"""Pruebas automaticas de la fisica y los trucos (src/skater.s, src/trucos.s).
Uso: tools/prueba_fisica.py [nombre...] [-v]     (-v: traza de cada fotograma; EMU=build/hw/emuhw para el emulador fiel)
Mete en memoria su propia pista (tools/niveles/prueba.py), asi que vale con cualquier parque: solo necesita llegar a `bucle`."""
import sys,os,random; sys.path[:0]=['tools','tools/niveles']
from driver import *
import prueba
V='-v' in sys.argv
ROLL,AIR,GRIND,BAIL=range(4)
SUELO=128
def s8(v): return v-256*(v>127)
class Pista(Juego):
    def __init__(s):
        super().__init__()
        s.entra(0)
        s.nivel(); s.n=0
    def nivel(s):
        n=prueba.crea(); D=n.datos(); o=bytearray(n.tabla_objetos()); o[1]=0      # sin objetos
        g=list(D['suelo']); p=[s8(v) for v in D['pend']]
        for c in range(1,446):                        # lo mismo que `alisa`
            if 9<=p[c]<127 and g[c]-g[c+1]>7 and (p[c-1]==127 or p[c]-p[c-1]>9): p[c]=127
        for c in range(446,-1,-1):
            if p[c]<=-9 and g[c+1]-g[c]>7 and (p[c+1]==127 or p[c+1]-p[c]>=9): p[c]=127
        for _ in range(3):
            for c in range(446):
                if p[c]==p[c+1]==127 and g[c+1]>min(g[c],g[c+2]): g[c+1]=max(g[c],g[c+2])
        s.alisado=[v&255 for v in p]; s.crudo=(list(D['suelo']),list(D['pend']))
        s.c(*[f'poke {0x1A00+i:x} {v:x}' for i,v in enumerate(g+s.alisado+list(o))])
        s.suelo=n
        m=[0]*4                                       # sin mejoras y sin que nadie destaque: los numeros de `param`
        s.po('vcru',72); s.po('vtop',116); s.po('salto',0); s.po(s.a('salto')+1,6); s.po('girv',32); s.po('eqk',36)
    # ---- mando y estado
    def pal(s,izq=0,der=0,arr=0,aba=0,salto=0,truco=0): s.c(f'joy {0 if izq else 255 if der else 90} {0 if arr else 255 if aba else 90}',f'btn 0 {salto}',f'btn 1 {truco}')
    def e(s):
        z=s.pk('pxf',56); a=s.L['pxf']; b=lambda n:z[s.L[n]-a]; w=lambda n:(lambda v:(v-65536*(v>32767))/256)(b(n)+256*z[s.L[n]-a+1])
        c=s.pk('puntos',14); L=s.L['puntos']; q=lambda n,k=1:c[s.L[n]-L:s.L[n]-L+k]
        bcd=lambda v:int(''.join(f'{x:02x}' for x in reversed(v)))
        return dict(px=b('pxl')+256*b('pxh'),py=b('pyl')-64,st=b('st'),vs=w('vsl'),vx=w('vxl'),vy=w('vyl'),ang=s8(b('ang')),face=b('face')>>7,yg=b('yg')-64,vert=b('vert'),fase=b('fase'),man=b('man'),
            giro=w('rotl'),fak=b('fak')>>7,equi=s8(q('equi')[0]),mult=int(f"{q('mult')[0]:x}"),combo=bcd(q('combo',3)),puntos=bcd(q('puntos',3)),esp=q('especial')[0],msgn=q('msgn')[0],crch=b('crch'),emp=b('emp'),
            cam=s.pk('cam')+s.pk('camf')/256,camv=s8(s.pk('camv')))
    def msg(s):
        a=s.w('msg'); return bytes(s.pk(a,20)).split(b'\0')[0].decode('ascii','replace') if a else ''
    def paso(s,k=1,hasta=None,**m):
        """k fotogramas con ese mando (o hasta que se cumpla algo). -> lista de estados"""
        s.pal(**m); R=[]; s.po('po_st',0); s.po('po_e',255)      # sin patrulla de por medio: tiene su propia prueba
        for i in range(k):
            s.hasta('bucle',60); s.n+=1; e=s.e(); R.append(e)
            if V: print(' '.join(f'{a}={v:.2f}' if isinstance(v,float) else f'{a}={v}' for a,v in e.items()))
            if hasta and hasta(e): break
        if s.n%50==0 and 't_min' in s.L: s.po('t_min',2)
        return R
    def pon(s,px,vs=0,face=None,y=None,st=ROLL,vy=0):
        """coloca al patinador, quieto o en marcha, con la camara en su sitio"""
        w=lambda n,v:(s.po(n,int(v*256)&255),s.po(s.a(n)+1,int(v*256)>>8&255))
        s.pal(); s.po('pxl',px&255); s.po('pxh',px>>8); s.po('pxf',0); w('vsl',vs); w('vxl',vs); w('vyl',vy); s.po('st',st); s.po('stt',20)
        for n in ('vert','crch','blq','blt','blg','rotl','roth','fase','man','fak','jbuf','emp','piv','enf','parp','ev','rlp','ibtn','vue','msgp'): s.po(n,0)
        s.po('obj_hechos',31)                         # sin avisos de objetivos de por medio
        s.po('equi',0); s.po('face',0x80 if (face if face is not None else vs<0) else 0)
        s.po('pyl',(y if y is not None else int(round(s.suelo.y(px))))+64); s.po('pyf',0)
        for n in ('combo','puntos'): [s.po(s.a(n)+i,0) for i in range(3)]
        s.po('mult',0); s.po('tcob',0); s.po('especial',0); [s.po(s.a(t)+i,0) for t in ('usos','usoc') for i in range(28)]
        iz=(face if face is not None else vs<0); s.po('cam',max(0,min(216,(px-(192 if iz else 88))//7))); s.po('camf',0); s.po('camv',0)
        for a,p in (('seg1',px),('seg2',px)): s.po(a,p&255); s.po(s.a(a)+1,p>>8)
P=[]
def prueba_(f): P.append(f); return f
def cerca(a,b,m): return abs(a-b)<=m
def corre(g,n,**m): return g.paso(n,**m)
def en(R,k): return [e[k] for e in R]
@prueba_
def impulso(g):
    """De parado a velocidad de crucero en menos de 2 s; frena, se para y da la vuelta"""
    g.pon(600,0,face=0); R=g.paso(50,der=1); v=en(R,'vs'); assert max(v)>=4.4,max(v); k=next(i for i,x in enumerate(v) if x>=4.4)
    R=g.paso(40,izq=1); z=next(i for i,e in enumerate(R) if e['vs']<=0); assert z<=14,z; assert R[-1]['vs']<-2 and R[-1]['face']==1
    R=g.paso(30,aba=1); assert abs(R[-1]['vs'])<.3; x=R[-1]['px']; R=g.paso(20); assert R[-1]['px']==x
    return f'4,4 puntos/f en {k} fotogramas; frena en {z}'
@prueba_
def ollie(g):
    """Toque = salto bajo; agachado = alto; vuelve al suelo y no toca los puntos"""
    r=[]
    for k in (1,5,12):
        g.pon(1100,4.5); g.paso(k,salto=1); R=g.paso(30,hasta=lambda e:e['st']==AIR); assert R[-1]['st']==AIR
        R+=g.paso(40,hasta=lambda e:e['st']!=AIR); assert R[-1]['st']==ROLL and R[-1]['py']==SUELO and R[-1]['vs']>4
        r.append((SUELO-min(en(R,'py')),len(R)-1))
    assert 18<=r[0][0]<r[1][0]<r[2][0]<=48,r; assert g.e()['puntos']==0
    return 'altura y fotogramas: '+', '.join(f'{a}/{b}' for a,b in r)
def al_aire(g,x=1100,v=4.5,k=12,**m):
    g.pon(x,v); g.paso(k,salto=1,**m); return g.paso(6,hasta=lambda e:e['st']==AIR,**m)
def cae_en(g,n=40,**m): return g.paso(n,hasta=lambda e:e['st']!=AIR,**m)
@prueba_
def flips(g):
    """Los cinco flips por direccion, y cada uno cobra lo suyo"""
    o=[]
    for d,n,p in (({}, 'KICKFLIP',100),(dict(der=1),'HEELFLIP',100),(dict(izq=1),'POP SHOVIT',80),(dict(arr=1),'IMPOSSIBLE',200),(dict(aba=1),'360 FLIP',300)):
        al_aire(g); g.paso(1,truco=1,**d); R=cae_en(g); assert R[-1]['st']==ROLL,(n,R[-1]); assert g.msg()==n,(g.msg(),n); assert (R[-1]['mult'],R[-1]['combo'])==(1,p),R[-1]
        R=g.paso(14); assert R[-1]['puntos']==p and R[-1]['mult']==0; o.append(n)
    return ', '.join(o)
@prueba_
def agarres(g):
    """Los cinco agarres: mantener suma; soltar antes de caer. Sin soltar, al suelo"""
    o=[]
    for d,n,p in (({}, 'INDY',100),(dict(der=1),'NOSEGRAB',120),(dict(izq=1),'TAILGRAB',120),(dict(arr=1),'MeTODO',200),(dict(aba=1),'MELON',100)):
        al_aire(g); m={k:0 for k in d}; g.paso(1,truco=1,**d); g.paso(8,truco=1); R=cae_en(g); assert R[-1]['st']==ROLL,(n,R[-1]); assert g.msg()==n,(g.msg(),n); assert R[-1]['combo']>=p+10,R[-1]; o.append(f"{n} {R[-1]['combo']}")
    al_aire(g); R=cae_en(g,truco=1); assert R[-1]['st']==BAIL,R[-1]
    return ', '.join(o)
@prueba_
def flip_tarde(g):
    """Un flip empezado cuando ya esta cayendo acaba en el suelo"""
    al_aire(g,k=1); g.paso(20,hasta=lambda e:e['vy']>2); g.paso(1,truco=1,aba=1); R=cae_en(g); assert R[-1]['st']==BAIL and g.msg().startswith('TORTAZO'),(R[-1],g.msg()); assert R[-1]['mult']==0
@prueba_
def giro(g):
    """180, 360 y vuelta a medias; al soltar se cuadra solo; de espaldas sigue la marcha"""
    al_aire(g); R=cae_en(g,8,izq=1); R=cae_en(g); assert R[-1]['st']==ROLL and g.msg()=='GIRO 180' and R[-1]['fak']==1 and R[-1]['vs']>4,(R[-1],g.msg())
    al_aire(g); g.paso(16,der=1); R=cae_en(g); assert R[-1]['st']==ROLL and g.msg()=='GIRO 360' and R[-1]['mult']==2 and R[-1]['combo']==300 and R[-1]['fak']==0,(R[-1],g.msg())
    al_aire(g); g.paso(3,der=1); R=cae_en(g); assert R[-1]['st']==ROLL and g.msg()=='OLLIE' and R[-1]['combo']==20,(R[-1],g.msg())
    c=0
    for n in range(1,13):                             # un cuarto de vuelta de mas o de menos se perdona; de lado, no
        al_aire(g); g.paso(20,hasta=lambda e:e['vy']>-1.5); g.po('rotl',n*20); g.po('girv',0); R=cae_en(g); c+=R[-1]['st']==BAIL; assert (R[-1]['st']==BAIL)==(96<n*20<160),(n*20,R[-1]); assert R[-1]['st']==ROLL or g.msg().startswith('TORCIDO'),g.msg()
    g.po('girv',32)
    al_aire(g,der=1); R=cae_en(g,der=1); assert R[-1]['st']==ROLL and g.msg()=='OLLIE','la direccion que ya venia apretada no gira'
    return f'{c} angulos de 12 acaban en el suelo'
@prueba_
def grind(g):
    """Se engancha a cada rail cayendo con el boton 0, puntua, se suelta con ollie y al acabarse sigue en marcha"""
    o=[]
    for (x0,y,x1,_,_) in g.suelo.railes:
        if y==100: continue                           # borde de la plataforma: aparte
        for s in (1,-1):
            x=(x0-62 if s>0 else x1+62)
            if g.suelo.y(x)!=SUELO: continue
            g.pon(x,4.5*s); g.paso(8,salto=1); g.paso(4); R=g.paso(20,salto=1,hasta=lambda e:e['st']==GRIND); assert R[-1]['st']==GRIND and cerca(R[-1]['py'],y,1),(x0,s,R[-1])
            assert g.msg()=='50-50' and R[-1]['mult']==1; R=g.paso(60,salto=1,hasta=lambda e:e['st']!=GRIND); assert R[-1]['st']==AIR,(x0,s,R[-1]); assert (R[-1]['px']-(x1 if s>0 else x0))*s>=-8,R[-1]; assert R[-1]['combo']>150
            o.append(R[-1]['combo']); R=cae_en(g); assert R[-1]['st'] in (ROLL,GRIND)
    g.pon(1100,4.5); g.paso(8,salto=1); g.paso(4); g.paso(20,salto=1,hasta=lambda e:e['st']==GRIND); g.paso(4,salto=1)
    R=g.paso(3); assert R[-1]['st']==AIR and R[-1]['vy']<-4,R[-1]
    return f'{len(o)} rails, combos {o}'
@prueba_
def tipos_grind(g):
    """Direccion al caer = postura; boton 1 = cambiar; la repetida en el mismo rail no suma"""
    o=[]
    for d,n in ((dict(arr=1),'BOARDSLIDE'),(dict(der=1),'NOSEGRIND'),(dict(izq=1),'5-0')):
        g.pon(1100,4.5); g.paso(8,salto=1); g.paso(9); R=g.paso(20,salto=1,hasta=lambda e:e['st']==GRIND,**d); assert R[-1]['st']==GRIND and g.msg()==n,(g.msg(),n,R[-1]); o.append(n)
    m=[]
    for i in range(5): g.paso(2,salto=1); e=g.paso(1,salto=1,truco=1)[-1]; m.append((e['mult'],g.msg()))
    a=m[0][0]; assert [b for b,_ in m]==[a,a+1,a+2,a+2,a+2],m
    return ', '.join(o)+f'; cambios {m}'
@prueba_
def equilibrio(g):
    """En un rail sin fin: sin tocar se cae entre 1 y 4 s; corrigiendo con retraso humano aguanta mas"""
    def rueda(bot):
        g.pon(1100,4.5); g.paso(8,salto=1); g.paso(4); g.paso(20,salto=1,hasta=lambda e:e['st']==GRIND); h=[0]*6
        for i in range(250):
            q=h[-5]; e=g.paso(1,salto=1,izq=int(bot and q>14),der=int(bot and q<-14))[0]; h.append(e['equi'])
            if e['px']>1260: g.po('pxl',1180&255)
            if e['st']!=GRIND: break
        return i,e['st']
    a=[rueda(0) for _ in range(6)]; b=[rueda(1) for _ in range(6)]; assert all(s==BAIL and 25<=i<=100 for i,s in a),a; assert sum(i for i,_ in b)>1.4*sum(i for i,_ in a),(a,b)
    return f'sin tocar {sorted(i for i,_ in a)}, corrigiendo {sorted(i for i,_ in b)} fotogramas'
@prueba_
def pelos(g):
    """Enderezarse cuando ya casi se caia da truco, y no cuenta como el manual ni como la postura"""
    g.pon(1100,4.5); g.paso(8,salto=1); g.paso(4); g.paso(20,salto=1,hasta=lambda e:e['st']==GRIND); a=g.e(); g.po('equi',38); g.po('eqv',0); g.po(g.a('eqv')+1,0); R=g.paso(1,salto=1,izq=1); assert R[-1]['mult']==a['mult']
    R=[]                                                       # lo que tarda depende del azar: cada 10 fotogramas, otra vez al principio del rail
    while len(R)<60 and not(R and R[-1]['mult']>a['mult']): g.po('pxl',1190&255); g.po(g.a('pxl')+1,1190>>8); R+=g.paso(10,salto=1,izq=1,hasta=lambda e:e['mult']>a['mult'])
    assert R[-1]['st']==GRIND and g.msg()=='POR LOS PELOS' and R[-1]['mult']==a['mult']+1 and R[-1]['combo']>=a['combo']+100,(R[-1],g.msg()); return f'desde 38, en {len(R)} fotogramas'
@prueba_
def especial_lleno(g):
    """Al llenarse el medidor se dice como se usa"""
    g.pon(600,4.5); g.po('especial',95); g.po('combo',0x50); g.po('mult',5); R=g.paso(14); assert R[-1]['esp']==100 and g.msg().startswith('ESPECIAL: ARRIBA'),(R[-1],g.msg())
@prueba_
def manual(g):
    """De cola y de morro, enlaza combos, no cobra mientras dura, repetido no multiplica y se cobra al soltar"""
    g.pon(600,4.5); R=g.paso(12,truco=1); assert R[-1]['man']==1 and R[-1]['mult']==1 and g.msg()=='MANUAL' and R[-1]['equi']!=0,R[-1]
    g.paso(3); R=g.paso(4,truco=1,aba=1); assert R[-1]['man']==2 and R[-1]['mult']==1,R[-1]; R=g.paso(14); assert R[-1]['mult']==0 and R[-1]['puntos']>100 and R[-1]['equi']==0,R[-1]
    al_aire(g); g.paso(1,truco=1); cae_en(g); R=g.paso(6,truco=1); assert R[-1]['mult']==2 and R[-1]['man'],R[-1]; g.paso(3,salto=1,truco=1); R=g.paso(2); assert R[-1]['st']==AIR and R[-1]['mult']==2,R[-1]
    g.paso(1,truco=1); R=cae_en(g); assert R[-1]['mult']==3; c=R[-1]['combo']; R=g.paso(14); assert R[-1]['puntos']==c*3,(R[-1],c)
    al_aire(g); g.paso(30,hasta=lambda e:e['vy']>0 and SUELO-e['py']<16); R=g.paso(8,truco=1); assert R[-1]['st']==ROLL and R[-1]['man']==1,('apretar justo antes de caer es un manual',R[-1])
    return f'combo de 3: {c} x 3'
@prueba_
def cobro(g):
    """Desgaste 100/75/50/25/10 %, multiplicador, tope y especial"""
    g.pon(1100,4.5); o=[]
    for i in range(6):
        g.po('pxl',1100&255); g.po('pxh',1100>>8); g.paso(8,salto=1); g.paso(3); g.paso(1,truco=1); R=cae_en(g); o.append(R[-1]['combo']); g.paso(14)
    assert o==[100,75,50,25,10,10],o; e=g.e(); assert e['puntos']==270 and e['esp']>25,e
    g.pon(600,4.5); [g.po(s,v) for s,v in (('combo',0x50),(g.a('combo')+1,0x12),('mult',0x23))]; g.po('tcob',0); R=g.paso(12); assert R[-1]['puntos']==1250*23,R[-1]
    g.pon(600,4.5); g.po(g.a('combo')+2,0x99); g.po('mult',0x12); R=g.paso(12); assert R[-1]['puntos']==999999,R[-1]
    return f'kickflip repetido: {o}'
@prueba_
def especial(g):
    """Con el medidor lleno, arriba + boton 1 en el aire. Se vacia al caer y baja solo"""
    o=[]
    for q,n in enumerate(('SOL Y CAnA','MANO INVISIBLE','SCRATCH','900 Y PICO')):
        al_aire(g); g.po('especial',100); g.po('espt',50); g.po('quien',q); g.paso(1,truco=1,arr=1); assert g.msg()==n,g.msg(); R=cae_en(g); assert R[-1]['st']==ROLL and R[-1]['combo']==2000 and R[-1]['esp']<50,R[-1]
    g.po('quien',0); g.pon(600,0); g.po('especial',50); g.po('espt',0); R=g.paso(65); assert 47<=R[-1]['esp']<=48,R[-1]
    al_aire(g); g.po('especial',90); R=cae_en(g,truco=1); assert R[-1]['esp']==0
@prueba_
def caida(g):
    """Una caida dura menos de 1,5 s, borra el combo y deja seguir"""
    al_aire(g); R=cae_en(g,truco=1); assert R[-1]['st']==BAIL and R[-1]['mult']==0 and R[-1]['combo']==0; R=g.paso(60,hasta=lambda e:e['st']==ROLL); n=len(R); assert n<37,n
    x=g.e()['px']; R=g.paso(20,der=1); assert R[-1]['px']>x+15
    al_aire(g); g.po('msgp',12); R=cae_en(g,truco=1); assert g.msg().startswith('SUELTA ANTES') and g.pk('msgp')>=28,('el motivo se tiene que poder leer',g.msg())
    return f'{n} fotogramas ({n/25:.2f} s)'
@prueba_
def foso(g):
    """Suelo en la fila 142 o mas = foso: cae y reaparece en el ultimo sitio seguro"""
    for c in range(230,260): g.po(0x1A00+c,64+143)
    a=g.L['gh']; 
    for c in (229,259): g.po(0x1BC0+c,127)
    try:
        g.pon(700,4.5); R=g.paso(130,der=1,hasta=lambda e:e['st']==BAIL); assert R[-1]['st']==BAIL and R[-1]['py']>=142,R[-1]
        R=g.paso(40,hasta=lambda e:e['st']==ROLL); assert R[-1]['st']==ROLL and R[-1]['px']<920-20 and R[-1]['py']<=SUELO,R[-1]; return f"{len(R)} fotogramas, reaparece en {R[-1]['px']} (borde en 920)"
    finally: g.nivel()
@prueba_
def foso_cruzado(g):
    """Pasar por encima de un foso da truco; caer dentro dice por que, y se reaparece con sitio para coger carrerilla"""
    def hueco(a,b):
        for c in range(a,b): g.po(0x1A00+c,64+143)
        for c in (a-1,b-1): g.po(0x1BC0+c,127)
    try:
        hueco(275,290); g.pon(1050,5.5); g.paso(9,salto=1); R=g.paso(40,hasta=lambda e:e['st']!=AIR and e['px']>1100); R=g.paso(1); assert R[-1]['st']==ROLL and g.msg()=='AL OTRO LADO' and (R[-1]['mult'],R[-1]['combo'])==(1,200),(R[-1],g.msg())
        g.nivel(); hueco(230,260); o=[]
        for x in (640,664,688):                       # se anda hasta el borde despacio: el ultimo sitio seguro tambien queda lejos
            g.pon(x,3); R=g.paso(200,der=1,hasta=lambda e:e['st']==BAIL); assert R[-1]['st']==BAIL and g.msg()=='AL AGUA, PATOS',g.msg(); R=g.paso(60,hasta=lambda e:e['st']==ROLL); d=920-R[-1]['px']; assert R[-1]['st']==ROLL and d>=64 and R[-1]['face']==0,(d,R[-1]); o.append(d)
            R=g.paso(80,der=1,hasta=lambda e:e['px']>905 or e['st']!=ROLL); assert R[-1]['vs']>=2.5,('sin carrerilla para saltarlo',R[-1])
        return f'reaparece a {o} puntos del borde'
    finally: g.nivel()
@prueba_
def salto_tarde(g):
    """Se salta igual soltando hasta 3 fotogramas despues de acabarse el suelo (o el rail), o un poco antes de tocarlo"""
    o=[]
    for k in range(7):
        g.pon(500,4.5); g.paso(30,salto=1,hasta=lambda e:e['st']==AIR); k and g.paso(k,salto=1); R=g.paso(1); o.append(R[-1]['vy']<-4)
        R=g.paso(3); assert sum(e['vy']<-8 for e in R)==0
    assert o==[True]*4+[False]*3 or o==[True]*3+[False]*4,o
    r=[]
    for k in range(5):
        g.pon(1100,4.5); g.paso(8,salto=1); g.paso(4); g.paso(20,salto=1,hasta=lambda e:e['st']==GRIND); g.po('gus',0); R=[]
        for i in range(60):
            g.po('equi',1); R+=g.paso(1,salto=1)
            if R[-1]['st']!=GRIND: break
        k and g.paso(k,salto=1); R=g.paso(2); r.append(min(en(R,'vy'))<-4)
    assert r[:3]==[True]*3 and not r[4],r
    j=[]
    for k in range(6,16,2):                           # soltar en el aire: cuanto falta para tocar suelo, y si salta
        g.pon(600,4.5); g.paso(12,salto=1); g.paso(5,hasta=lambda e:e['st']==AIR); g.paso(3); g.paso(k,salto=1); n=len(cae_en(g)); R=g.paso(3); j.append((n,R[-1]['st']==AIR))
    assert all(s==(n<=6) for n,s in j) and j[0][0]>6>j[-1][0],j
    return f'suelo {o}, rail {r}, antes de caer {j}'
@prueba_
def repeticion(g):
    """Dentro de un combo, el mismo truco solo suma dos veces al multiplicador; en el siguiente vuelve a contar"""
    def vuelta():
        g.pon(600,4.5); m=[]
        for i in range(5):
            g.po('pxl',600&255); g.po('pxh',600>>8); g.po('vsl',128); g.po('vsh',4); g.po('equi',1); g.po('eqv',0); g.po(g.a('eqv')+1,0); g.paso(4,salto=1,truco=int(i>0)); g.paso(3); g.paso(1,truco=1); cae_en(g); m.append(g.paso(3,truco=1)[-1]['mult'])
        return m
    m=vuelta(); assert m==[2,4,4,4,4],m; R=g.paso(16); assert R[-1]['mult']==0 and R[-1]['puntos']>0,R[-1]; n=vuelta(); assert n==m,n
    return f'kickflip y manual, cinco veces: multiplicador {m}'
@prueba_
def ollie_puntos(g):
    """Un salto a secas suma 20; no da multiplicador si ya hay combo, ni si ha sido un brinco"""
    al_aire(g); R=cae_en(g); assert (R[-1]['combo'],R[-1]['mult'])==(20,1) and g.msg()=='OLLIE',R[-1]; R=g.paso(14); assert R[-1]['puntos']==20
    al_aire(g); g.paso(1,truco=1); R=cae_en(g); assert (R[-1]['combo'],R[-1]['mult'])==(100,1),R[-1]
    g.pon(530,4.5); R=g.paso(30); assert R[-1]['mult']==0 and R[-1]['combo']==0,('dejarse caer no es un ollie',R[-1])
@prueba_
def ladera(g):
    """Caerse en una cuesta no alarga la caida"""
    o=[]
    for x,s in ((1045,1),(955,-1),(742,1),(350,-1)):
        g.pon(x,5.5*s); g.po('fase',3); g.po('ev',1); R=g.paso(80,hasta=lambda e:e['st']==ROLL and e['mult']==0 and g.pk('enf')==0 and len(e)>0 and e['vs']==0); assert BAIL in en(R,'st'),R[-1]; n=en(R,'st').count(BAIL); assert R[-1]['st']==ROLL and n<=38,(x,s,n); o.append(n)
    return f'{o} fotogramas'
@prueba_
def manual_largo(g):
    """Un manual de mas de diez segundos sigue sumando"""
    g.pon(600,4.5); g.paso(2,truco=1); a=[]
    for i in range(330):
        g.po('pxl',600&255); g.po('pxh',600>>8); g.po('vsl',128); g.po('vsh',4); g.po('equi',1); g.po('eqv',0); g.po(g.a('eqv')+1,0); e=g.paso(1,truco=1)[-1]; a.append(e['combo'])
    assert e['man']==1 and all(cerca(a[k+40]-a[k],100,10) for k in range(20,280,20)),[a[k+40]-a[k] for k in range(20,280,20)]
    return f'{a[-1]} puntos en {len(a)} fotogramas'
@prueba_
def desborde(g):
    """Combos enormes: se quedan en 999.999, no dan la vuelta"""
    o=[]
    for c,m,p in ((10200,99,999999),(10101,99,999999),(10100,99,999900),(100000,10,999999),(99999,10,999990),(500000,2,999999),(50000,19,950000)):
        g.pon(600,4.5); b=bytes.fromhex(f'{c:06d}')[::-1]; [g.po(g.a('combo')+i,v) for i,v in enumerate(b)]; g.po('mult',int(str(m),16)); g.po('tcob',0); R=g.paso(12); assert R[-1]['puntos']==p,(c,m,p,R[-1]['puntos']); o.append(p)
    return o
@prueba_
def agachado(g):
    """Si el boton se suelta en la pausa, al volver no se queda agachado"""
    g.pon(600,3); g.paso(6,salto=1); g.po('ibtn',0); g.po('ibtr',0); g.pal(); R=g.paso(2); assert R[-1]['st']==ROLL and R[-1]['crch']==0,R[-1]
@prueba_
def teclado(g):
    """Con una flecha puesta, ESPACIO es un salto y X un flip; la X aguanta el manual; ESPACIO sola, como un boton"""
    def tec(k): g.c(f'hold {k:x}')
    def lim(x=1100): g.c('joy 90 90'); g.pon(x,4.5); tec(0); g.paso(3)
    lim(600); tec(0x15); g.paso(3); tec(0x20); R=g.paso(12); assert AIR in en(R,'st') and en(R,'st').index(AIR)<=8,en(R,'st'); a=en(R,'st').index(AIR)
    tec(0x58); R=cae_en(g); assert R[-1]['st']==ROLL and R[-1]['mult']==1,(R[-1],g.msg()); f=g.msg()
    lim(600); tec(0x15); g.paso(3); tec(0x58); R=g.paso(30); assert all(e['man'] for e in R[6:20]) and all(e['st'] in (ROLL,BAIL) for e in R),en(R,'man')
    lim(600); tec(0x20); R=g.paso(9); assert en(R,'st')==[ROLL]*9 and R[-1]['crch']>=7,R[-1]; tec(0); R=g.paso(3); assert R[-1]['st']==AIR
    tec(0); g.paso(30)
    for w in ('input','kpon','infin','skater','render'):   # llegue cuando llegue dentro del fotograma, no se pierde
        lim(600); w=='kpon' and (tec(0x5A),g.hasta(w,20)) or g.hasta(w,20); tec(0x20); R=g.paso(6); tec(0); R+=g.paso(4); assert AIR in en(R,'st'),('pulsacion perdida',w); g.paso(25)
    return f'salta a los {a} fotogramas; luego {f}'
@prueba_
def bordillo(g):
    """El canto de una plataforma tambien es un rail: se sube a el desde abajo y al acabarse se cae"""
    g.pon(364,4.5); g.paso(10,salto=1); g.paso(10); R=g.paso(20,salto=1,hasta=lambda e:e['st']!=AIR); assert R[-1]['st']==GRIND and R[-1]['py']==100,R[-1]
    R=g.paso(60,salto=1,hasta=lambda e:e['st']!=GRIND); assert R[-1]['st']==AIR and R[-1]['px']>=556,R[-1]; R=cae_en(g); assert R[-1]['py']==SUELO,R[-1]
@prueba_
def linea(g):
    """Una linea entera como la haria alguien con soltura: tres rails, flips, giro y manual en un solo combo"""
    g.pon(1100,4.5); g.paso(8,salto=1); g.paso(2); g.paso(1,truco=1); d=[]
    for k in range(3):
        R=g.paso(40,salto=1,hasta=lambda e:e['st']!=AIR); assert R[-1]['st']==GRIND,(k,R[-1])
        for i in range(3): g.paso(2,salto=1); g.paso(1,salto=1,truco=1)
        fin=(1300,1460,1640)[k]; R=g.paso(40,salto=1,hasta=lambda e:e['px']>fin-16); assert R[-1]['st']==GRIND,(k,R[-1])
        g.paso(1); g.paso(1,truco=1,**[dict(aba=1),dict(arr=1),{}][k]); 
        if k==2: g.paso(7,izq=1)
    g.paso(40,hasta=lambda e:e['vy']>0 and SUELO-e['py']<12); R=g.paso(12,truco=1); assert R[-1]['man'],R[-1]; R=g.paso(3); e=R[-1]; R=g.paso(12); assert R[-1]['puntos']==e['combo']*e['mult'],(e,R[-1])
    return f"{e['combo']} x {e['mult']} = {R[-1]['puntos']}, medidor {R[-1]['esp']}"
def muro(g,x,s,v=4.5):
    k=dict(der=1) if s>0 else dict(izq=1); g.pon(x,v*s); R=g.paso(70,**k); xs=en(R,'px'); tope=max(xs) if s>0 else min(xs); return R,tope
@prueba_
def muros(g):
    """Contra un muro por los dos lados y con la direccion apretada: rebota y se va; al soltar, vuelve a mandar el jugador"""
    o=[]
    for x,s,b in ((380,1,440),(640,-1,564),(420,-1,352)):
        for v in (2,4.5,7.2):
            R,t=muro(g,x,s,v); assert cerca(t,b,16) and (b-t)*s>0,(x,v,t); i=en(R,'px').index(t); f=R[min(i+20,69)]['px']; assert (t-f)*s>20,('pegado',x,s,v,t,f); o.append(abs(t-f))
    g.pon(640,-4.5); g.paso(30,izq=1); g.paso(2); x=g.e()['px']; R=g.paso(25,izq=1); assert R[-1]['px']<x-20; g.paso(20,izq=1); g.paso(2); x=g.e()['px']; R=g.paso(25,der=1); assert R[-1]['px']>x+30,'la direccion no vuelve a contar'
    return f'se aleja {o} puntos en 20 fotogramas'
@prueba_
def bordes(g):
    """Los extremos del mundo"""
    for x,s in ((1775,1),(20,-1)):
        g.pon(x,3*s); R=g.paso(60,**({'der':1} if s>0 else {'izq':1})); xs=en(R,'px'); assert 8<=min(xs) and max(xs)<=1783,(min(xs),max(xs))
@prueba_
def escalon(g):
    """De la plataforma se cae; con un buen ollie se sube desde abajo"""
    g.pon(530,4.5); R=g.paso(30); assert max(en(R,'st'))==AIR and R[-1]['py']==SUELO and R[-1]['px']>590
    g.pon(370,4.5); g.paso(11,salto=1); R=g.paso(20); assert R[-1]['py']==100 and R[-1]['px']>445,R[-1]
@prueba_
def rampa(g):
    """La rampa lanza"""
    g.pon(250,4.5); R=g.paso(40,der=1); a=[e for e in R if e['st']==AIR]; assert a and max(en(a,'px'))>=366,a[-1]; h=100-min(en(a,'py'))
    g.pon(250,7.2); R=g.paso(40,der=1); b=[e for e in R if e['st']==AIR]; return f"a 4,5: hasta x={max(en(a,'px'))} y {h} de alto; a 7,2: hasta x={max(en(b,'px'))} y {100-min(en(b,'py'))}"
@prueba_
def tubo(g):
    """Cuartos de tubo: sube recto, vuelve a caer en la curva, gana velocidad y cruza de lado a lado sin que se pierda de vista"""
    o=[]
    for x,s,l in ((1690,1,1764),(110,-1,28)):
        for k in (0,1):
            g.pon(x,6.5*s); R=g.paso(9)
            if k: R+=g.paso(40,salto=1,hasta=lambda e:abs(e['ang'])>=12)
            R+=g.paso(60,hasta=lambda e:e['vert']>0); assert R[-1]['vert'],R[-1]; A=cae_en(g,60); assert A[-1]['st']==ROLL and abs(A[-1]['ang'])>=9 and A[-1]['vs']*s<0,A[-1]
            assert len({e['px'] for e in A[:-2]})==1; h=84-min(en(A,'py')); assert h>5 and min(en(A,'py'))>=0,(h,min(en(A,'py'))); assert g.msg()=='AIRE DE TUBO' or len(A)<13,(g.msg(),len(A))
            R=g.paso(30); o.append((h,len(A),round(max(abs(v) for v in en(R,'vs')),1)))
    return f'altura sobre el labio, fotogramas en el aire y velocidad al salir: {o}'
@prueba_
def tubo_plataforma(g):
    """Con ARRIBA se sale a la plataforma; de la plataforma se baja pegado a la curva"""
    g.pon(1690,7); R=g.paso(60,arr=1,hasta=lambda e:e['px']>1768); assert R[-1]['px']>1764,R[-1]; R=g.paso(20); assert any(e['st']==ROLL and e['py']==84 for e in R),R[-1]
    g.pon(16,2); R=g.paso(40); assert not any(e['st']==AIR for e in R),'salta en vez de bajar'; assert max(en(R,'vs'))>5 and R[-1]['py']==SUELO,R[-1]
@prueba_
def camara(g):
    """No tiembla: velocidad en medias columnas, pocos cambios de marcha, y el patinador siempre a la vista con sitio por delante"""
    o=[]
    for v in (3,4.5,5.5,7):
        g.pon(600,v); g.po('vcru',int(v*16)+9); R=[]
        for i in range(260):
            e=g.paso(1)[0]; g.po('vsl',int(v*256)&255); g.po('vsh',int(v)); R.append(e)
            if e['px']>690: g.po('pxl',608&255); g.po('pxh',608>>8); g.po('cam',g.pk('cam')-12); R[-1]['salto']=1        # cinta sin fin: 84 puntos = 12 columnas
        c=en(R,'camv'); n=sum(a!=b for a,b in zip(c[40:],c[41:])); x=[(e['px']-e['cam']//1*7) for e in R[40:]]; assert n<=14,(v,n,c); assert min(x)>30 and max(x)<175,(v,min(x),max(x)); o.append((v,n,min(x),max(x)))
    g.nivel(); return f'velocidad, cambios de marcha en 220 fotogramas, x minima y maxima en pantalla: {o}'
@prueba_
def azar(g,minutos=10):
    """Diez minutos de mando al azar: ni se atasca ni se sale del mundo"""
    r=random.Random(7); g.pon(700,0); q=0; ant=None; vistos=[0]*4; mx=(9999,0); alto=999; best=0; fuera=0; n=0; tot=minutos*60*25; quieto=0; X=set()
    while n<tot:
        m=dict(izq=0,der=0,arr=0,aba=0,salto=0,truco=0); h=r.random()
        if h<.8: m[r.choice(('der','der','izq'))]=1
        if r.random()<.2: m[r.choice(('arr','aba'))]=1
        if r.random()<.5: m['salto']=1
        if r.random()<.35: m['truco']=1
        k=r.choice((1,2,3,5,8,12,20)); 
        for e in g.paso(k,**m):
            n+=1; vistos[e['st']]+=1; assert 8<=e['px']<=1783 and 0<=e['py']<=143,e; assert abs(e['vs'])<14,e
            if e['st']==ROLL and s8(g.alisado[e['px']//4])!=127: assert abs(e['py']-round(g.suelo.y(e['px'])))<=16,e
            sx=e['px']-int(e['cam'])*7; fuera+=e['st']!=BAIL and not 0<=sx<=280; X.add(e['px']//32); best=max(best,e['puntos'])
            quieto=quieto+1 if ant and e['px']==ant['px'] and e['py']==ant['py'] and (m['izq']!=m['der']) and e['st']!=BAIL else 0
            assert quieto<60,('atascado',e,m); ant=e
    assert vistos[AIR]>500 and vistos[GRIND]>20 and vistos[BAIL]>50,vistos; assert len(X)>25,len(X); assert fuera<tot*.01,fuera
    return f'{n} fotogramas; suelo/aire/rail/caida {vistos}; {len(X)} de 56 tramos visitados; {best} puntos; {fuera} fotogramas fuera de pantalla'
if __name__=='__main__':
    pide=[a for a in sys.argv[1:] if a!='-v']; g=Pista(); mal=0
    for f in P:
        if pide and f.__name__ not in pide: continue
        try: r=f(g) or ''; print(f'  bien  {f.__name__:16} {r}')
        except AssertionError as x: mal+=1; print(f'  MAL   {f.__name__:16} {x}')
    g.cierra(); print('todo bien' if not mal else f'{mal} pruebas mal'); sys.exit(mal>0)
