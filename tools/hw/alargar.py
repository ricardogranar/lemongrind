#!/usr/bin/env python3
"""Alarga los tonos de 770 Hz de un WAV de c2t: alargar.py entrada.wav salida.wav [segundos=2]
La ROM espera 3,55 o 3,78 s de tono (depende del acarreo con que entra en HEADR) y c2t solo da 4,0 s, de los que
el RUN del BASIC y el texto LOADING... gastan parte: al WAV 'seguro' le quedan 76 ms de margen en el tercer registro.
Inserta ciclos enteros en mitad de cada cabecera, asi que no cambia la fase ni la polaridad de los datos."""
import sys, wave
from math import gcd
def cabeceras(d, sr, paso=1, cero=128):  # tramos de tono de 770 Hz de mas de 1 s, en muestras
    r = []; p = ini = n = 0
    for i in range(1, len(d)):
        if (d[i] >= cero) != (d[i - 1] >= cero):
            if 540e-6 < (i - p) / sr < 800e-6: ini = ini if n else p; n += 1
            else:
                if n > 1540: r.append((ini, p))
                n = 0
            p = i
    return r
if __name__ == '__main__':
    e, s = sys.argv[1:3]; seg = float(sys.argv[3]) if len(sys.argv) > 3 else 2
    w = wave.open(e); pr = w.getparams(); d = w.readframes(w.getnframes())
    assert pr.nchannels == 1 and pr.sampwidth == 1, 'espero el WAV de c2t: 8 bits mono'
    sr = pr.framerate; bloque = sr * 1 // gcd(sr, 770)  # numero entero de muestras que contiene ciclos enteros de 770 Hz
    n = max(1, round(seg * sr / bloque)); o = b''; ult = 0; H = cabeceras(d, sr)
    for a, b in H: m = (a + b - bloque) // 2; o += d[ult:m] + d[m:m + bloque] * n; ult = m
    o += d[ult:]; x = wave.open(s, 'wb'); x.setparams(pr); x.writeframes(o); x.close()
    print(f'{len(H)} cabeceras alargadas {n * bloque / sr:.2f} s cada una; el WAV pasa de {len(d) / sr:.1f} a {len(o) / sr:.1f} s')
