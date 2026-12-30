#!/usr/bin/env python3
"""Arranca web/lemongrind.dsk y web/lemongrind.po en el emulador fiel (tools/hw, ROM real) por disquete y por dispositivo de bloques (la A2Pico), con la memoria
inicial de varias maneras: al encender, un Apple trae cualquier cosa. Uso: tools/prueba_arranque.py [--web DIR] [-j N]
En cada caso: el nucleo llega exacto a memoria, la portada es la misma, se pasan los menus, se juega un rato con el mando moviendose, y
la imagen del juego coincide punto por punto con la de los otros casos del mismo modo (si no, algo cuenta con lo que habia en la memoria). Se igualan a mano el contador
de fotogramas y el azar, que `main.s` no pone a cero: segun la RAM cambian parpadeos y tropiezos, nada mas."""
import concurrent.futures as cf,os,subprocess,sys,tempfile
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); os.chdir(R); sys.path[:0]=['tools','tools/cinta']
from driver import Juego
from prueba import memoria,nota,fallos,HW
RAM=['emu','00','ff','dram','rnd1','rnd2','rnd3','rnd4']      # emu: patron de tools/emu.c; dram: el tipico de las 4164; rndN: al azar
T=tempfile.mkdtemp(prefix='lgarr')
def foto(j,k):
    f=f'{T}/{id(j)}{k}.ppm'; j.foto(f); b=open(f,'rb').read(); os.remove(f); return b
def uno(c):
    img,modo,ram,parque,extra=c
    try:
        j=Juego(modo,img,HW,('--ram',ram))
        if extra: j.c(*extra)
        j.c('until 6000 1500')
        if not j.lee().startswith('hit'): return False,'no llega al programa',None
        t=j.regs()['cyc']/1015625; ok=memoria(j); j.hasta('mus_portada',3000); por=foto(j,0); [j.po(j.a(n)+k,1) for n,k in (('frame',0),('rnd',0),('rnd',1))]; j.entra(parque,parque&3)
        for k in range(4):                                     # cuatro saltos con truco, hacia los dos lados
            j.mando(der=k<3,izq=k==3,salto=1); j.cuadros(8); j.mando(der=k<3,izq=k==3); j.cuadros(3); j.mando(arr=k&1,truco=1); j.cuadros(2); j.mando(); j.cuadros(20)
        r=j.regs(); fin=foto(j,1)
        if ram=='rnd1' and parque==0:                          # Ctrl-Reset a media partida: vuelve a arrancar
            j.c('reset','until 6000 1500'); ok&=j.lee().startswith('hit') and memoria(j)
        j.cierra(); return ok,f'programa en {t:.1f} s, {r["flips"]} fotogramas',(por,fin)
    except (RuntimeError,AssertionError) as e: return False,str(e)[:150],None
def main():
    a=sys.argv[1:]; opt=lambda k,d:(a.pop(a.index(k)+1),a.remove(k))[0] if k in a else d
    web=opt('--web','web'); n=int(opt('-j',3)); po,dsk=f'{web}/lemongrind.po',f'{web}/lemongrind.dsk'
    nota(open(po,'rb').read()==open('build/lemongrind.po','rb').read(),'web/lemongrind.po es el juego recien construido')
    C=[(i,m,r,0,()) for i,m in ((dsk,'floppy'),(po,'floppy'),(po,'block')) for r in RAM]
    P=[(dsk,'floppy','rnd5',p,()) for p in range(1,6)]+[(po,'block','rnd6',p,()) for p in range(1,6)]+[(dsk,'floppy','rnd7',0,(x,)) for x in ('disk rpm 2','disk rpm -2','disk jitter 150')]
    with cf.ThreadPoolExecutor(n) as x: S=list(x.map(uno,C+P))
    ref={}
    for (i,m,r,p,e),(ok,t,f) in zip(C+P,S):
        g=ref.setdefault((m,p) if not e else e,f) if f else None; igual=f is not None and f==g
        nota(ok and igual,f'{os.path.basename(i)} por {"disquete" if m=="floppy" else "bloques"}, RAM {r}'+(f', parque {p+1}' if p else '')+(f', {e[0]}' if e else '')+f': {t}'+('' if igual or not f else '; IMAGEN DISTINTA: '+('portada ' if f[0]!=g[0] else '')+('partida' if f[1]!=g[1] else '')))
    nota(len({f[0] for _,_,f in S if f})==1,'la portada es la misma en todos los casos')
    subprocess.call(['rm','-rf',T]); print(f'arranque: {len(fallos)} fallos' if fallos else 'arranque: todo bien'); sys.exit(bool(fallos))
if __name__=='__main__': main()
