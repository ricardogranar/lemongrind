#!/usr/bin/env python3
"""Del disco al audio que lo graba por la entrada de cassette: genera.py disco.dsk salida.wav
1. c2t -8 (build/tools/c2t, de tools/setup.sh): un cargador en BASIC que formatea el disquete y lo escribe en cinco tandas de siete pistas,
   a 8000 bps. Vale con las dos polaridades de audio.
2. tools/hw/alargar.py: 2 s mas en cada tono de 770 Hz, el que espera la ROM antes de cada registro.
3. ESPERA segundos mas en cada tono de 2 kHz, el que suena mientras el Apple formatea o graba. c2t deja solo unos 2,3 s de sobra, y una
   disquetera cansada que repita alguna vuelta los gastaria. Tambien se alarga lo que queda tras la ultima tanda.
4. VOL: c2t deja la onda al 73 %; al 95 % sobra mas señal si el ordenador suena flojo."""
import os,subprocess,sys,tempfile,wave
import numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); C2T=f'{R}/build/tools/c2t'; ESPERA=4; VOL=1.3
def esperas(d,sr):
    """tramos de tono de 2 kHz de mas de 2 s: [(primera muestra, ultima)]"""
    s=d>=128; k=np.nonzero(s[1:]!=s[:-1])[0]+1; ok=abs(np.diff(k)-sr/4000)<=1; r=[]; i=0
    while i<len(ok):
        if not ok[i]: i+=1; continue
        j=i
        while j<len(ok) and ok[j]: j+=1
        if j-i>8000: r.append((int(k[i]),int(k[j])))
        i=j
    return r
def genera(dsk,sal,espera=ESPERA):
    if not os.path.exists(C2T): sys.exit('Falta build/tools/c2t: ejecuta tools/setup.sh')
    with tempfile.TemporaryDirectory() as T:
        subprocess.run([C2T,'-8',os.path.abspath(dsk),f'{T}/a.wav'],check=True,capture_output=True)
        subprocess.run([sys.executable,f'{R}/tools/hw/alargar.py',f'{T}/a.wav',f'{T}/b.wav','2'],check=True,capture_output=True)
        w=wave.open(f'{T}/b.wav'); p=w.getparams(); d=np.frombuffer(w.readframes(w.getnframes()),np.uint8)
    sr=p.framerate; E=esperas(d,sr); assert (p.nchannels,p.sampwidth,sr)==(1,1,48000) and len(E)==5,f'c2t ha cambiado: {p}, {len(E)} esperas'
    o=[]; u=0; c=sr//2000
    for a,b in E:                                       # ciclos enteros en mitad del tono: ni la fase ni la polaridad cambian
        m=(a+b)//2; m+=int(np.argmax((d[m:m+2*c]>=128)&(d[m-1:m+2*c-1]<128))); assert (d[m:m+c]==d[m+c:m+2*c]).all()
        o+=[d[u:m],np.tile(d[m:m+c],round(espera*sr/c))]; u=m
    y=np.concatenate(o+[d[u:]]).astype(float)-128; assert abs(y).max()*VOL<127; y=np.round(y*VOL+128).astype(np.uint8).tobytes(); x=wave.open(sal,'wb'); x.setparams(p); x.writeframes(y); x.close(); return len(y)/sr
if __name__=='__main__': print(f'{sys.argv[2]}: {genera(*sys.argv[1:3]):.0f} s')
