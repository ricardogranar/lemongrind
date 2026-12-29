#!/usr/bin/env python3
"""Verifica el nucleo 65C02 (y el de tools/emu.c) con SingleStepTests/65x02 (wdc65c02) y el test funcional de Klaus Dormann.
Descarga ~170 MB a /tmp/hw-sst la primera vez (los primeros 700 KB de cada opcode, unos 1800 casos). Uso: cputest.py"""
import concurrent.futures as cf, json, os, struct, subprocess
D = os.path.dirname(os.path.abspath(__file__)); W = '/tmp/hw-sst'; os.makedirs(W, exist_ok=True); K = ('pc', 's', 'a', 'x', 'y', 'p')
SST = 'https://raw.githubusercontent.com/SingleStepTests/65x02/main/wdc65c02/v1/%02x.json'
DOR = 'https://raw.githubusercontent.com/Klaus2m5/6502_65C02_functional_tests/master/bin_files/6502_functional_test.bin'
def baja(u, f, *r):
    if not os.path.exists(f): subprocess.run(['curl', '-sfL', '-m', '120', *r, '-o', f, u], check=True)
def casos(op):
    if op in (0xCB, 0xDB): return []                        # WAI y STP no tienen pruebas
    f = f'{W}/{op:02x}.json'; baja(SST % op, f, '-r', '0-700000'); s = open(f).read()
    try: return json.loads(s)
    except ValueError: return json.loads(s[:s.index('}', max(s.rfind(x) for x in (']] },\n', ']]},\n', ']] }, {', ']]}, {'))) + 1] + ']')
def empaqueta(op, t):
    a, b, c = t['initial'], t['final'], t['cycles']; w = [op, *(a[k] for k in K), len(a['ram'])] + sum(a['ram'], []) + [b[k] for k in K] + [len(b['ram'])] + sum(b['ram'], []) + [len(c)]
    for x, v, r in c: w += [x, v | (256 if r == 'write' else 0)]
    es = any(0xC000 <= x < 0xD000 for x, *_ in a['ram'] + b['ram'] + c); return struct.pack(f'<{len(w)}H', *w), es
if __name__ == '__main__':
    with cf.ThreadPoolExecutor(6) as ex: T = list(ex.map(casos, range(256)))
    todo, sin_es = [], []                                   # emu.c tiene la E/S en $C000-$CFFF: esos casos se saltan
    for op, l in enumerate(T):
        for t in l: d, es = empaqueta(op, t); todo.append(d); es or sin_es.append(d)
    for nombre, datos, *op in (('cpu65c02.h', todo), ('tools/emu.c', sin_es, '-DEMU')):
        print(end='', flush=True); subprocess.run(['clang', '-O2', '-w', *op, '-o', f'{W}/cputest', f'{D}/cputest.c'], check=True)
        r = subprocess.run([f'{W}/cputest'], input=b''.join(datos), capture_output=True).stdout.decode().splitlines(); print(f'== {nombre}: {r[-1]}')
        mal = [l for l in r[:-1] if 'ilegal' not in l and any(f' {k}=0' not in l for k in ('regs', 'flags', 'mem', 'ciclos'))]
        print('   opcodes documentados con registros, flags, memoria o ciclos mal:', '\n     '.join([''] + mal) if mal else 'ninguno')
        print('   tratados como error (Rockwell/WDC, NOP sin documentar' + (', BRK' if op else '') + '):', ' '.join(l[:2] for l in r[:-1] if 'ilegal' in l))
        if not op: print('   solo difiere la direccion de una lectura fantasma (ver README):', ' '.join(l[:2] for l in r[:-1] if ' bus=0' not in l and 'ilegal' not in l))
        if not op: baja(DOR, f'{W}/dormann.bin'); print(end='   ', flush=True); subprocess.run([f'{W}/cputest', f'{W}/dormann.bin', '400', '3469'])
