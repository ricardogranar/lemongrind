#!/usr/bin/env python3
"""Recorre el juego de punta a punta como lo haria un jugador, unas veces solo con la palanca y otras solo con el teclado, en el emulador fiel (ROM real).
Uso: tools/prueba_interfaz.py [prueba...] [-j N]     Sin nada, todas; los nombres son los de las funciones de mas abajo (flujo, resumen, pausa...)
Lo que mira se lee de la pantalla (letra a letra, con la fuente del juego) o de las variables; nada depende de donde caiga cada rutina.
Los textos de las fichas y de los sitios se comparan con los de tools/textos.py, en su columna y su fila."""
import concurrent.futures as cf,os,random,re,sys,traceback
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); os.chdir(R); sys.path[:0]=['tools']
from driver import *
import textos
HW='build/hw/emuhw'; MODO,CLAVE,PATIN,RIVAL,PARQUE,JUGAR,MANDOS=range(7); INI,NFU=0x18,0x7E-0x18
CORTO=('ODÍN','IAGO','G.RICH','TONY JAUKS'); NP=len(CORTO); FUERTE=(2,1,0,3); CASA=['DE LEMONGLADE']*3+['   EL FICHAJE']     # nombre del pique, en que es fuerte y cabecera de su ficha
assert NP==len(textos.FICHA)==textos.NPAT
DIR=dict(i=0x08,d=0x15,a=0x0B,b=0x0A)
def lee(t): return ''.join(textos.TILDES.get(c,c) for c in t).replace('O','0')     # un texto, como lo devuelve lee_en
class G(Juego):
    """un jugador: con palanca (tec=0) o con teclado (tec=1). da(d) = una direccion ('i','d','a','b'); si() = SALTO; no() = TRUCO"""
    def __init__(s,tec=0,disp='block',ram='ff'):
        super().__init__(disp,emu=HW,args=('--ram',ram)); s.tec=tec; s.c('joy 5000 5000') if tec else s.mando()
        s.hasta('entrada',3000); f=s.pk('fuente',8*NFU); s.letra={}
        for k in range(NFU-1,-1,-1): v=tuple(f[r*NFU+k] for r in range(8)); s.letra[v]=s.letra[v[1:]]='0' if INI+k==79 else chr(INI+k)     # la O y el 0 son iguales: se leen siempre como 0
    def portada(s): s.hasta('portmus',4000); s.campos(20); s.si(); return s.estado(MODO)
    def t(s): return s.regs()['cyc']/CPS
    def pulsa(s,o,n,m): s.c(*o); s.campos(n); s.c('hold 0') if s.tec else s.mando(); s.campos(m)
    def da(s,d,n=4,m=14): s.pulsa([f'hold {DIR[d]:x}'] if s.tec else [f'joy {dict(i=0,d=255).get(d,127)} {dict(a=0,b=255).get(d,127)}'],n,m)
    def si(s,n=4,m=14): s.pulsa(['hold 20'] if s.tec else ['btn 0 1'],n,m)
    def no(s,n=4,m=14): s.pulsa(['hold 58'] if s.tec else ['btn 1 1'],n,m)
    def esc(s,n=4,m=14): s.c('hold 1b'); s.campos(n); s.c('hold 0'); s.campos(m)
    def ve(s,n,campos=1500): s.c(f'until {s.a(n):x} {campos}'); return s.lee().startswith('hit')
    def estado(s,e,campos=1500):
        """espera a que la pantalla e del menu este puesta y escuchando"""
        for _ in range(campos//10):
            if s.pk('estado')==e and s.pk('m_menu'): s.ve('tic',400); s.campos(3); return True
            s.campos(10)
        return False
    def pagina(s): s.c('sw'); return 1 if re.search(r'page2=1',s.lee()) else 0
    def filas(s,p=None):
        p=s.pagina() if p is None else p; b=s.pk(0x2000+0x2000*p,0x2000); return [bytes(b[((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40:][:40]) for y in range(192)]
    def lee_en(s,F,y,x0=0,x1=40,alto=1,d=0):
        """texto en la fila y; alto=2 si es de alto doble; d=1 si esta pintado sin la fila de aire de la fuente"""
        o=''
        for x in range(x0,x1):
            v=tuple(F[y+alto*r][x]&127 for r in range(8-d)); o+=' ' if set(v)=={127} else s.letra.get(v) or s.letra.get(tuple(q^127 for q in v),'~')
        return o
    def grande(s,F,y,x0=0,x1=40):
        """lo mismo, con letra grande (2x2): un punto de cada dos, y una fila de cada dos"""
        o=''
        for x in range(x0,x1-1,2): v=tuple(sum((((F[y+2*r][x]&127)|(F[y+2*r][x+1]&127)<<7)>>2*i&1)<<i for i in range(7)) for r in range(8)); o+=s.letra.get(v,'~')
        return o.rstrip()
    def marco(s,F,x,y,w,h): return all(F[k][x]&3==3 and F[k][x+w-1]&96==96 for k in range(y+2,y+h-2)) and all(F[k][x+i]&127==127 for k in (y,y+1,y+h-2,y+h-1) for i in range(w))   # la caja, entera
    def texto(s,p=None): F=s.filas(p); return '\n'.join(s.lee_en(F,y) for y in range(0,185))
    def hay(s,*t): x=s.texto(); return all(lee(q) in x for q in t)
    def bcd(s,n): v=s.pk(n,3); return int('%02X%02X%02X'%tuple(v[::-1]))
    def pon3(s,n,v): b=bytes.fromhex(f'{v:06d}')[::-1]; [s.po(s.a(n)+i,x) for i,x in enumerate(b)]
    def juega(s,campos=2500): r=s.ve('skater',campos); s.cuadros(2); return r
    def acaba(s,seg=1): s.po('t_min',0); s.po('t_seg',seg); return s.ve('resumen',900)
    def lista(s): s.ve('lista',400); s.campos(4)
    def hasta_parque(s,modo=0):
        s.portada()
        for _ in range(modo): s.da('d')
        s.si(); s.estado(PATIN); s.si(); s.estado(RIVAL if modo==2 else PARQUE)
        if modo==2: s.da('d'); s.si(); s.estado(PARQUE)
    def libera(s): s.c('hold 0'); s.mando() if not s.tec else None
N=[]
def nota(ok,t): N.append((bool(ok),t)); return ok
COMO=('palanca','teclado')
# ---------------------------------------------------------------- pruebas: cada una es independiente y va en su proceso
def flujo(tec):
    """de la portada a la partida, y vuelta, sin salirse del mando que toca"""
    g=G(tec,'floppy' if tec else 'block'); c=COMO[tec]; nota(g.portada(),f'{c}: de la portada a los modos')
    g.da('i'); nota(g.pk('m_cur')==4,'a la izquierda del primero, el ultimo: MANDOS'); g.si(); g.estado(MANDOS); g.campos(30)
    nota(g.hay('PALANCA O FLECHAS','SALTO   BOTÓN 0, ESPACIO','TRUCO   BOTÓN 1, X','MANZANA','1/3'),'MANDOS dice que es cada boton'); g.si(); g.campos(60)
    nota(g.hay('FLIP','GRIND','MANUAL','2/3'),'la segunda lamina, que hace'); g.si(); g.campos(60)
    nota(g.hay('MULTA   1.000 PUNTOS','ESQUINAZO: +500','ODÍN  ','IAGO  ','G.RICH','TONY    ¿SERÁ ÉL?','3/3') and g.pk('estado')==MANDOS,'la tercera, que pasa con LA LOCAL y que tiene cada uno'); g.si() if tec else g.no(); nota(g.estado(MODO),'y se vuelve a los modos')
    if not tec: g.si(); g.estado(MANDOS); g.no(); nota(g.estado(MODO),'TRUCO sale de la primera')
    g.si(); nota(g.estado(PATIN),'BARRIO -> patinador'); g.campos(60); nota(g.hay('SALTO/ESPACIO: SIGUE','TRUCO/X: VOLVER'),'el patinador dice que boton es SALTO y cual TRUCO')
    g.da('d'); g.da('d'); g.campos(60); nota(g.pk('quien')==2 and g.hay('PROGRAMADOR WEB Y DJ'),'dos a la derecha: el tercero, con su ficha'); g.no(); nota(g.estado(MODO),'TRUCO vuelve atras')
    g.si(); g.estado(PATIN); g.si(); nota(g.estado(PARQUE),'patinador -> parque'); g.campos(60); nota(g.hay('ROMPE CINCO LITRONAS') and g.hay('CLAVE '),'el parque trae sus objetivos y la clave')
    g.da('b'); g.campos(60); nota(g.hay('PRECINTADO POR LA LOCAL'),'el segundo esta cerrado'); g.si(m=40); nota(g.pk('estado')==PARQUE,'y no deja entrar'); g.da('a')
    g.si(); ok=False
    for _ in range(25):
        F=g.filas(); T=g.texto(); ok=g.grande(F,80,12,28)=='M0LLABA0' and lee('PONTEVEDRA') in T and any(lee(' '.join(c.split(' ')[:3])) in T for c in textos.CONSEJOS)
        if ok: break
        g.campos(4)
    nota(ok,'mientras carga: el sitio, su pueblo y un consejo'); nota(g.juega(3000),'parque -> partida'); a=g.w('pxl')
    if tec: g.c('hold 15')
    else: g.mando(der=1)
    g.cuadros(25); nota(g.w('pxl')>a+20,'el patinador se mueve'); g.libera()
    g.esc(); nota(g.hay('SEGUIR'),'ESC abre la pausa'); g.si(m=20); x=g.pk('frame'); g.campos(20); nota(g.pk('frame')!=x and not g.hay('SEGUIR'),'y SEGUIR sigue')
    g.acaba(); g.lista(); nota(g.hay('OTRA VEZ','EL GATO','PARA ABRIR EL PUERTO: FALTAN 3'),'al acabar el tiempo, el resumen'); g.si()
    nota(g.estado(PARQUE,3000),'SEGUIR sin puntos que repartir va derecho a los parques'); g.campos(40); nota(g.pk('estado')==PARQUE,'(y ahi se queda)'); g.cierra()
def fichas(tec):
    """¿QUIEN BAJA?: nombre entero, presentacion, especial, habilidad, historia y de donde sale cada uno, en su sitio; y al dar la vuelta no queda nada del anterior"""
    g=G(tec); c=COMO[tec]; g.portada(); g.si(); g.estado(PATIN); V=[]
    for q,ft in enumerate(textos.FICHA):
        g.campos(90); F=g.filas(); V.append(F); nota(g.grande(F,24,15,39)==lee(ft[0]),f'{c}: el nombre, entero y en grande: {g.grande(F,24,15,39)}')
        L=[(t,g.lee_en(F,f,col,40).rstrip()) for (col,f,_),t in zip(textos.SITIO_FICHA[1:],ft[1:])]; mal=[(t,x) for t,x in L if x!=lee(t)]; nota(not mal,f'presentacion, especial, habilidad e historia: {mal or "todo en su sitio"}')
        b=[g.lee_en(F,73+10*i,26,39) for i in range(4)]; nota([x.count('`') for x in b]==[3*(i==FUERTE[q]) for i in range(4)],'rayado, solo aquello en lo que es fuerte'); nota((g.lee_en(F,0,26,39),g.lee_en(F,8,34,37))==(lee(CASA[q]),f'{q+1}/{NP}'),f'arriba, de donde sale y cual de los cuatro es: {g.lee_en(F,0,26,39).strip()}, {g.lee_en(F,8,34,37)}'); g.da('d')
    def igual(q,t): g.campos(90); F=g.filas(); d=[y for y in range(192) if F[y]!=V[q][y]]; nota(not d,f'{t}: {"ni un punto distinto" if not d else f"distintas las filas {d}"}')
    nota(len({b''.join(v[24:120]) for v in V})==NP,'cuatro retratos distintos'); igual(0,'la vuelta entera a la derecha')
    for q in reversed(range(NP)): g.da('i'); igual(q,f'a la izquierda, el {q+1}')
    for d,a,b in (('i',0,3),('d',3,0)):                        # la cabecera se escribe encima, letra a letra: nunca en blanco ni con una tercera cosa
        va,vb=lee(CASA[a]),lee(CASA[b]); g.libera(); g.c(f'hold {DIR[d]:x}') if tec else g.c(f'joy {dict(i=0,d=255)[d]} 127'); mal=[]; dura=0
        for _ in range(160): g.c('cyc 1000'); z=g.lee_en(g.filas(),0,26,39); mal+=[z]*(not any(z[:k]==vb[:k] and z[k+1:]==va[k+1:] for k in range(-1,14))); dura+=z not in (va,vb)
        g.libera(); g.campos(20); nota(not mal and z==vb and dura<=20,f'cabecera, {va.strip()} -> {vb.strip()}, sin parpadear: {dura} ms a medias{mal[:2] or ""}'); igual(b,'y nada mas cambia')
    for _ in range(NP+1): g.da('d',4,4)
    igual(1,'cinco toques seguidos, sin dejarle acabar de pintar')
    for d in 'bbbbb': g.da(d)
    igual(1,'los cinco renglones, abajo'); g.po('hechos',31); g.no(); g.estado(MODO); g.si(); g.estado(PATIN); g.campos(90); V[0]=g.filas(); nota(g.hay('PUNTOS LIBRES  5'),'con puntos que repartir, lo dice')
    g.da('b'); g.da('d'); g.da('d'); g.campos(90); nota(g.hay('PUNTOS LIBRES  3') and g.lee_en(g.filas(),73,26,39)=='  '+'_'*11,'se reparten dos'); g.da('i'); g.da('i'); g.da('a'); igual(0,'y al quitarlos queda como estaba'); g.cierra()
def sitios(tec):
    """¿DONDE HOY?: de que pueblo es cada sitio, como es y que se hace alli; abiertos y cerrados, y sin restos al dar la vuelta"""
    g=G(tec); c=COMO[tec]; g.portada(); [g.po(g.a('hechos')+i,v) for i,v in enumerate((31,7,7,7,7,1) if not tec else (31,7,3,0,0,0))]; [g.pon3(g.a('record')+3*i,v) for i,v in enumerate((123456,0,98765,50,1000,200000))]
    g.si(); g.estado(PATIN); g.si(); g.estado(PARQUE); [g.da('a') for _ in range(g.pk('m_cur'))]; V=[]; ab=6 if not tec else 3
    for p,(n,pu,como,rompe,gato) in enumerate(textos.PARQUE):
        g.campos(100); F=g.filas(); V.append(F); r=lambda y,a=1,b=40:g.lee_en(F,y,a,b).strip(); nota((r(28+14*p,1,14),r(104,19,39),r(116))==(lee(n),lee(pu),lee(como)),f'{c}: {n} es de {r(104,19,39)}')
        if p<ab: nota((r(127,3,21),r(136,3,21),r(154,3),r(163,3))==(lee('PUNTOS'),lee('PUNTOS DE LOCOS'),lee(rompe),lee(gato)) and (r(172)=='')==(p<5) and lee('MARCA ') in r(183),f'sus objetivos y su marca: {r(154,3)}, {r(163,3)}')
        else: nota(lee('PRECINTADO POR LA LOCAL') in r(136) and r(163)==r(172)=='' and lee('MARCA') not in r(183),'cerrado')
        g.da('b')
    def igual(p,t): g.campos(100); F=g.filas(); d=[y for y in range(192) if F[y]!=V[p][y]]; nota(not d,f'{t}: {"ni un punto distinto" if not d else f"distintas las filas {d}"}')
    igual(0,'la vuelta entera hacia abajo'); [(g.da('a'),igual(p,f'hacia arriba, el {p+1}')) for p in (5,4,3,2,1,0)]; [g.da('b',4,4) for _ in range(9)]; igual(3,'nueve toques seguidos'); g.cierra()
def multas(_):
    """el resumen cuenta las multas y los esquinazos sin salirse de la caja"""
    for m,e,p,o,t in ((2,0,300,0,'LA LOCAL: 2 MULTAS. QUÉ SABLAZO.'),(1,0,300,0,'LA LOCAL: 1 MULTA. QUÉ SABLAZO.'),(0,3,300,0,'LA LOCAL: 3 ESQUINAZOS. ¡OLÉ!'),(0,1,300,0,'LA LOCAL: 1 ESQUINAZO. ¡OLÉ!'),(9,9,300,0,'LA LOCAL: 9 MULTAS, 9 ESQUINAZOS'),
     (1,1,90000,31,'LA LOCAL: 1 MULTA, 1 ESQUINAZO'),(0,0,300,0,'LA LOCAL NI SE HA DESPERTADO.'),(0,0,3000,0,'LA LOCAL SE ASOMA A LA ESQUINA.'),(0,0,9000,1,'LA LOCAL HA PEDIDO TU NOMBRE.'),(0,0,90000,3,'LA LOCAL HA PEDIDO REFUERZOS.')):
        g=G(); g.entra(0,0,0); g.acaba(); g.pon3('puntos',p); g.po('obj_hechos',o); g.po('po_mul',m); g.po('po_esq',e); g.lista(); F=g.filas(); x=g.lee_en(F,157,3,37).strip(); nota(x==lee(t) and g.marco(F,2,4,36,184),f'{m} multas, {e} esquinazos, {p} puntos: {x}'); g.cierra()
def resumen(arg):
    """con el salto machacado al acabarse el tiempo, el resumen y el cambio de turno se quedan a la vista"""
    modo,der,ritmo=arg; r=random.Random(ritmo*7+der); g=G(); g.entra(0,0,modo); g.mando(der=der); g.po('t_min',0); g.po('t_seg',2)
    if modo==0: g.po('obj_hechos',16)
    t=g.t(); ini=None; b=0; prox=t
    while g.t()<t+26:       # la prorroga puede durar diez segundos
        if g.t()>=prox: b^=1; g.mando(der=der,salto=b); prox=g.t()+(.16 if b else r.uniform(.2,.5) if ritmo<2 else .8)
        g.c('cyc 12000')
        if ini is None:
            if g.pk('t_seg')==0 and (g.hay('EL GATO') if modo==0 else g.hay('TE TOCA')): ini=g.t()
        elif g.pk('p_cta')>0 or g.pk('estado')!=JUGAR or g.pk('m_menu'): break
    fin=g.t(); nota(ini and fin-ini>(1.9 if ritmo<2 else 1.2),f'{"resumen" if modo==0 else "pique"}, palanca {"a la derecha" if der else "suelta"}, ritmo {ritmo}: a la vista {fin-(ini or fin):.1f} s sin dejar de saltar'); g.cierra()
def pausa(tec):
    g=G(tec); g.entra(0,0,0); c=COMO[tec]
    if tec: g.c('hold 15'); g.cuadros(20); g.c('key 1b'); g.campos(8)
    else: g.mando(der=1); g.cuadros(20); g.c('key 1b'); g.campos(8)
    L=[]
    for _ in range(12): g.campos(5); L.append(g.pk('m_cur'))
    g.libera(); g.campos(6); nota(g.hay('DEJARLO') and set(L)=={0} and g.pk('m_cur')==0,f'{c}: pausando con una direccion puesta, la marca no se mueve {L}'); nota(g.pk('mus_ac')==0,'la base ritmica calla en la pausa')
    g.da('b'); g.da('b'); nota(g.pk('m_cur')==2,'dos abajo: DEJARLO'); g.da('a'); g.da('a'); g.si(m=20); nota(g.pk('mus_ac')==1 and not g.hay('DEJARLO'),'SEGUIR, y vuelve la musica')
    if not tec:
        g.cuadros(60); g.mando(salto=1,truco=1); g.cuadros(45); ok=g.hay('DEJARLO'); g.mando(); nota(ok,'en el suelo, los dos botones: pausa sin tocar el teclado'); g.campos(8); g.si(m=20); nota(not g.hay('DEJARLO'),'y con SALTO se sigue')
        x=0
        for k in range(12):                                    # corriendo y saltando con los dos apretados no tiene que salir
            g.mando(der=k<6,izq=k>5,salto=1,truco=1); g.cuadros(14); x|=g.hay('DEJARLO'); g.mando(der=k<6,izq=k>5); g.cuadros(6)
        nota(not x,'en marcha, los dos botones no paran la partida')
    g.cierra()
def libre(_):
    """el modo libre se puede dejar sin tocar el teclado"""
    g=G(); g.hasta_parque(1); g.campos(40); nota(g.hay('NO HAY OBJETIVOS'),'LIBRE avisa de que no hay objetivos'); g.si(); g.ve('partida',3000); g.cuadros(12); F=g.filas()
    nota('ESC:PAUSA' in g.lee_en(F,4),'arriba dice como parar'); nota('D0S B0T0NES' in g.lee_en(F,160,alto=2),'y abajo, durante la cuenta atras, como hacerlo con la palanca')
    g.juega(); g.cuadros(40); g.mando(salto=1,truco=1); g.cuadros(45); g.mando(); g.campos(10); g.da('a'); nota(g.pk('m_cur')==2,'los dos botones y arriba: DEJARLO'); g.si(); nota(g.estado(PARQUE,3000),'y se sale a los parques'); g.cierra()
def toques(tec):
    """tres toques seguidos de 80 ms son tres pasos"""
    g=G(tec); c=COMO[tec]; g.portada()
    def tres(d,v,m,k=3):
        a=g.pk(v); [g.da(d,4,4) for _ in range(k)]; g.campos(6); b=g.pk(v); return (b-a)%m==(k%m if d in 'db' else -k%m)
    nota(tres('d','m_cur',5),f'{c}: modos'); g.da('d'); g.da('d'); nota(g.pk('m_cur')==0,'(vuelta a BARRIO)'); g.si(); g.estado(PATIN)
    nota(tres('d','quien',4,3) and tres('i','quien',4,3),'patinador, ida y vuelta'); nota(tres('b','m_fil',5) and tres('a','m_fil',5),'renglones'); g.si(); g.estado(PARQUE)
    nota(tres('b','m_cur',6) and tres('a','m_cur',6),'parques, ida y vuelta'); g.campos(80); nota(g.hay('ROMPE CINCO LITRONAS'),'al pararse, sale todo')
    g.mando(); D=[]; g.c('joy 127 255') if not tec else g.c(f'hold {DIR["b"]:x}'); g.ve('tic',100); a=g.regs()['cyc']
    for _ in range(24): g.c('cyc 60'); g.ve('tic',400); b=g.regs()['cyc']; D.append((b-a)*1000//CPS); a=b
    nota(max(D)<=85,f'entre dos miradas al mando, como mucho {max(D)} ms'); g.cierra()
def repetir(_):
    """REPETIR y DEJARLO guardan la marca y cuentan lo conseguido"""
    g=G(); g.entra(0,0,0); g.pon3('puntos',25000); g.po('obj_hechos',0x17); g.esc(); g.da('b'); g.si(); g.lista()
    nota(g.hay('NUEVO','SE ABRE','PUNTOS DE MEJORA','MARCA DEL SITIO','LA LOCAL'),'ESC, REPETIR con cuatro objetivos nuevos: se cuentan'); nota(g.pk('m_cur')==0,'con OTRA VEZ ya marcado'); g.si(); nota(g.juega(400) and g.pk('t_min')==2,'y repite'); nota(g.bcd('record')==25000,'la marca se ha guardado')
    nota(g.bcd('puntos')==0,'desde cero'); g.pon3('puntos',26000); g.esc(); g.da('b'); g.da('b'); g.si(); nota(g.estado(PATIN,3000),'DEJARLO con puntos de mejora por gastar: al patinador'); nota(g.bcd('record')==26000,'y la marca nueva, guardada')
    g.campos(60); nota(g.hay('PUNTOS LIBRES  4'),'cuatro puntos que repartir'); g.da('b'); g.da('d'); g.da('d'); g.campos(40); nota(g.pk('mejoras')==2 and g.hay('PUNTOS LIBRES  2'),'se gastan dos'); g.cierra()
def pique(tec):
    g=G(tec); c=COMO[tec]; g.hasta_parque(2); q=(3,1) if tec else (2,3); g.po('pq_q',q[0]); g.po(g.a('pq_q')+1,q[1]); g.po('quien',q[0]); N1,N2=(lee(CORTO[k]) for k in q)
    g.si(); nota(g.juega(3000) and g.pk('pq_t')==0 and g.pk('quien')==g.pk('pq_q'),f'{c}: abre la ronda el jugador 1')
    g.esc(); nota(g.hay('SEGUIR','DEJARLO') and not g.hay('REPETIR'),'en el pique no se puede repetir turno'); g.si(m=20)
    g.pon3('mejor',3000); g.po('t_seg',1); g.ve('pique',900); g.campos(110); nota(g.hay('ABRE LA RONDA',f'1 {N1} 3.000',f'2 {N2} ','TE TOCA. PULSA SALTO') and g.marco(g.filas(),6,40,28,104),f'cambio de turno: {N1} y {N2}'); g.si(); nota(g.juega(3000) and g.pk('pq_t')==1 and g.pk('quien')==g.pk(g.a('pq_q')+1),'juega el 2, con su patinador')
    g.cuadros(60); F=g.filas(); nota('SUPERA' in g.lee_en(F,0,d=1) and '3.000' in g.lee_en(F,8,d=1),'arriba, lo que hay que superar')
    for n in range(5):                                         # el 2 no llega nunca; el 1 abre siempre con 3000
        g.po('t_seg',1); g.ve('pique',900); g.campos(110); nota(g.pk('pq_l',2)==[0,n+1] or n==4,f'letra {n+1} para el 2'); 
        nota(g.hay('NO LLEGA. LETRA: '+'LEMON'[:n+1]) and g.marco(g.filas(),6,40,28,104),'LEMON'[:n+1]+', y la caja entera')
        if n==4: F=g.filas(); L=[g.lee_en(F,y,8,33).strip() for y in (98,110,122)]; nota(L==['GANA EL PIQUE',f'1 {N1}',lee('PULSA SALTO')],f'con las cinco, gana el 1: {L}'); g.si(); nota(g.estado(MODO,3000),'y a los modos'); break
        g.si(); g.juega(3000); g.pon3('mejor',3000); g.po('t_seg',1); g.ve('pique',900); g.campos(110); g.si(); g.juega(3000)
        g.cuadros(20); F=g.filas(); z=g.lee_en(F,0,35,40,d=1); nota(z==lee('LEMON'[:n+1].ljust(5,'-')) and g.lee_en(F,8,36,38,d=1)=='J2' and g.lee_en(F,0,24,35).strip()=='ESPECIAL',f'arriba, sus letras: {z}')
    g.cierra()
def parejas(tec):
    """el pique de cada uno contra Tony Jauks, el nombre mas largo, y con las cifras mas largas: nada se pisa. Al elegir, arriba pone que jugador es"""
    g=G(tec); c=COMO[tec]; g.portada(); g.da('d'); g.da('d'); g.si()
    for e,d in ((PATIN,1),(RIVAL,2)):
        g.estado(e); L=[]
        for _ in range(NP): g.campos(60); F=g.filas(); L.append((g.lee_en(F,0,26,39),g.lee_en(F,8,34,37))); g.da('d')
        nota(sorted(L)==[(lee(f'    JUGADOR {d}'),f'{q+1}/{NP}') for q in range(NP)],f'{c}: los cuatro, con JUGADOR {d} arriba'); g.si()
    g.estado(PARQUE); g.si()
    for a,b in [(q,3) for q in range(NP)] if tec else [(3,q) for q in range(NP)]:
        if not g.juega(3000): nota(False,'no arranca el turno'); break
        for n,v in (('pq_t',0),('pq_l',0),(g.a('pq_l')+1,4),('pq_q',a),(g.a('pq_q')+1,b)): g.po(n,v)
        g.pon3('pq_meta',0); g.pon3('mejor',999999); g.po('t_seg',1); g.ve('pique',900); g.campos(110); F=g.filas(); L=[g.lee_en(F,y,8,33).rstrip() for y in (54,68,110,122)]; A,B=lee(CORTO[a]),lee(CORTO[b])
        nota(L==[f' 1 {A} 999.999',' ABRE LA R0NDA',f' 2 {B}',' TE T0CA. PULSA SALT0'] and g.marco(F,6,40,28,104),f'{L[0].strip()} | {L[2].strip()}'); g.si()
    g.cierra()
def consejos(_):
    """los consejos, uno a uno, dibujados: enteros, en dos renglones como mucho y dentro de la pantalla; y el sorteo los saca a todos"""
    n=len(textos.CONSEJOS); V=[[v for v in range(256) if v*n>>8==k] for k in range(n)]; nota(max(map(len,V))-min(map(len,V))<=1,f'{n} consejos, {min(map(len,V))} o {max(map(len,V))} papeletas de 256 cada uno')
    g=G(1); g.hasta_parque(); mal=[]; corte=[]
    for k,t in enumerate(textos.CONSEJOS):
        g.c('hold 20',f"until {g.a('carga'):x} 400"); assert g.lee().startswith('hit'); g.c('hold 0'); g.po('rnd',V[k][k%len(V[k])]^g.pk('frame')); g.po('c_quien',255); g.ve('loadpkg',900); F=g.filas(); L=[g.lee_en(F,y).rstrip() for y in (120,132)]
        if ' '.join(x.strip() for x in L).strip()!=lee(t) or any(x and not (x[0]==' ' and abs(len(x)-len(x.lstrip())-(40-len(x)))<=1) for x in L): mal.append((k,L))
        corte.append(' / '.join(x.strip() for x in L if x)); g.juega(3000); g.esc(); g.da('a'); g.si(); g.estado(PARQUE,3000); g.campos(6)
    nota(not mal,f'mal: {mal}' if mal else 'enteros y centrados'); [nota(True,x) for x in corte]; g.cierra()
def dejar(_):
    g=G(); g.hasta_parque(2); g.si(); g.juega(3000); g.pon3('mejor',3000); g.po('t_seg',1); g.ve('pique',900); g.campos(110); g.si(); g.juega(3000); g.esc(); g.da('b'); g.si()
    nota(g.estado(MODO,3000),'DEJARLO en el pique: a los modos'); g.si(); g.estado(PATIN); nota(g.bcd('pq_meta')==0 and g.pk('pq_l',2)==[0,0],'y el siguiente empieza de cero'); g.cierra()
def peregrina(_):
    g=G(); g.entra(5,0,0); g.pon3('puntos',90000); g.po('obj_hechos',1); g.acaba(); g.lista(); nota(g.hay('EL JURADO SE RINDE'),'ganada la Peregrina, el resumen lo dice'); g.da('i'); g.si(); nota(g.juega(600) and g.pk('t_min')==2,'OTRA VEZ es otra vez')
    g.pon3('puntos',90000); g.acaba(); g.lista(); g.si(); nota(g.ve('mus_portada',2000),'SEGUIR lleva al final'); g.campos(30); g.si(); nota(g.estado(MODO,3000),'y del final, a los modos'); g.cierra()
def claves(tec):
    g=G(tec); c=COMO[tec]; kabc='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; cl=lambda:''.join(map(chr,g.pk('h_com',8)))
    def pon(t):
        for x in t:
            if tec: g.c(f'hold {ord(x):x}'); g.campos(4); g.c('hold 0'); g.campos(10); continue
            k=kabc.index(x)
            for _ in range(12):
                if (a:=g.pk('m_cur'))==k: break
                g.da('b' if a//8<k//8 else 'a' if a//8>k//8 else 'd' if a%8<k%8 else 'i',m=8)
            g.si(m=8)
    g.portada(); g.da('i'); g.da('i'); g.si(); g.estado(CLAVE); buena='9LXAMYBN'
    pon('9LXA MYBR' if tec else '9LXAMYBR'); g.campos(20); nota(g.hay('NO RUEDA') and cl()=='9LXAMYBR',f'{c}: una clave mala no pasa, y las letras se quedan ({cl()})')
    if tec: g.c('hold 7f'); g.campos(4); g.c('hold 0'); g.campos(12)
    else: g.no()
    nota(cl()=='9LXAMYB_' and not g.hay('NO RUEDA'),'borrar quita la ultima y el aviso'); pon('N'); nota(g.estado(PATIN),'corregida la ultima, vale'); g.si(); g.estado(PARQUE); g.campos(60); nota(g.hay('CLAVE '+buena[:4]+' '+buena[4:]),'y es la que enseña el parque')
    if tec:
        g.no(); g.estado(PATIN); g.no(); g.estado(MODO); g.da('i'); g.da('i'); g.si(); g.estado(CLAVE); pon('9lxa myba'); g.campos(20); nota(g.hay('NO RUEDA'),'con minusculas y su hueco, mala'); pon('9lxa mybn'); nota(g.estado(PATIN),'y tecleada entera otra vez, buena')
        g.no(); g.estado(MODO); g.da('i'); g.da('i'); g.si(); g.estado(CLAVE); pon('9L'); g.esc(); nota(g.estado(MODO),'ESC vuelve a los modos')
    g.cierra()
def otravez(k):
    """ESC justo despues de OTRA VEZ: la pausa sale en la pagina que se ve"""
    g=G(); g.entra(0,0,0); g.po('p_fr',9+k); g.acaba(); p=g.pagina(); g.lista(); g.da('i'); g.mando(salto=1); g.campos(3); g.mando(); g.c('hold 1b'); g.campos(5); g.c('hold 0'); g.campos(60); nota(g.hay('DEJARLO'),f'(acabo viendose la pagina {p+1})'); g.si(m=10); nota(g.juega(300),'y sigue'); g.cierra()
def cobros(_):
    """lo que esta en marcha cuando se acaba todo se cobra, y las dos cifras cuentan"""
    g=G(); g.entra(0,0,0); g.pon3('puntos',4900); g.mando(salto=1); g.cuadros(8); g.mando(); g.cuadros(4); nota(g.pk('st')==1,'(en el aire)'); g.pon3('combo',225); g.po('mult',3); g.po('t_min',0); g.po('t_seg',0); g.po('p_ex',1); g.ve('resumen',200)
    nota(g.bcd('puntos')==4900+675,f'combo de 225x3 a medias al agotarse la prorroga: cobrado ({g.bcd("puntos")})'); nota(g.pk('obj_hechos')&1,'y llega a la cifra de PUNTOS'); g.cierra()
    g=G(); g.entra(0,0,0); g.cuadros(5); F0=g.pk('h_ct')
    for co,mu,q in ((1000,0x10,'10.000'),(1010,0x10,'10.100')):
        g.pon3('combo',co); g.po('mult',mu); g.cuadros(3); g.cuadros(30); t=g.lee_en(g.filas(),160,29,39,2); nota(q in t,f'{co}x10: abajo sale {t.strip()}'); g.cuadros(120)
    g.cierra()
def rotulos(p):
    """nombre del truco y combo: en ningun fotograma se lee algo que no sea verdad"""
    rnd=random.Random(p); g=G(); g.entra(p,p%4,0); der=1; kk=0; mal=[]; cm=[]; hist=[]; nom=['']; esc=0; negro=0; n=700; nn=None; tarda=0
    for i in range(n):
        x=g.w('pxl'); der=0 if x>1700 else 1 if x<90 else der
        if kk==0: kk=rnd.randint(3,16); s,t,d=rnd.random()<.55,rnd.random()<.3,rnd.choice('ffffanud')
        kk-=1; D=der if d=='f' else (1-der if d=='a' else None); g.mando(der=int(D==1),izq=int(D==0),arr=int(d=='u'),aba=int(d=='d'),salto=int(s),truco=int(t)); g.cuadros(1)
        F=g.filas(); a=g.w('msg'); m=bytes(g.pk(a,28)).split(b'\0')[0].decode('latin1')[:27] if a else ''
        if m!=nom[-1]: nom.append(m)
        z=g.lee_en(F,160,1,28,2).rstrip(); vale=[q.rstrip().replace('O','0') for q in nom[-3:]]+['']
        if z not in vale: mal.append((i,z,vale))
        tarda=max(tarda,nn:=0 if z==vale[-2] or not z else (nn or 0)+1)
        c=g.lee_en(F,160,29,39,2).strip(); mu=g.pk('mult'); v=f"{g.bcd('combo'):,}".replace(',','.')+f'^{mu:X}' if mu else ''; hist.append(v)
        if c and '^' in c and c not in hist[-7:]: cm.append((i,c,hist[-3:]))
        e=g.lee_en(F,184,9,32); q=g.pk('equi'); esc+=(not q and g.pk('h_es')==0 and e.strip()!='' ); negro+=any(F[15])
        if g.pk('t_min')==0 and g.pk('t_seg')<0x20: g.po('t_min',2)
    nota(not mal,f'parque {p+1}: {len(nom)} nombres en {n} fotogramas, mezclados: {mal[:3] or "ninguno"}; el que mas tarda, {tarda} fotogramas'); nota(not cm,f'combos falsos: {cm[:3] or "ninguno"}'); nota(not esc and not negro,'la escala solo sale al equilibrarse, y bajo las cifras hay una fila negra'); g.cierra()
def mejoras_(_):
    """la meta de arriba: puntos, locos, jurado y la marca del parque"""
    g=G(); g.entra(5,0,0); r=lambda:(lambda F:(g.lee_en(F,0,8,15,d=1).strip(),g.lee_en(F,8,8,15,d=1).strip()))(g.filas()); g.cuadros(30); nota(r()==('META','25.000'),f'{r()}')
    g.pon3('puntos',26000); g.cuadros(50); nota(r()==('JURAD0','40.000'),f'{r()}'); g.pon3('puntos',41000); g.cuadros(50); nota(r()==('L0C0S','100.000'),f'{r()}')
    g.pon3(g.a('record')+15,200000); g.pon3('puntos',121000); g.cuadros(50); nota(r()==('MARCA','200.000'),f'{r()}'); g.pon3('puntos',201000); g.cuadros(50); nota(r()==('',''),f'batida la marca, nada: {r()}'); g.cierra()
P=dict(flujo=(flujo,(0,1)),fichas=(fichas,(0,1)),sitios=(sitios,(0,1)),multas=(multas,(0,)),resumen=(resumen,[(m,d,r) for m in (0,2) for d in (0,1) for r in (0,1,2)]),pausa=(pausa,(0,1)),libre=(libre,(0,)),toques=(toques,(0,1)),repetir=(repetir,(0,)),pique=(pique,(0,1)),parejas=(parejas,(0,1)),consejos=(consejos,(0,)),dejar=(dejar,(0,)),
 peregrina=(peregrina,(0,)),claves=(claves,(0,1)),otravez=(otravez,range(4)),cobros=(cobros,(0,)),rotulos=(rotulos,range(6)),meta=(mejoras_,(0,)))
def una(a):
    n,x=a; N.clear()
    try: P[n][0](x)
    except Exception as e: nota(False,f'se ha parado: {type(e).__name__} {str(e)[:200]} {traceback.extract_tb(e.__traceback__)[-1 if "driver" not in traceback.extract_tb(e.__traceback__)[-1].filename else -2].lineno}')
    return n,x,list(N)
def main():
    a=sys.argv[1:]; j=3
    if '-j' in a: j=int(a[(i:=a.index('-j'))+1]); del a[i:i+2]
    T=[(n,x) for n in (a or P) for x in P[n][1]]; mal=0
    with cf.ProcessPoolExecutor(j) as ex:
        for n,x,L in ex.map(una,T):
            print(f'{n} {x}'); [print('  '+('bien   ' if ok else 'FALLA  ')+t) for ok,t in L]; mal+=sum(not ok for ok,_ in L); sys.stdout.flush()
    print(f'interfaz: {mal} fallos' if mal else 'interfaz: todo bien'); sys.exit(bool(mal))
if __name__=='__main__': main()
