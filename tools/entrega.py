#!/usr/bin/env python3
"""Todo lo que se reparte, con una sola orden: tools/entrega.py [--rapido]      (minuto y medio; con --rapido, 20 segundos)
Construye el juego y hace en build/entrega/ los dos discos, el audio que graba el disquete, las capturas del README y la pagina que lo manda al Apple. Lo prueba todo en el
emulador fiel y, SOLO si pasa, lo copia a web/. --rapido se salta la tanda larga de margenes del audio: para la entrega de verdad, sin el."""
import hashlib,os,shutil,subprocess,sys,time
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); os.chdir(R); sys.path[:0]=['tools','tools/cinta']
try: import numpy,PIL
except ImportError:
    V='/tmp/a2venv/bin/python'
    if not os.path.exists(V) or os.path.realpath(sys.prefix)==os.path.realpath('/tmp/a2venv'): sys.exit('Falta el Python con numpy y pillow: ejecuta tools/setup.sh')
    os.execv(V,[V,*sys.argv])
SAL='build/entrega'; PISTA=4096
DOS=[0,7,14,6,13,5,12,4,11,3,10,2,9,1,8,15]                    # sector fisico -> sector DOS 3.3
def dsk(po):
    """la misma imagen en orden DOS: es el que esperan casi todos los emuladores y c2t"""
    o=bytearray(len(po))
    for t in range(0,len(po),PISTA):
        for f in range(16): b=((f>>2)+4*(f&1))*512+((f>>1)&1)*256; o[t+DOS[f]*256:t+DOS[f]*256+256]=po[t+b:t+b+256]
    assert sorted(o[k:k+256] for k in range(0,len(o),256))==sorted(po[k:k+256] for k in range(0,len(po),256)); return bytes(o)
def capturas():
    """la portada y, en tres parques, el instante mas alto de un truco"""
    from PIL import Image
    from driver import Juego
    F=f'{SAL}/x.ppm'; pon=lambda n:Image.open(F).save(f'{SAL}/captura-{n}.png',optimize=True)
    j=Juego(); j.hasta('portmus'); j.foto(F); pon('portada'); j.cierra()
    for n,p,q in (('mollabao',0,2),('lerez',3,0),('peregrina',5,1)):
        j=Juego(); j.entra(p,q); mejor=-999
        for k in range(130):
            c=k%26; j.mando(der=1,salto=int(c<9),truco=int(11<=c<17),arr=int(c>=10 and k%52>26)); j.cuadros(1); a=j.pk('yg')-j.pk('pyl')
            if k>12 and j.pk('st')==1 and j.pk('fase') in (2,3) and mejor<a<90: mejor=a; j.foto(F)
        if mejor==-999: j.foto(F)
        pon(n); j.cierra()
    os.remove(F)
def main():
    t0=time.time(); rap='--rapido' in sys.argv; paso=lambda t:print(f'\n== {t}  ({time.time()-t0:.0f} s)',flush=True)
    def corre(*a):
        if subprocess.run([sys.executable,*a]).returncode: sys.exit(f'\nNo se ha tocado web/: ha fallado {" ".join(a)}')
    paso('Construir'); corre('tools/construye.py')
    shutil.rmtree(SAL,ignore_errors=True); os.makedirs(SAL); po=open('build/lemongrind.po','rb').read(); assert len(po)==143360
    paso('Discos, audio y capturas'); d=dsk(po); open(f'{SAL}/lemongrind.po','wb').write(po); open(f'{SAL}/lemongrind.dsk','wb').write(d)
    from genera import genera
    s=genera(f'{SAL}/lemongrind.dsk',f'{SAL}/lemongrind-grabar-disquete.wav'); print(f'  audio de {int(s)//60} min {int(s)%60} s'); capturas()
    from pagina import pagina
    print(f'  pagina con {len(pagina(SAL))} pantallas del Apple')
    paso('Arranque por disquete y por bloques'); corre('tools/prueba_arranque.py','--web',SAL)
    paso('Audio: grabar el disquete y arrancar de el'); corre('tools/cinta/prueba.py','entera','averias',*([] if rap else ['margenes']),'--web',SAL)
    os.makedirs('web',exist_ok=True)
    paso('Listo, en web/')
    for f in sorted(os.listdir(SAL)): b=open(f'{SAL}/{f}','rb').read(); shutil.copyfile(f'{SAL}/{f}',f'web/{f}'); print(f'  {f:28s} {len(b):>9} octetos  sha1 {hashlib.sha1(b).hexdigest()[:12]}')
    if rap: print('  Ojo: con --rapido no se han probado los margenes del audio.')
if __name__=='__main__': main()
