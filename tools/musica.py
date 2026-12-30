"""Musica y efectos de LEMONGRIND (todo compuesto para el juego) -> build/musica.inc, que incluye src/sonido.s.
Uso: tools/musica.py, o musica.genera() desde recursos.incluidos().
Portada, notacion por compas (entre |): nota[octava]/semicorcheas ('#' sostenido, 'r' silencio, sin /n = la ultima duracion), @x cambia de
instrumento, %Bm = rasgueo del acorde. Percusion: un signo por semicorchea."""
import os,re
CPS=1015625                                   # Apple IIe PAL
VUELTA,TF=63,16396                            # ciclos por vuelta del lazo de src/sonido.s y por TF (256 vueltas + papeleo, medido: tools/prueba_sonido.py)
N=dict(zip('c c# d d# e f f# g g# a a# b'.split(),range(12)))
def midi(n): m=re.fullmatch(r'([a-g]#?)(\d)',n); return 12*(int(m[2])+1)+N[m[1]]
def hz(n): return 440*2**(((midi(n) if isinstance(n,str) else n)-69)/12)
BASE=midi('d#2')                              # indice 1 = mi2
def inc(f,real=True): return round(f*65536/((256*CPS/TF) if real else CPS/VUELTA))
# ---------- instrumentos de la portada: envolvente (ancho de pulso por TF, se queda en el ultimo) y arpegio [(semitonos, desafinado)], vuelta a
ENV=dict(nada=[0],voz=[128,128,112,96,80,72,64],ras=[104,88,64,40,20,0],bajo=[128,112,88,64,48,40,36],pot=[128,104,80,64,52,44,40,36],
  suave=[24,36,44,48,44,40],palma=[104,64,32,12,0])
ARP=dict(fijo=([(0,0)],0),vib=([(0,0)]*14+[(0,0),(0,7),(0,14),(0,14),(0,7),(0,0)],14),may=([(0,0),(4,0),(7,0)],0),men=([(0,0),(3,0),(7,0)],0),
  quin=([(0,0),(7,0),(12,0)],0))
