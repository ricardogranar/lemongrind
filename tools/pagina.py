#!/usr/bin/env python3
"""La pagina que manda el juego al Apple por el cable: pagina.py [carpeta]   -> carpeta/index.html (por defecto, web). La llama tools/entrega.py
Graba un disquete en el emulador fiel con el audio de esa carpeta y apunta que pone la pantalla del Apple en cada momento, para ensenarlo al lado del boton."""
import json,os,re,subprocess,sys,wave
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
def pantallas(wav,paso=6):
    """[[segundo, filas]] cada vez que cambia, mirando cada `paso` campos de television (20 ms)"""
    w=wave.open(wav); d=w.getnframes()/w.getframerate()
    o=f'run 100\nreset\nrun 20\ndisk blank\ntype LOAD\\n\nrun 25\ntape {os.path.abspath(wav)}\n'+f'textscreen\ntape pos\nrun {paso}\n'*int((d+12)*50/paso)
    s=subprocess.run([f'{R}/build/hw/emuhw','--ram','rnd3'],input=o,capture_output=True,text=True,timeout=120).stdout; r=[]; ant=None; L=[]; k=0
    for l in s.split('\n'):
        if l.startswith('+--'): L=[]
        elif l.startswith('|'): L.append(l[1:].rstrip('|').rstrip())
        elif l.startswith('cinta'):
            while L and not L[-1]: L.pop()
            if L and L!=ant: r.append([round(k*paso*.02*50/50.08,1),L]); ant=L          # el reloj es el del emulador: sigue contando cuando se acaba la cinta
            k+=1
    u=[p[1][-1] for p in r]; assert r[0][1]==[*r[0][1][:-1],']LOAD'] and u[-1].startswith('DONE') and sum(x=='WRITING DATA' for x in u)==5 and not any('ERR' in x for x in u),u
    return r,d
def pagina(web):
    p,d=pantallas(f'{web}/lemongrind-grabar-disquete.wav'); t=int(d+.5); q=json.dumps(p,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    s=open(f'{R}/tools/pagina.html').read()
    for k,v in (('@DURA@',f'{t//60} minutos y {t%60} segundos'),('@PANTALLAS@',q)): assert s.count(k)==1,k; s=s.replace(k,v)
    open(f'{web}/index.html','w').write(s); return p
if __name__=='__main__':
    p=pagina(sys.argv[1] if len(sys.argv)>1 else f'{R}/web'); print(f'  index.html: {len(p)} pantallas, acaba a los {p[-1][0]} s')
