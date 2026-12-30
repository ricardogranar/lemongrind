"""Prueba de sonido.s en el emulador: afinacion, ritmo, efectos, prioridades y que la partida no pierde fotogramas.
Uso (tras tools/construye.py): tools/prueba_sonido.py [portada] [salida] [efectos] [base] [ritmo25]. Deja los WAV en build/wav/. EMU=build/hw/emuhw = emulador fiel."""
import sys,os,wave; sys.path.insert(0,'tools')
import numpy as np, musica
from driver import *
from musica import hz,CPS,TF
D='build/wav/'; os.makedirs(D,exist_ok=True); FALLOS=[]
FX=[n for n,_,_ in musica.SFX]
def di(ok,t): print(('  bien  ' if ok else '  MAL   ')+t); ok or FALLOS.append(t)
def lee(f): w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.,w.getframerate()
def pico(x,sr,f0,f1):
    """frecuencia del pico mas alto entre f0 y f1"""
    n=1<<18; y=np.abs(np.fft.rfft(x*np.hanning(len(x)),n)); a,b=int(f0*n/sr),int(f1*n/sr)+1; k=a+int(np.argmax(y[a:b]))
    if 0<k<len(y)-1: p,q,r=np.log(y[k-1:k+2]+1e-12); k+=np.clip((p-r)/(2*(p-2*q+r)-1e-9),-.5,.5)
    return k*sr/n
def cent(f,g): return 1200*np.log2(f/g)
def llama(g,donde,a):
    """el proximo `jsr donde` de la memoria principal (nucleo) llamara a `a`"""
    m=g.pk('entrada',400); o=bytes([0x20,g.a(donde)&255,g.a(donde)>>8]); k=bytes(m).find(o); assert k>=0,f'no veo jsr {donde}'
    g.po(g.a('entrada')+k+1,a&255); g.po(g.a('entrada')+k+2,a>>8)
def en_portada(): g=Juego(); g.hasta('entrada'); llama(g,'portada',g.a('mus_portada')); g.hasta('portmus'); return g
BUZ=0x2F0                                                    # buzon: el juego llama a snd con lo que se deje aqui (0 = nada)
def en_partida(base=0,quieto=False):
    """al bucle del juego sin pasar por portada ni menus, con un buzon para pedir efectos en lugar de `hud`"""
    g=Juego().entra(0); g.po(0x2E0,0x60)
    h,s=g.a('hud'),g.a('snd'); c=[0xAD,BUZ&255,BUZ>>8,0xF0,6,0x9C,BUZ&255,BUZ>>8,0x20,s&255,s>>8,0x4C,h&255,h>>8]
    for i,b in enumerate(c): g.po(0x2C0+i,b)
    g.po(BUZ,0); llama(g,'hud',0x2C0); g.po('mus_on',base); g.cuadros(20); return g      # 20: que acabe el pitido del YA
def portada():
    print('PORTADA'); V,G,filas=musica.partitura(); g=en_portada(); g.hasta('evento'); g.c('wav0'); c0=g.regs()['cyc']; FI=1000; T=[c0]
    for i in range(16): g.c(f'cyc {int(filas*5*TF/16)-20000}'); g.regs(); g.hasta('evento'); T.append(g.regs()['cyc'])
    g.c(f'cyc {8*16*5*TF}',f'wav {D}portada.wav'); g.regs(); g.cierra()                       # la cancion y 8 compases de la vuelta
    x,sr=lee(D+'portada.wav'); print(f'  {D}portada.wav: {len(x)/sr:.1f} s, pico {abs(x).max():.2f}, eficaz {x.std():.2f}')
    fila=5*TF/CPS; E=[[],[]]
    for j in 0,1:
        for t,d,m,k in V[j]:
            if k in 'vsb' and d>=(4 if j==0 else 3):
                s=x[int((t*fila+.02)*sr):int(((t+d)*fila-.004)*sr)]; r=np.exp2(1/12); f=hz(m); h=(1,3)[j]; E[j].append((cent(pico(s,sr,f*h/r,f*h*r)/h,f),m,t))   # el bajo, por su tercer armonico: mas fino
    for j,n in enumerate(('melodia','bajo')):
        e=np.array([q[0] for q in E[j]]); p=sorted(E[j],key=lambda q:-abs(q[0]))[:3]
        di(abs(np.median(e))<8 and np.percentile(abs(e),90)<30,f'{n}: {len(e)} notas, desviacion mediana {np.median(e):+.1f} cents, 90 % por debajo de {np.percentile(abs(e),90):.1f}; peores {[(round(a),m,t) for a,m,t in p]}')
    return x,sr
