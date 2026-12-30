#!/usr/bin/env python3
"""Prueba de los sitios (tools/niveles). Uso: tools/prueba_nivel.py [sitio...] [-j N]     Sin nada, los seis. Hace falta haber compilado (tools/construye.py).
Mira que esten las cinco chapas, las cinco cosas que se rompen y el gato, bien repartidos; que quepa y no sea caro de mover; y que TODO se pueda coger jugando:
un robot sale rodando por el suelo, sin mejoras, cerca de cada cosa y prueba saltos y grinds al azar (siempre los mismos). Dice cuantos intentos le cuesta."""
import sys,random,importlib; sys.path[:0]=['tools','tools/niveles']
from concurrent.futures import ProcessPoolExecutor
from driver import *
import recursos
from nivel import *
OB=0x1D80+328; TOPE={1:150,2:40,3:600}; NOM={1:'chapa',2:'romper',3:'gato'}
def s8(v): return v-256*(v>127)
class Robot(Juego):
    def __init__(s,p): super().__init__(); s.entra(p,1,1); s.gh=[v-64 for v in s.pk(0x1A00,448)]; s.sl=[s8(v) for v in s.pk(0x1BC0,448)]; [s.po(s.a('mejoras')+i,0) for i in range(4)]
    def pon(s,px,vs):
        w=lambda n,v:(s.po(n,int(v*256)&255),s.po(s.a(n)+1,int(v*256)>>8&255)); s.mando()
        s.po('pxl',px&255); s.po('pxh',px>>8); s.po('pxf',0); w('vsl',vs); w('vxl',vs); w('vyl',0); s.po('st',0); s.po('stt',20)
        for n in ('vert','crch','blq','blt','blg','rotl','roth','fase','man','fak','jbuf','emp','piv','enf','parp','ev','rlp','ibtn','vue','msgp','equi','mult','tcob','obj_hechos','n_chapas','n_rotos'): s.po(n,0)
        s.po('face',0x80 if vs<0 else 0); s.po('pyl',s.gh[px//4]+64); s.po('pyf',0); s.po('cam',max(0,min(216,(px-(192 if vs<0 else 88))//7))); s.po('camf',0); s.po('camv',0)
        for a in ('seg1','seg2'): s.po(a,px&255); s.po(s.a(a)+1,px>>8)
def coge(a):
    p,k,t,x,y=a; g=Robot(p); r=random.Random(k*97+p); dir_ok=OB+k*6; bien=0; n=0; sale=None
    hecho=(lambda:g.pk('obj_hechos')&16) if t==3 else (lambda:g.pk(dir_ok)&128)
    while n<TOPE[t] and bien<3:
        n+=1; d=r.choice((1,-1)); x0=int(x-d*r.randint(40,420)); x0=max(40,min(1740,x0)); c=x0//4
        if abs(g.sl[c])>4 or abs(g.sl[c+1])>4 or g.gh[c]>=140: continue
        g.po(dir_ok,t); g.pon(x0,d*r.uniform(2,5)); m=dict(der=int(d>0),izq=int(d<0)); f=0; quien=f'desde x={x0} hacia la {"derecha" if d>0 else "izquierda"}'
        a=r.randint(0,45)
        while f<120:                                        # rodar, agacharse, saltar; con el salto apretado al caer, engancha el borde que pille
            q=min(a,14); g.mando(**m); g.cuadros(max(1,q)); f+=q; a-=q
            if a<=0: h=r.randint(1,12); g.mando(salto=1,**m); g.cuadros(h); g.mando(**(m if r.random()<.85 else {})); g.cuadros(r.randint(1,6)); f+=h+4; h=r.choice((0,8,16,30)); h and (g.mando(salto=1,**(m if r.random()<.5 else {})),g.cuadros(h)); f+=h; a=r.randint(0,30)
            if hecho(): bien+=1; sale=sale or quien; break
    g.cierra(); return p,k,t,x,y,n,bien,sale
def fijo(nom):
    n=importlib.import_module(nom).crea(); D=n.datos(); mal=[]; di=lambda ok,t:ok or mal.append(t); o={t:[(x,y,d) for q,x,y,d in n.objs if q==t] for t in (1,2,3,4)}
    di(len(o[1])==5,f'{len(o[1])} chapas'); di(len(o[2])==5,f'{len(o[2])} cosas que romper'); di(len(o[3])==1,f'{len(o[3])} gatos'); di(5<=len(o[4])<=9 and len(n.zonas)==len(o[4]),f'{len(o[4])} zonas y {len(n.zonas)} nombres')
    for z in n.zonas: di(len(z)<=26 and all(' '<=c<='}' for c in z),f'nombre de zona: {z}')
    for t in (1,2): X=sorted(x for x,_,_ in o[t]); di(X[-1]-X[0]>900,f'{NOM[t]}: todo junto, {X}')
    for x,y,d in o[2]: di(len({round(n.y(q)) for q in range(x-7*d//2,x+7*d//2,4)})==1,f'romper en x={x}: la base no es llana')
    F=importlib.import_module(nom).FOTO; di(0<=F[0]<=1652 and 0<=F[1]<=64,f'FOTO {F}')
    import construye; c=sum(map(len,construye.trozos(construye.paquete_nivel(n)))); di(c<=6400,f'{c} octetos comprimidos (tope 6400)'); di(len(n.railes)>=8,f'solo {len(n.railes)} railes')
    return mal,f'{len(n.railes)} railes, {len(set(D["cid"]))} columnas distintas, {c} octetos en el disco',[(k,t,x,y) for k,(t,x,y,_) in enumerate(n.objs) if t<4]
def main():
    a=sys.argv[1:]; j=3
    if '-j' in a: i=a.index('-j'); j=int(a[i+1]); del a[i:i+2]
    P=recursos.PARQUES; Q=[P.index(q) for q in a] or list(range(6)); T=[]; mal=0
    for p in Q:
        m,t,O=fijo(P[p]); print(f'{P[p]}: {t}'); [print('  FALLA ',x) for x in m]; mal+=len(m); T+=[(p,*o) for o in O]
    with ProcessPoolExecutor(j) as ex:
        for p,k,t,x,y,n,b,s in ex.map(coge,T): mal+=not b; print(f'  {"bien  " if b else "FALLA "} {P[p]:10s} {NOM[t]:6s} en ({x},{y}): {b} de {n} intentos'+(f'; {s}' if s else ''),flush=True)
    print(f'niveles: {mal} fallos' if mal else 'niveles: todo bien'); sys.exit(bool(mal))
if __name__=='__main__': main()
