#!/usr/bin/env python3
"""Construye LEMONGRIND: recursos -> comprime -> ensambla -> build/lemongrind.po
Uso: tools/construye.py   (el Python con numpy y pillow: /tmp/a2venv/bin/python)"""
import os,sys,subprocess,hashlib,importlib
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); os.chdir(R); sys.path[:0]=['tools','tools/niveles']
BL=512; LBUF=8192
def sh(*a): subprocess.run(a,check=True)
def ens(*a):
    r=subprocess.run(a,capture_output=True,text=True)
    if r.returncode: sys.exit('\n'.join([l for l in r.stderr.splitlines() if 'Note:' not in l][:25]))
def aprieta(d):
    os.makedirs('build/lz',exist_ok=True); f='build/lz/'+hashlib.sha1(d).hexdigest()[:20]
    if not os.path.exists(f):
        open(f+'.e','wb').write(d); sh('build/tools/apreta',f+'.e',f+'.s'); os.remove(f+'.e'); os.rename(f+'.s',f)
    return open(f,'rb').read()
def registro(banco,dst,d): return bytes([banco,dst&255,dst>>8])+aprieta(bytes(d))
def trozos(regs):
    """[(banco,destino,datos)] -> trozos comprimidos de como mucho 8 KB, cada uno con sus registros y $FF al final"""
    T=[]; act=b''
    def mete(b,a,d):
        nonlocal act
        z=registro(b,a,d)
        if len(act)+len(z)+1<=LBUF: act+=z
        elif len(z)+1<=LBUF: T.append(act+b'\xff'); act=z
        else: k=len(d)//2&~255; mete(b,a,d[:k]); mete(b,a+k,d[k:])
    for r in regs: mete(*r)
    T.append(act+b'\xff'); return T
def paquete_nivel(n):
    D=n.datos(); o=n.tabla_objetos()
    print(f"  {n.nombre}: {D['unicas']} columnas distintas, limite {D['lim']}, railes {o[0]}, objetos {o[1]}")
    return [(1,0x2000,D['mundo']),(1,0x0800,D['fondo']),(1,0xB000,D['top']+D['bot']+D['cid']),(0,0x1A00,D['suelo']+D['pend']+o)]
def main():
    for t,s,x in (('build/emu','tools/emu.c',()),('build/tools/apreta','tools/apreta.c',()),('build/hw/emuhw','tools/hw/emuhw.c',('-lm',))):
        if not os.path.exists(t) or os.path.getmtime(t)<os.path.getmtime(s): os.makedirs(os.path.dirname(t),exist_ok=True); sh('clang','-O2','-w','-o',t,s,*x)
    MC='build/menuc.bin'; antes=open(MC,'rb').read() if os.path.exists(MC) else b''
    import recursos
    PAQ=recursos.paquetes()                       # [(nombre,[(banco,destino,datos)])]
    recursos.incluidos()                          # escribe los .inc que ensambla el juego
    Z=[(n,trozos(r)) for n,r in PAQ]
    NNUC=4; ini=(1+NNUC+4)*8; b=ini; cl=[]; npk=[]; dat=bytearray()
    for n,T in Z:
        npk.append((len(cl),len(T)))
        for t in T: k=-(-len(t)//BL); cl.append((b,k)); b+=k; dat+=t.ljust(k*BL,b'\0')
    assert b<=280,f'el disco no da para tanto: {b} bloques de 280'
    with open('build/dir.inc','w') as f:
        for i,(n,T) in enumerate(Z): f.write(f'P_{n}={i}\n')
        f.write('.segment "DATA"\n')
        for l,v in (('pkg_0',[a for a,_ in npk]),('pkg_n',[c for _,c in npk]),('chk_l',[a&255 for a,_ in cl]),('chk_h',[a>>8 for a,_ in cl]),('chk_n',[k for _,k in cl])): f.write(f'{l}: .byte '+','.join(map(str,v))+'\n')
    open('build/nblk.inc','w').write(f'NNUC={NNUC}\n')
    ens('ca65','-g','-I','build','-I','src','-o','build/main.o','src/main.s','-l','build/main.lst')
    r=subprocess.run(['ld65','-C','src/game.cfg','-Ln','build/main.lbl','-m','build/main.map','-o','build/nada','build/main.o'],capture_output=True,text=True)
    if r.returncode: sys.exit(r.stderr)
    if open(MC,'rb').read()!=antes: return main()   # el codigo de los menus viaja en un paquete: otra vuelta con el nuevo
    sh('ca65','-I','build','-I','src','-o','build/boot.o','src/boot.s'); sh('ld65','-C','src/boot.cfg','-o','build/boot.bin','build/boot.o')
    B=lambda n:open(f'build/{n}.bin','rb').read()
    boot=B('boot'); po=bytearray(143360); po[:512]=boot[:512]; po[2048:2560]=boot[256:512]+boot[768:1024]     # sectores fisicos 1 y 3 = bloque 4
    q=B('main').ljust(NNUC*4096,b'\0')+B('lcd2')+(B('lce')+B('vec'))+B('lcd1'); assert len(q)==(NNUC+4)*4096,len(q); po[4096:4096+len(q)]=q
    po[ini*512:ini*512+len(dat)]=dat; open('build/lemongrind.po','wb').write(po)
    import re
    S={m[1]:(int(m[2],16),int(m[4],16)) for m in re.finditer(r'^(\w+)\s+([0-9A-F]{6})\s+([0-9A-F]{6})\s+([0-9A-F]{6})\s+\w+$',open('build/main.map').read(),re.M)}
    print('  memoria:',', '.join(f'{k} {v[1]}' for k,v in S.items()),f'| MAIN de 14336, LC+LCBSS de 8186, LCD1 de 4096')
    print('  disco:',', '.join(f'{n} {sum(map(len,T))}' for n,T in Z),f'| {b} bloques de 280')
if __name__=='__main__': main()