INS=dict(v=('voz','vib'),M=('ras','may'),m=('ras','men'),b=('bajo','fijo'),q=('pot','quin'),s=('suave','vib'),p=('palma','quin'))
ACO={'Bm':'@m b4','A':'@M a4','G':'@M g4','F#':'@M f#4','D':'@M d5','C':'@M c5','F#m':'@m f#4','Em':'@m e4','GG':'@M g5'}
# ---------- la cancion: estrofa ska en si menor por cadencia andaluza; estribillo punk en re con el do natural de paso
R4=lambda a:f'r/2 %{a}/2 r/2 %{a}/2 r/2 %{a}/2 r/2 %{a}/2 |'
W=lambda *n:'@b '+' '.join(f'{x}/2' for x in n)+' |'
SKA,SKA2='k.h.s.h.k.k.s.h.','k.h.s.h.k.k.s.ss'
PUNK,PUNK1,PUNK2='k.h.s.k.h.k.s.h.','x...s.k.h.k.s.h.','k.h.s.k.k.s.s.ss'
VIVO,VIVO1='k.s.k.s.k.s.k.s.','x...k.s.k.s.k.s.'
SEC=dict(
 entrada=(
  '@p b3/2 b3 @q d4 @p b3 @q e4 d4 c#4 a3 | @p b3/2 b3 @q d4 @p b3 @q f#4/4 e4/4 | @p b3/2 b3 @q d4 @p b3 @q e4 d4 c#4 a3 | @q g3/4 a3/4 a#3/2 r/2 c#4/1 c#4/1 e4/2 |',
  '@b b2/2 b2 d3 b2 e3 d3 c#3 a2 | b2/2 b2 d3 b2 f#3/4 e3/4 | b2/2 b2 d3 b2 e3 d3 c#3 a2 | g2/4 a2/4 a#2/2 r/2 c#3/1 c#3/1 e3/2 |',
  ['x.......k...k.k.','k...s...k...s.k.','k.h.s.h.k.h.s.h.','k...k...s.t.TTss']),
 estrofa=(
  R4('Bm')+R4('A')+R4('G')+'r/2 %F#/2 r/2 %F#/2 @v c#5/2 d5/2 c#5/2 a#4/2 |'+R4('Bm')+R4('A')+'r/2 %G/2 r/2 %G/2 @v b4/2 d5/2 g5/2 e5/2 | f#5/6 e5/2 c#5/2 a#4/2 f#4/4 |',
  W('b2','r','d3','f#3','r','f#3','d3','b2')+W('a2','r','c#3','e3','r','e3','c#3','a2')+W('g2','r','b2','d3','r','d3','b2','g2')+W('f#2','r','a#2','c#3','f#3','e3','c#3','a#2')+
  W('b2','r','d3','f#3','r','b3','f#3','d3')+W('a2','r','c#3','e3','r','a3','e3','c#3')+W('g2','r','b2','d3','g3','d3','b2','d3')+W('f#2','f#2','f#2','a#2','c#3','c#3','e3','c#3'),
  [SKA]*3+[SKA2]+[SKA]*3+['k.h.s.k.t.t.T.ss']),
 copla=(
  '@v f#5/2 %Bm/2 @v f#5/2 g5/2 f#5/2 %Bm/2 @v d5/2 %Bm/2 | @v e5/2 %A/2 @v e5/2 f#5/2 e5/2 %A/2 @v c#5/2 %A/2 | @v d5/2 %G/2 @v d5/2 e5/2 d5/2 %G/2 @v b4/2 %G/2 | @v c#5/2 d5/2 c#5/2 a#4/2 f#4/2 %F#/2 r/2 %F#/2 |'
  '@v f#5/2 %Bm/2 @v f#5/2 g5/2 a5/2 %Bm/2 @v f#5/2 %Bm/2 | @v e5/2 %A/2 @v a5/2 g5/2 e5/2 %A/2 @v c#5/2 %A/2 | @v d5/2 g5/2 b5/2 %G/2 @v a5/2 g5/2 %G/2 @v d5/2 | c#5/2 e5/2 f#5/2 %F#/2 @v a#5/4 f#5/4 |',
  W('b2','b2','d3','f#3','b2','f#3','d3','f#3')+W('a2','a2','c#3','e3','a2','e3','c#3','e3')+W('g2','g2','b2','d3','g2','d3','b2','d3')+W('f#2','f#2','a#2','c#3','f#3','c#3','a#2','c#3')+
  W('b2','b2','d3','f#3','b2','b3','f#3','d3')+W('a2','a2','c#3','e3','a2','a3','e3','c#3')+W('g2','g2','b2','d3','g3','d3','b2','d3')+W('f#2','r','f#2','r','a#2','a#2','c#3','c#3'),
  ['x.h.s.h.k.k.s.h.']+[SKA]*2+[SKA2]+[SKA]*3+['k.k.s.k.k...s.ss']),
 puente=(
  '@p e4/2 e4 @q g4 @p e4 @q b4 @p e4 @q g4 @p e4 | g4/2 g4 @q b4 @p g4 @q d5 @p g4 @q b4 @p g4 | a4/2 a4 @q c#5 @p a4 @q e5 @p a4 @q c#5 @p a4 | @v a5/3 a5/3 g5/2 r/2 a4/2 b4/2 c#5/2 |',
  W(*['e3']*8)+W(*['g2']*8)+W(*['a2']*8)+'@b a2/3 a2/3 a2/2 r/8 |',
  ['k.h.k.h.k.h.k.h.','k.h.k.h.k.h.k.h.','k.k.k.k.s.s.s.s.','k..k..s...t.t.T.']),
 estribillo=(
  '@v f#5/6 e5/6 d5/4 | e5/6 c#5/6 a4/4 | g5/6 e5/6 c5/4 | d5/4 b4/2 d5/2 g5/8 |'
  'f#5/2 f#5/2 a5/2 f#5/4 e5/2 d5/4 | c#5/6 e5/6 f#5/4 | b4/2 d5/2 g5/2 f#5/4 e5/2 d5/4 | e5/8 c#5/2 d5/2 e5/2 g5/2 |',
  W(*['d3']*6,'e3','f#3')+W(*['a2']*6,'c#3','a2')+W(*['c3']*6,'d3','e3')+W(*['g2']*6,'a2','b2')+W(*['d3']*8)+W(*['f#2']*6,'a#2','c#3')+W(*['g2']*6,'b2','d3')+W(*['a2']*5,'b2','c#3','e3'),
  [PUNK1]+[PUNK]*2+[PUNK2]+[PUNK]*3+['k.h.s.k.s.k.sstT']),
 estribillo2=(
  '@v f#5/4 %D/2 @v e5/4 %D/2 @v d5/4 | e5/4 %A/2 @v c#5/4 %A/2 @v a4/4 | g5/4 %C/2 @v e5/4 %C/2 @v c5/4 | d5/4 b4/2 d5/2 g5/4 b5/4 |'
  'a5/2 a5/2 f#5/2 a5/4 g5/2 f#5/4 | f#5/4 %F#/2 @v e5/4 %F#/2 @v c#5/4 | d5/2 e5/2 f#5/2 g5/4 e5/2 c#5/4 | d5/10 a4/2 d5/2 r/2 |',
  W(*['d3']*6,'e3','f#3')+W(*['a2']*6,'c#3','a2')+W(*['c3']*6,'d3','e3')+W(*['g2']*6,'a2','b2')+W(*['d3']*6,'c#3','b2')+W(*['f#2']*4,*['a#2']*2,*['c#3']*2)+W('g2','g2','g2','a2','a2','a2','c#3','e3')+W('d3','d3','d3','a2','d3','a2','d3','r'),
  [VIVO1]+[VIVO]*2+[PUNK2]+[VIVO1]+[VIVO]*2+['x.k.s.k.k.s.k...']),
 callejon=(
  '@s b4/12 c#5/2 d5/2 | c#5/8 b4/8 | d5/12 e5/2 f#5/2 | e5/8 d5/8 | g5/12 f#5/2 e5/2 | f#5/8 e5/8 | @v f#5/4 e5/4 c#5/4 a#4/4 | f#4/2 a#4/2 c#5/2 e5/2 f#5/6 r/2 |',
  '@b b2/3 b2/3 b2/2 f#3/2 b3/2 a3/2 f#3/2 | b2/3 b2/3 b2/2 a2/2 a2/2 a#2/2 a#2/2 | g2/3 g2/3 g2/2 d3/2 g3/2 f#3/2 d3/2 | g2/3 g2/3 g2/2 f#2/2 f#2/2 f2/2 f2/2 |'
  'e2/3 e3/3 e2/2 b2/2 e3/2 d3/2 b2/2 | e2/3 e3/3 e2/2 e3/2 e3/2 f3/2 f3/2 | f#3/4 e3/4 c#3/4 a#2/4 | f#2/2 f#2/2 f#2/2 f#2/2 f#2/2 a#2/2 c#3/2 e3/2 |',
  ['k..h..h.s...h.h.','k..h..h.s...h.k.']*3+['k...h...s...h...','s.s.s.s.ssssssss']))