def tempo():
    V,G,filas=musica.partitura(); g=en_portada(); g.hasta('evento'); a=g.regs()['cyc']; n=0; M=[]
    for i in range(2*filas): g.hasta('evento'); M.append(g.regs()['cyc'])
    f=np.diff(np.array([a]+M)[::2]); tf=f.sum()/len(f)/5
    di(abs(tf/TF-1)<.002,f'TF medio medido {tf:.0f} ciclos (musica.py dice {TF}); semicorchea {f.min()}-{f.max()} ciclos; {60*CPS/(20*tf):.1f} negras/min')
    ini=musica.ORDEN.index(musica.BUCLE); g.cierra()
def salida():
    print('SALIR DE LA PORTADA')
    def vuelve(g,n=12): g.c(f"until {g.a('menu'):x} {n}"); return g.lee().startswith('hit')
    def nueva(antes=()):
        g=Juego(); g.hasta('entrada'); llama(g,'portada',g.a('mus_portada')); g.c(*antes); g.hasta('portmus'); return g
    g=nueva(); di(not vuelve(g,60),'sin tocar nada sigue sonando'); g.c('hold 20'); a=g.regs()['cyc']; ok=vuelve(g); b=g.regs()
    di(ok and b['cyc']-a<2.2*TF,f'ESPACIO: vuelve en {(b["cyc"]-a)/CPS*1000:.0f} ms'); g.cierra()
    g=nueva(('hold 58',)); di(not vuelve(g,100),'una tecla que ya venia apretada no la salta, ni con autorrepeticion'); g.c('hold 0','run 5','hold 58'); di(vuelve(g),'pero otra pulsacion si'); g.cierra()
    g=nueva(('btn 0 1',)); di(not vuelve(g,20),'un boton que ya venia apretado no la salta'); g.c('btn 0 0','run 5','btn 0 1'); a=g.regs()['cyc']; ok=vuelve(g); b=g.regs()['cyc']
    di(ok and g.pk('ibtn')&1==1,f'soltar y volver a apretar, si ({(b-a)/CPS*1000:.0f} ms), y para `input` no es un boton nuevo'); g.cierra()
    g=nueva(('ruido 100000 40',)); di(not vuelve(g,250),'parasitos de 40 ciclos en los botones: 5 s sin saltar'); g.cierra()
def vuelca(g,f):
    g.c(f'wav {D}{f}.wav','regs')
    while 'PC=' not in g.lee(): pass                      # si no ha sonado nada, el emulador lo dice antes
    return lee(f'{D}{f}.wav')
