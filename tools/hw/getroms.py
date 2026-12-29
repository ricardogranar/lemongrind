#!/usr/bin/env python3
# Saca las ROM del Apple IIe Enhanced y del Disk II del Apple2TS instalado y las deja en build/hw/ (fuera de git).
import base64, glob, os, re, sys, zlib
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SAL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'build', 'hw')
CRC = {'apple2e_enh.rom': (0x1d70b193, '342-0304-A + 342-0303-A'), 'disk2_p5a.rom': (0xce7144f6, '341-0027-A (P5A, 16 sectores)')}
js = glob.glob(os.path.join(R, 'emulador', 'assets', 'worker2main-*.js'))
if not js: sys.exit('No encuentro emulador/assets/worker2main-*.js: ejecuta tools/setup.sh')
s = open(js[0], encoding='utf8').read()
rom = re.search(r'case`APPLE2EE`:t=`([A-Za-z0-9+/=\s]+)`', s)
p5a = re.search(r'\[(162,32,160,0,162,3,[0-9,]+)\]', s)
if not rom or not p5a: sys.exit('El formato de Apple2TS ha cambiado: no encuentro las ROM')
dat = {'apple2e_enh.rom': base64.b64decode(re.sub(r'\s', '', rom.group(1))), 'disk2_p5a.rom': bytes(map(int, p5a.group(1).split(',')))}
os.makedirs(SAL, exist_ok=True)
for n, b in dat.items():
    c = zlib.crc32(b); ok = c == CRC[n][0]
    print(f'{n}: {len(b)} bytes, CRC {c:08x} {"= " + CRC[n][1] if ok else "NO COINCIDE con " + CRC[n][1]}')
    if not ok: sys.exit(1)
    open(os.path.join(SAL, n), 'wb').write(b)