ORDEN=['entrada','estrofa','copla','puente','estribillo','estribillo2','callejon']; BUCLE='estrofa'
GOLPES='.kshxtT'                              # y los que solo son colas
dpar=dict(k=128,s=0,h=36,x=0,t=128+8,T=128+16,x2=0,x3=110,s2=70); dsig=dict(s='s2',x='x2',x2='x3',x3='s2')
DK=[[230,150,100,65],[420,350,290,240],[270,220,180,150]]; CAJA=205
def voz(txt,quien):
    """-> [compases de sucesos (semicorcheas, codigo de nota, instrumento)]"""
    ins,dur,B='v',2,[]
    for i,c in enumerate(x for x in txt.split('|') if x.strip()):
        o=[]
        for t in c.split():
            if t[0]=='@': ins=t[1:]; continue
            n,_,d=t.partition('/'); dur=int(d) if d else dur; k=ins
            if n[0]=='%': a,n=ACO[n[1:]].split(); k=a[1:]
            o.append((dur,0 if n=='r' else midi(n)-BASE,k))
        assert sum(x[0] for x in o)==16,f'{quien}, compas {i+1}: {sum(x[0] for x in o)} semicorcheas'
        B.append(o)
    return B
def codifica(ev,ini):
    b=bytearray(); L=I=None
    for d,n,k in ev:
        if n and k!=I: b.append(0xC0+ini.index(k)); I=k
        if d!=L: b.append(0x80+d); L=d
        b.append(n)
    return bytes(b)
