"""Ciclos por fotograma (de `bucle` a `flip`) en los seis parques a la vez, ida y vuelta. Presupuesto: 40560 (2 campos PAL).
Uso: tools/mide.py [parques...] [-p: con la patrulla] ; deja capturas en build/t/mide_<parque>_<n>.ppm"""
import sys; sys.path.insert(0,'tools')
from concurrent.futures import ProcessPoolExecutor
from driver import *
from recursos import PARQUES as N
p_='-p' in sys.argv
def parque(p,n=600):
    g=Juego().entra(p,quien=p%4); T=[]; der=1; X=[]; quieto=0
    for i in range(n):
        if i%300==150 and p_: g.po('po_e',0)                    # con la patrulla detras la mitad del tiempo
        x=g.w('pxl'); X.append(x)
        if x>1700: der=0
        elif x<90: der=1
        quieto=quieto+1 if len(X)>40 and abs(x-X[-40])<20 else 0
        f=i%31; g.mando(der=int(der),izq=int(not der),salto=int(f<8 or 14<f<30),truco=int(f in (11,12)))
        g.hasta('bucle',60); a=g.regs()['cyc']; g.hasta('flip',60); T.append((g.regs()['cyc']-a,i,x,g.pk('st')))
        if i%100==55: g.foto(f'build/t/mide_{N[p]}_{i//100}.ppm')
    g.cierra(); c=sorted(t[0] for t in T); peor=sorted(T,reverse=True)[:3]
    return f'{N[p]:10s} media {sum(c)//n} p95 {c[int(n*.95)]} max {c[-1]}; tarde {sum(v>40560 for v in c)}/{n}; x {min(X)}-{max(X)}; racha parado {quieto}; peores {peor}'
if __name__=='__main__':
    P=[N.index(a) for a in sys.argv[1:] if a!='-p'] or list(range(6))
    with ProcessPoolExecutor(min(6,os.cpu_count() or 2)) as ex:
        for l in ex.map(parque,P): print(l,flush=True)
