"""Maneja el emulador (tools/emu.c, o el fiel con EMU=build/hw/emuhw) desde Python."""
import os,re,subprocess
CPS=1015625
class Juego:
    def __init__(s,modo='block',img='build/lemongrind.po',emu=None,args=()):
        s.L={n:int(a,16) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open('build/main.lbl').read())}
        for f in ('src/zp.inc','src/skater.s','src/sprite.s','src/render.s'): s.L.update({n:int(a,16) for n,a in re.findall(r'^(\w+)=\$([0-9A-Fa-f]+)\s*(?:;.*)?$',open(f).read(),re.M)})
        s.p=subprocess.Popen([emu or os.environ.get('EMU','build/emu'),img,modo,*args],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    def c(s,*a):
        for x in a: s.p.stdin.write(x+'\n')
        s.p.stdin.flush()
    def lee(s):
        l=s.p.stdout.readline()
        if not l or 'BRK' in l or 'ILEGAL' in l or 'DISK' in l or 'BLK' in l: raise RuntimeError('emulador: '+l+s.p.stdout.readline()+s.p.stdout.readline())
        return l
    def a(s,n): return s.L[n] if isinstance(n,str) else n
    def pk(s,n,k=1): s.c(f'peek {s.a(n):x} {k}'); v=[int(x,16) for x in s.lee().split()]; return v[0] if k==1 else v
    def po(s,n,v): s.c(f'poke {s.a(n):x} {v&255:x}')
    def w(s,n): v=s.pk(n,2); return v[0]+256*v[1]
    def sw(s,n): v=s.w(n); return v-65536*(v>32767)
    def regs(s):
        s.c('regs'); d=dict(re.findall(r'(\w+)=(\w+)',s.lee()))
        if d['dead']!='0': raise RuntimeError('maquina parada en '+d['PC'])
        return dict(cyc=int(d['cyc']),flips=int(d['flips']),pc=int(d['PC'],16),s=int(d['S'],16))
    def campos(s,k): s.c(f'run {k}')                 # campos de TV (20 ms)
    def cuadros(s,k): s.c(f'flips {k} {k*12+60}')    # fotogramas del juego
    def mando(s,izq=0,der=0,arr=0,aba=0,salto=0,truco=0):   # palanca y botones
        s.c(f'joy {0 if izq else 255 if der else 127} {0 if arr else 255 if aba else 127}',f'btn 0 {salto}',f'btn 1 {truco}')
    def tecla(s,k,n=2): s.c(f'hold {ord(k) if isinstance(k,str) else k:x}'); s.campos(n*2); s.c('hold 0'); s.campos(2)
    def hasta(s,n,campos=3000):
        s.c(f'until {s.a(n):x} {campos}'); r=s.lee(); assert r.startswith('hit'),f'no llega a {n}: {r}'
    def entra(s,parque=0,quien=0,modo=0,quieto=False):
        """Pasa portada y menus con el teclado y, al cargar, fija parque, patinador y modo. Acaba en `bucle`, tras la cuenta atras (salvo quieto)."""
        s.hasta('portmus',3000); s.campos(20)
        for _ in range(40):
            hit=0
            for o,k in (('hold 20',8),('hold 0',90)):      # la carga puede empezar con la tecla aun apretada
                s.c(o,f"until {s.a('carga'):x} {k}"); hit=s.lee().startswith('hit')
                if hit: break
            if hit: s.c('hold 0'); break
        else: raise RuntimeError('los menus no llegan a cargar')
        for n,v in (('quien',quien),('parque',parque),('modo',modo)): s.po(n,v)
        s.hasta('bucle',3000)
        if not quieto: s.hasta('skater',3000); s.hasta('bucle',60)
        return s
    def foto(s,f): s.c(f'shot {f}'); s.regs()
    def fps(s,k=50): a=s.regs(); s.cuadros(k); b=s.regs(); return (b['flips']-a['flips'])*CPS/(b['cyc']-a['cyc'])
    def cierra(s): s.p.kill()
def mosaico(fs,out,cols=2,rec=None):
    from PIL import Image
    ims=[Image.open(f) for f in fs]; W,H=ims[0].size; r=-(-len(ims)//cols); o=Image.new('RGB',(cols*(W+8),r*(H+8)),(90,60,60))
    for i,m in enumerate(ims): o.paste(m,((i%cols)*(W+8),(i//cols)*(H+8)))
    o.save(out)