def partitura():
    """notas para comprobar: [(semicorchea, duracion, midi, instrumento)] por voz, y los golpes"""
    V=[[],[]]; G=[]; t=0
    for s in ORDEN:
        *v,g=SEC[s]
        for j in 0,1:
            u=t
            for c in voz(v[j],s):
                for d,n,k in c:
                    if n: V[j].append((u,d,n+BASE,k))
                    u+=d
        for c in g:
            for i,x in enumerate(c):
                if x!='.': G.append((t+i,x))
            t+=16
    return V,G,t
# ---------- partida: pasos de 6 octetos (src/sonido.s, `prog`)
def P8(x): v=round(x*256); assert 256<=v<255*256,f'periodo fuera de margen: {x:.1f}'; return v
def paso(*a): *b,s=a; return bytes([*b,s&255,(s>>8)&255])
def T(f0,f1=None,d=.5,n=0,ms=16):
    """Onda de f0 a f1 hercios en ms milisegundos (o en sus n periodos), ancho d. n=0: hasta el retrazo (tras el barrido se queda en f1)"""
    f1=f1 or f0; t0,t1=CPS/f0,CPS/f1; w=min(255,max(1,round((min(t0,t1)*d-6)/14))); p0,p1=((t-55-14*w)/20 for t in (t0,t1)); a,z=P8(p0),P8(p1)
    if f0==f1: return paso(w,n,a&255,a>>8,0)
    k=n or max(1,round(ms/1000*(f0+f1)/2)); b=paso(w,k,a&255,a>>8,round((z-a)/k)); return b if n else b+T(f1,d=d)
def R(k0,k1=None,m=0xB8,n=0,ms=14):
    """Ruido de k0 a k1 kHz de reloj. m=$B8 blanco; $60 metalico (periodo de 127)"""
    k1=k1 or k0; a,z=(round((CPS/k/1000-45)/14) for k in (k0,k1)); assert 1<=min(a,z) and max(a,z)<256,(k0,k1)
    if a==z: return paso(0,n,m,a,0)
    q=n or min(255,round(ms*(k0+k1)/2)); b=paso(0,q,m,a,round((z-a)/q*256)); return b if n else b+R(k1,m=m)
CALLA=b'\xff'
A=lambda *n,d=.5,per=6:b''.join(T(hz(x),d=d,n=per) for x in n)+CALLA            # notas seguidas en un fotograma: un rasgueo
SFX=[('OLLIE',3,[R(15,9,n=40)+T(240,520),T(520,900,d=.3)]),
 ('CAE',3,[T(210,130,d=.7,n=2)+R(7,4,n=60)+CALLA,R(4,3,n=30)+CALLA]),
 ('GRIND',0,None),
 ('TRUCO',3,[T(700,1250,d=.25),T(1250,1700,d=.12)]),
 ('COBRA',5,[T(hz(n),d=d) for n,d in (('d5',.5),('f#5',.5),('a5',.5),('d6',.5),('a5',.25),('d6',.5),('d6',.25),('d6',.1))]),
 ('CAIDA',8,[T(760,640),T(600,480),T(450,350),T(320,240),T(190,130,d=.6,n=2)+R(9,4),R(5,3),R(3,2.5,n=30)+CALLA]),
 ('CHAPA',5,[T(hz('b5')),T(hz('f#6')),T(hz('f#6'),d=.25),T(hz('f#6'),d=.12),T(hz('f#6'),d=.06)]),
 ('ROMPE',4,[T(300,150,n=2)+R(16,11),R(12,8),R(9,6),R(6,4,n=90)+CALLA,R(4,3,n=40)+CALLA]),
 ('GATO',7,[T(420,560,d=.2),T(580,760,d=.25),T(780,840,d=.3),T(840,820,d=.3),T(800,700,d=.25),T(680,540,d=.2),T(520,420,d=.12)]),
 ('ESPECIAL',6,[A(*x,d=d) for x,d in ((('b4','d5','f#5'),.5),(('d5','f#5','b5'),.5),(('f#5','b5','d6'),.5),(('b5','d6','f#6'),.5))]+[T(hz('b5'),hz('b6')),T(hz('b5'),hz('b6'),d=.25),T(hz('b5'),hz('b6'),d=.1)]),
 ('MENU',2,[T(hz('f#5'),d=.3,n=7)+CALLA]),
 ('TIEMPO',5,[T(hz('a5'),d=.4),T(hz('a5'),d=.2)]),
 ('SIRENA',6,[T(hz(n),d=d) for n in ('a5','d5')*2 for d in (.5,.5,.4,.3)]),                          # la de dos tonos, dos veces
 ('GRITO',7,[T(420,900,d=.35),T(900,1150,d=.3),T(1150,1050,d=.3),T(1050,1180,d=.3),T(1180,1020,d=.3),T(1000,700,d=.25),T(680,420,d=.15)]),
 ('SILBATO',2,[T(2350,2600,d=.4),T(2600,2350,d=.4),T(2350,2600,d=.25)])]
