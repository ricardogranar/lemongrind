"""Que se carga del disco (paquetes) y que se ensambla con el juego (incluidos)."""
import importlib
def nivel(n): return importlib.import_module(n).crea()
PARQUES=['solar','mercado','balneario','azoteas','metro','verbena']
def paquetes():
    from construye import paquete_nivel
    import patinadores as pa, portada
    return portada.paquetes()+[(q,[(0,0x9800,pa.paquete(q))]) for q in pa.CLAVES]+[(p.upper(),paquete_nivel(nivel(p))) for p in PARQUES]
def incluidos():
    import objetos_sprites,musica,fuente; objetos_sprites.genera(); musica.genera(); fuente.genera()
    from poses import POSES
    open('build/poses.inc','w').write(''.join(f'POSE_{n}={i}\n' for i,n in enumerate(POSES)))
    open('build/sprites_prueba.inc','w').write('')
