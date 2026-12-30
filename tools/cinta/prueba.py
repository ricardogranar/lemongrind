#!/usr/bin/env python3
"""Prueba el audio que graba el disquete en el emulador fiel (tools/hw, con la ROM real y el Disk II a nivel de flujo magnetico).
Uso: tools/cinta/prueba.py [entera] [margenes] [averias] [limites] [--web DIR] [-j N]      Sin nada: entera, margenes y averias
  entera    disquete sin formatear: LOAD, formateo, grabacion, comparacion sector a sector, RETURN, arranque del disco recien grabado y partida
  margenes  lo mismo hasta la comparacion con el audio deformado (volumen, ruido, velocidad...) y con otras disqueteras
  averias   lo que sale en pantalla cuando algo va mal, y que apagar, encender y repetir lo arregla (lo que cuenta README.md)
  limites   hasta donde aguanta cada cosa (informativo)"""
import concurrent.futures as cf,os,re,subprocess,sys,tempfile,wave
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); os.chdir(R); sys.path[:0]=['tools','tools/hw']
from alargar import cabeceras
from driver import Juego
HW='build/hw/emuhw'; fallos=[]; T=tempfile.mkdtemp(prefix='lgcinta')
ENC='run 100\nreset\nrun 20\n'; LOAD='type LOAD\\n\nrun 25\n'                       # Ctrl-Reset para salir de la espera del disco, y LOAD
def nota(ok,t): print(('  bien   ' if ok else '  FALLA  ')+t,flush=True); ok or fallos.append(t); return ok
def sectores(a,b): return [(s//16,s%16) for s in range(560) if a[s*256:s*256+256]!=b[s*256:s*256+256]] if len(a)==len(b) else ['tamano']
def emu(o,*arg): p=subprocess.run([HW,*arg],input=o,capture_output=True,text=True); return p.stdout+p.stderr
def pantalla(s): return [l[1:-1].strip() for l in s.splitlines() if l.startswith('|') and l[1:-1].strip()]
def dura(f): w=wave.open(f); return w.getnframes()/w.getframerate()
def graba(wav,dsk,par='',antes='',ram='emu'):
    """-> (sectores distintos o None si no acaba, salida)"""
    f=tempfile.mktemp('.dsk',dir=T); v=float((re.findall(r'speed=(\S+)',par) or [0])[0]); n=int((dura(wav)/(1+v/100)+25)*50.08)
    s=emu(f'{ENC}disk blank\n{antes}{LOAD}tape {wav} {par}\nuntil FD0C {n}\ntextscreen\ndisk save {f}\n','--ram',ram)
    if 'DONE' not in s or not os.path.exists(f): return None,s
    d=sectores(open(f,'rb').read(),open(dsk,'rb').read()); os.remove(f); return d,s
def entera(wav,dsk):
    d,f=open(dsk,'rb').read(),f'{T}/entera.dsk'; j=Juego(img='--ram',modo='rnd3',emu=HW)   # sin disco en la maquina y la memoria con basura
    j.c('run 100','reset','run 20','disk blank'); assert j.lee()=='ok\n'
    j.c(*LOAD.strip().split('\n'),f'tape {wav}',f'until FD0C {int((dura(wav)+25)*50.08)}'); fin=j.lee().startswith('hit'); j.c('tape pos'); pos=j.lee().split()[1]
    j.c(f'disk save {f}'); r=j.lee().strip(); g=open(f,'rb').read(); mal=sectores(g,d)
    nota(fin and not mal,f'graba un disquete sin formatear (acaba en el segundo {pos} de la cinta): {r}; 560 sectores comparados, distintos: {mal[:5] or "ninguno"}')
    j.c('key 0D','until 0801 1500'); ok=j.lee().startswith('hit'); j.c('until 6000 1500'); ok&=j.lee().startswith('hit')
    nota(ok and memoria(j),'RETURN: arranca del disco recien grabado, con el nucleo exacto en memoria')
    j.entra(2,1); a=j.regs(); j.mando(der=1); j.cuadros(60); b=j.regs(); nota(b['flips']-a['flips']>=60,f'y se juega: {b["flips"]-a["flips"]} fotogramas'); j.cierra(); os.remove(f)
def memoria(j):
    """el programa, tal cual, al saltar a $6000: principal y tarjeta de lenguaje (los dos bancos)"""
    f=tempfile.mktemp(dir=T); j.c(f'dumpmem {f}'); j.regs(); m=open(f,'rb').read(); os.remove(f); B=lambda n:open(f'build/{n}.bin','rb').read()
    return all(m[a:a+len(b)]==b for a,b in ((0x6000,B('main')),(0xD000,B('lcd2')),(0xE000,B('lce')),(0x20000,B('lcd1'))))
def cabecera(wav):
    """segundos que sobran del tono de 770 Hz cuando la ROM ($C5D9) acaba de esperar en cada registro que lee ella"""
    w=wave.open(wav); sr=w.getframerate(); H=cabeceras(w.readframes(40*sr),sr)
    t=[float(x) for x in re.findall(r'cinta ([\d.]+)',emu(ENC+LOAD+f'tape {wav}\n'+'until C5D9 1500\ntape pos\ncyc 9\n'*len(H)))]
    m=[round(b/sr-x,2) for (a,b),x in zip(H,t)]; nota(len(m)==len(H) and min(m)>1,f'sobra tono en las cabeceras que lee la ROM: {m} s')
# (deformacion de la cinta, ordenes de la disquetera, exigida)
CASOS=[('inv=1','',1)]+[(f'speed={v}','',1) for v in (-3,-1.5,1.5,3)]+[(f'vol={v}','',1) for v in (.3,.5,2,4)]+[('gain=2','',1),('noise=.02','',1),('noise=.02 vol=.4','',1),('hum=.1','',1),('ofs=.05','',1),('ofs=-.05','',1),
 ('rs=44100','',1),('rs=44100 inv=1 speed=2','',1),('rs=44100 interp=lin speed=-2','',1),('interp=hold','',1),('lp=12000','',1),('hp=200','',1),('slew=.3','',1),('rs=44100 noise=.02 vol=.5 lp=15000 hum=.05 speed=.5','',1),
 ('','disk rpm 2\n',1),('','disk rpm -2\n',1),('','disk jitter 150\n',1),('noise=.05','',0),('lp=8000','',0),('vol=.15','',0),('speed=5','',0),('speed=-5','',0)]
def margenes(wav,dsk,j):
    with cf.ThreadPoolExecutor(j) as x: S=list(x.map(lambda c:graba(wav,dsk,*c[:2]),CASOS))
    for (p,d,e),(m,s) in zip(CASOS,S):
        t=(p+' '+d.strip()).strip(); ok=m==[]
        if ok or e or m: nota(ok,f'{t}: '+('identico' if ok else f'sectores distintos {m[:5]}' if m else 'no acaba: '+' / '.join(pantalla(s)[-2:])))   # lo grave seria acabar con DONE y datos malos
        else: print(f'  -      {t}: fuera de lo exigido; avisa con ERROR: {"ERROR" in s}',flush=True)
def averias(wav,dsk,j):
    w=wave.open(wav); p,sr=w.getparams(),w.getframerate(); d=w.readframes(w.getnframes()); L=[]
    for n,t in (('corte en el cargador',18),('corte en la segunda tanda',.5*len(d)/sr)):
        f=f'{T}/r{len(L)}.wav'; i=int(t*sr); x=wave.open(f,'wb'); x.setparams(p); x.writeframes(d[:i]+b'\x80'*(sr//10)+d[i+sr//10:]); x.close(); L.append((n,'disk blank\n',f,' ERROR'))
    L+=[('disquete protegido','disk blank\ndisk wp 1\n',wav,'DISK ERROR'),('sin disquete','',wav,'DISK ERROR')]
    def uno(c):
        n,ini,f,q=c; s=emu(f'{ENC}{ini}{LOAD}tape {f}\nseg 240\ntextscreen\n'); t=pantalla(s); return any(q in l for l in t) and not any('DONE' in l for l in t),t[-2:]
    def otra(orden):                                    # tras un fallo: Ctrl-Reset no basta (el cargador se queda en marcha: autoarranque del BASIC); hay que empezar de cero
        f=tempfile.mktemp('.dsk',dir=T); s=emu(f'{ENC}{LOAD}tape {L[0][2]}\nseg 40\ntape stop\n{orden}disk blank\n{LOAD}tape {wav}\nuntil FD0C {int((dura(wav)+25)*50.08)}\ndisk save {f}\n'); return os.path.exists(f) and open(f,'rb').read()==open(dsk,'rb').read()
    with cf.ThreadPoolExecutor(j) as x:
        r=x.map(otra,('power rnd4\n'+ENC,'btn 0 1\nreset\nrun 20\nbtn 0 0\n'+ENC))
        for (n,*_),(a,t) in zip(L,x.map(uno,L)): nota(a,f'{n}: avisa ({" / ".join(t)})')
        for n,ok in zip(('apagar y encender','Manzana abierta + Ctrl + Reset'),r): nota(ok,f'tras un fallo, {n} y repetir: el disquete sale identico')
def limites(wav,dsk,j):
    with cf.ThreadPoolExecutor(j) as x:
        for par,V in (('speed',(-9,-7,-6,-5,-4,4,5,6,7,9)),('vol',(.1,.15,.2,.25,6,10)),('noise',(.03,.05,.08,.12)),('lp',(10000,8000,7000,6000,5000)),('hum',(.2,.4,.8))):
            print(f'  {par}: '+', '.join(f'{v} {"si" if m==[] else "NO" if m is None else "MAL"}' for v,(m,_) in zip(V,x.map(lambda v:graba(wav,dsk,f'{par}={v}'),V))),flush=True)
def main():
    a=sys.argv[1:]; opt=lambda k,d:(a.pop(a.index(k)+1),a.remove(k))[0] if k in a else d
    web=opt('--web','web'); j=int(opt('-j',3)); q=a or ['entera','margenes','averias']; wav,dsk=(os.path.abspath(f'{web}/{n}') for n in ('lemongrind-grabar-disquete.wav','lemongrind.dsk'))
    if 'entera' in q: entera(wav,dsk); cabecera(wav)
    if 'margenes' in q: margenes(wav,dsk,j)
    if 'averias' in q: averias(wav,dsk,j)
    if 'limites' in q: limites(wav,dsk,j)
    subprocess.call(['rm','-rf',T]); print(f'cinta: {len(fallos)} fallos' if fallos else 'cinta: todo bien'); sys.exit(bool(fallos))
if __name__=='__main__': main()