ROCE=[R(k,m=0x60) for k in (13,14.5,12,16)]
# base ritmica: golpes, notas (el bajo, en la octava que ese rato permite oir) y rasgueos
RG=dict(k=T(400,190,d=.5,n=2)+CALLA,s=R(15,10,n=75)+CALLA,h=R(17,n=22)+CALLA)
BAJO='e3 f#3 g3 a3 a#3 b3 c4 c#4 d4 e4'.split()
RN={n:T(hz(n),d=.13 if hz(n)>180 else .19)+T(hz(n),d=.06 if hz(n)>190 else .1 if hz(n)>180 else .18) for n in BAJO}   # nota y cola
for n,x in {'Bm':'b4 d5 f#5','A':'a4 c#5 e5','G':'g4 b4 d5','F#':'f#4 a#4 c#5','D':'a4 d5 f#5','C':'g4 c5 e5'}.items(): RN[n]=A(*x.split(),d=.1,per=2)
def compas(g,n):
    """g: 16 golpes; n: 8 corcheas ('-' nada)"""
    n=n.split(); assert len(g)==16 and len(n)==8,(g,n); k=list(RN)
    return [('.ksh'.index(c)<<6)|(0 if i&1 or n[i//2]=='-' else k.index(n[i//2])+1) for i,c in enumerate(g)]
COMPASES=dict(Bm=compas('k...s...k.k.s...','b3 Bm f#3 Bm b3 Bm d4 Bm'),A=compas('k...s...k.k.s...','a3 A e3 A a3 A c#4 A'),
 G=compas('k...s...k.k.s...','g3 G - G g3 G b3 G'),Fs=compas('k...s...k.k.s...','f#3 F# - F# a#3 F# c#4 F#'),
 Fr=compas('k...s...k.s.s.ss','f#3 F# f#3 F# a#3 a#3 c#4 e4'),
 D=compas('k...s.k...k.s...','d4 d4 d4 d4 d4 d4 a3 b3'),Ap=compas('k...s.k...k.s...','a3 a3 a3 a3 a3 a3 e3 a3'),
 C=compas('k...s.k...k.s...','c4 c4 c4 c4 c4 c4 b3 c4'),Gp=compas('k...s.k...k.s...','g3 g3 g3 g3 g3 g3 a3 b3'),
 Gr=compas('k...s.k.s...s.ss','g3 g3 g3 g3 a3 a3 b3 c#4'),
 Bs=compas('k..k..k.s.....k.','b3 - - b3 - d4 - f#3'),Es=compas('k..k..k.s.....k.','e3 - - e3 - g3 - b3'),
 Gs=compas('k..k..k.s.....k.','g3 - - g3 - b3 - d4'),Fz=compas('k...k...s.s.s.ss','f#3 - f#3 - a#3 - c#4 e4'))
LISTA='Bm A G Fs Bm A G Fr D Ap C Gp D Ap C Gr Bm A G Fs Bm A G Fr D Ap C Gp D Ap C Gr Bs Bs Es Es Gs Gs Fs Fz'.split()
def genera(sal='build/musica.inc'):
    o=[]; tam=0
    def by(l,d):
        nonlocal tam
        d=list(d); tam+=len(d); o.append(f'{l}: .byte '+','.join(map(str,d[:32]))); o.extend(' .byte '+','.join(map(str,d[i:i+32])) for i in range(32,len(d),32))
    def tabla(l,h,noms): by(l,[]) if not noms else o.extend([f'{l}: .byte '+','.join('<'+n for n in noms),f'{h}: .byte '+','.join('>'+n for n in noms)])
    ini=list(INS); pat={}; O=[[],[],[]]; b0=None
    def pon(d): return pat.setdefault(d,len(pat)+1)
    for s in ORDEN:
        if s==BUCLE: b0=len(O[0])
        a,b,g=SEC[s]; a,b=voz(a,s),voz(b,s+' (bajo)'); assert len(a)==len(b)==len(g) and len(a)%2==0,f'{s}: {len(a)} {len(b)} {len(g)} compases'
        for i in range(0,len(a),2):
            O[0].append(pon(codifica(a[i]+a[i+1],ini))); O[1].append(pon(codifica(b[i]+b[i+1],ini)))
            c=[GOLPES.index(x) for x in g[i]+g[i+1]]; assert len(c)==32,(s,i); O[2].append(pon(bytes(c[j]|c[j+1]<<4 for j in range(0,32,2))))
    o.append(f'ORD_BUCLE={b0}'); by('ord1',O[0]+[0]); by('ord2',O[1]); by('ordd',O[2])
    for d,i in pat.items(): by(f'mp{i}',d)
    n=[f'mp{i}' for i in pat.values()]; o.append('patl=*-1'); o.append(' .byte '+','.join('<'+x for x in n)); o.append('path=*-1'); o.append(' .byte '+','.join('>'+x for x in n)); tam+=2*len(n)
    F=[0]+[inc(hz(BASE+i)) for i in range(1,64)]; by('ftl',[x&255 for x in F]); by('fth',[x>>8 for x in F])
    e=[]; pe={}
    for k,v in ENV.items(): pe[k]=len(e); e+=v+[255]
    by('envt',e); ao,ad,an,pa=[],[],[],{}
    for k,(v,vu) in ARP.items():
        pa[k]=len(ao); an+=[pa[k]+(i+1 if i+1<len(v) else vu) for i in range(len(v))]; ao+=[x for x,_ in v]; ad+=[x for _,x in v]
    by('arpo',ao); by('arpd',ad); by('arpn',an); by('inse',[pe[a] for a,_ in INS.values()]); by('insa',[pa[a] for _,a in INS.values()])
    D=list(GOLPES)+[k for k in dpar if k not in GOLPES]; by('dpar',[dpar.get(k,0) for k in D]); by('dsig',[D.index(dsig[k]) if k in dsig else 0 for k in D])
    assert all(v<128 or v%8==0 for v in dpar.values())
    o.append(f"D_CAJA={D.index('s')}\nCAJA_INC={inc(CAJA)}"); K=[inc(f,0) for d in DK for f in d]; by('dkt',[x for k in K for x in (k&255,k>>8)])
    # efectos y base
    for i,(n,_,p) in enumerate(SFX): by(f'fx{i+1}',b''.join(p)+b'\xfe') if p else None
    n=[f'fx{i+1}' if p else 'fx1' for i,(_,_,p) in enumerate(SFX)]; tabla('sfxl','sfxh',n); tam+=2*len(n)
    for i,p in enumerate(ROCE): by(f'ro{i}',p)
    tabla('roce_l','roce_h',[f'ro{i}' for i in range(4)]); tam+=8
    for i,p in enumerate(RG.values()): by(f'rg{i}',p)
    tabla('rgl','rgh',[f'rg{i}' for i in range(3)]); tam+=6
    for i,p in enumerate(RN.values()): by(f'rn{i}',p)
    tabla('rnl','rnh',[f'rn{i}' for i in range(len(RN))]); tam+=2*len(RN)
    o.append('.segment "LC"'); c=list(COMPASES); assert len(c)<=15; o.append(f'NACORDE={len(BAJO)+1}'); by('rfilas',[x for k in c for x in COMPASES[k]]); by('rorden',[c.index(x)*16 for x in LISTA]+[255])
    by('sfxpr',[p for _,p,_ in SFX])
    os.makedirs(os.path.dirname(sal) or '.',exist_ok=True); open(sal,'w').write('\n'.join(o)+'\n'); return tam
if __name__=='__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); t=genera(); V,G,f=partitura()
    print(f'build/musica.inc: {t} octetos; {f//16} compases, {f*5*TF/CPS:.1f} s, {60*CPS/(20*TF):.1f} negras/min; {len(V[0])}+{len(V[1])} notas, {len(G)} golpes; base de la partida: {len(LISTA)} compases')