def calla(x,sr): return abs(x[int(.2*sr):]).max()<.02     # el principio es el filtro asentandose
def graba(g,f,n): g.hasta('bucle'); g.c('wav0'); g.cuadros(n); return vuelca(g,f)
def efectos():
    print('EFECTOS (sin base)'); g=en_partida(0); X=[]
    x,sr=graba(g,'nada',10); di(calla(x,sr),'sin efectos, silencio')
    for i,(n,p,pr) in enumerate(musica.SFX):
        k=len(pr) if pr else 12
        if pr: g.po(BUZ,i+1); x,sr=graba(g,n,k+4)
        else:
            g.hasta('bucle'); g.c('wav0')
            for _ in range(k): g.po(BUZ,i+1); g.cuadros(1)
            g.cuadros(4); x,sr=vuelca(g,n)
        c=int(sr*40560/CPS); s=np.abs(np.concatenate([[0],np.diff(x)])); y=[s[j:j+c].max()>.05 for j in range(0,len(x)-c//2,c)]; q=len(y)-y[::-1].index(True) if any(y) else 0
        o=[]
        for j in range(q):
            z=x[j*c:(j+1)*c]; o.append(f'{pico(z,sr,100,4000):.0f}')
        di(k-1<=q<=k+2,f'{n:9} {q} fotogramas de {k}; pico Hz: '+' '.join(o)); X.append(x)
    a=np.concatenate(X); w=wave.open(D+'efectos.wav','w'); w.setparams((1,2,sr,0,'NONE','')); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
    # prioridades
    def pide(*l):
        for n in l: g.po(BUZ,FX.index(n)+1); g.cuadros(1)
    g.cuadros(10); pide('CAIDA','OLLIE'); di(g.pk('sfx_p')==8,'OLLIE no tapa a CAIDA'); g.cuadros(12); di(g.pk('sfx_p')==0,'y CAIDA se acaba sola')
    pide('OLLIE','CAIDA'); di(g.pk('sfx_p')==8,'CAIDA si tapa a OLLIE'); g.cuadros(12)
    o=[]                                                     # cuantos mas trucos lleva el combo, mas agudo
    for m in 0,2,4,6,0x25:
        g.hasta('bucle'); g.po('tcob',0); g.po('mult',m); g.po(BUZ,FX.index('TRUCO')+1); x,sr=graba(g,'truco',4); g.po('mult',0); g.cuadros(4); o.append(pico(x[:int(sr*40560/CPS)],sr,300,4000))
    di(all(b>a*1.03 for a,b in zip(o,o[1:4])) and abs(cent(o[3],o[4]))<120,'TRUCO sube con el combo, hasta el sexto: '+' '.join(f'{v:.0f}' for v in o)+' Hz'); g.cierra()
def compases(c,F,n,x,sr):
    pt=np.array([b for k in musica.LISTA for b in musica.COMPASES[k]]); B=len(musica.BAJO); mal=[]; k=[]; col=[]
    for i in range(n):                                       # dos fotogramas por semicorchea
        q=c[(c>=F[i])&(c<F[i+1])]; b=pt[i//2]; gp,nt=b>>6,b&63; debe=(b!=0) if i%2==0 else 0<nt<=B
        if (len(q)>1)!=debe: mal.append(i)
        elif 0<nt<=B and (i%2 or not gp): (col if i%2 and not gp else k).append(cent(CPS/np.median(q[2:]-q[:-2]),hz(musica.BAJO[nt-1])))
    di(not mal,f'{(pt!=0).sum()} golpes y notas, cada uno en su fotograma ({len(x)/sr:.1f} s, {60*CPS/(8*40560):.0f} negras/min) {mal[:5]}')
    k,col=np.array(k),np.array(col); di(abs(k).max()<25 and abs(col).max()<25,f'bajo: {len(k)} rafagas entre {k.min():+.0f} y {k.max():+.0f} cents; {len(col)} colas entre {col.min():+.0f} y {col.max():+.0f}')
def base():
    print('BASE RITMICA'); g=en_partida(1); g.hasta('bucle')
    for v in 'm_or','m_fr','m_tk','m_dv': g.po(v,0)
    n=len(musica.LISTA)*32; g.c('wav0'); F=[]
    for i in range(n): g.hasta('snd_idle'); F.append(g.regs()['cyc'])
    os.path.exists(D+'clics.txt') and os.remove(D+'clics.txt'); g.cuadros(1); g.c(f'clics {D}clics.txt'); x,sr=vuelca(g,'base'); F.append(F[-1]+40560)
    if not os.path.exists(D+'clics.txt'): print('  (este emulador no apunta los chasquidos del altavoz: el ritmo y la afinacion de la base solo se miden con build/emu)')
    else: compases(np.loadtxt(D+'clics.txt'),F,n,x,sr)
    g.tecla('M'); y,_=graba(g,'base_m',40); di(calla(y,sr) and g.pk('mus_on')==0,'con M se calla'); g.tecla('M'); y,_=graba(g,'base_m',40); di(not calla(y,sr) and g.pk('mus_on')==1,'y con otra M vuelve')
    def solo(b): g.po('mus_on',b); g.cuadros(4); g.po(BUZ,FX.index('COBRA')+1); g.cuadros(1); g.hasta('bucle'); g.c('wav0'); g.cuadros(7); z,_=vuelca(g,'cede'); return z[int(.1*sr):]
    a,b=solo(1),solo(0); m=min(len(a),len(b)); fa,fb=(pico(z[:m],sr,300,2000) for z in (a,b)); di(abs(cent(fa,fb))<30,f'COBRA suena igual con base y sin ella ({fa:.0f} y {fb:.0f} Hz)'); os.remove(D+'cede.wav'); g.cierra()
def cuadros(g,n,cada):
    F=[]
    for i in range(n): cada(g,i); g.hasta('flip',60); g.c('flips 1 60'); F.append(g.regs()['cyc'])
    return np.diff(F)
def ritmo25():
    print('FOTOGRAMAS POR SEGUNDO'); R={}
    def piloto(g,i): g.mando(der=1,salto=int(i%22<8))
    def lio(g,i): piloto(g,i); i%7==3 and g.po(BUZ,1+i//7%12); i%50>30 and g.po(BUZ,3)
    for t,b,f in (('sin sonido',0,piloto),('con base',1,piloto),('base, efectos y roce',1,lio)):
        g=en_partida(b); d=cuadros(g,330,f); R[t]=d; px=g.w('pxl'); g.cierra()
        l=int((d>45000).sum()); print(f'  {t}: {CPS/d.mean():.2f} fps, media {d.mean():.0f} ciclos, {d.min()}-{d.max()}, {l} fotogramas tardios, px final {px}')
    a=[int((d>45000).sum()) for d in R.values()]; di(a[0]==a[1]==a[2],f'fotogramas tardios: {a}, iguales con y sin sonido'); di(all(abs(CPS/d.mean()-25.04)<.05 for d in R.values()) or a[0]>0,'25 fps')
if __name__=='__main__':
    q=sys.argv[1:] or ['portada','salida','efectos','base','ritmo25']
    for t in q:
        if t=='portada': tempo()
        globals()[t]()
    print('TODO BIEN' if not FALLOS else f'{len(FALLOS)} FALLOS: '+'; '.join(FALLOS)); sys.exit(bool(FALLOS))
