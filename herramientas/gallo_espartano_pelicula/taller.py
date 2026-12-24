"""taller.py : deja el gallo armado en memoria y atiende órdenes por /tmp/gallo/orden (una línea: salida.glb Clip,Clip). Cada orden corre en un hijo que
recarga los archivos de animación, así no hay que volver a modelar (32 s). Se cierra con la orden «fin»."""
import sys, os, time, importlib, traceback
sys.path.insert(0, '/home/claude/gatos-vs-perros/herramientas'); t0 = time.time()
import gallo_espartano as G
from prismas import *
m = Modelo(G.NOMBRE, 5); G.materiales(m); G.armar(m); m.hornear_luz(sin_mats=G.LUCES, sin_piezas=G.efectos_de(m), dirs=60)
import raton_ladron_huesos, buho_hechicero_huesos, pano, raton_ladron_clips        # que los hijos no los tengan que leer de nuevo
P = '/tmp/gallo/orden'
if os.path.exists(P): os.remove(P)
os.mkfifo(P); print('listo %.1f s' % (time.time() - t0), flush=True)
while True:
    with open(P) as f: ordenes = f.read().split('\n')
    for o in ordenes:
        if not o.strip(): continue
        if o.strip() == 'fin': os.remove(P); sys.exit()
        sal, cl = o.split(); fin = sal + '.fin'; pid = os.fork()
        if pid == 0:
            log = open(sal + '.txt', 'w'); os.dup2(log.fileno(), 1); os.dup2(log.fileno(), 2); t1 = time.time(); cod = 0
            try:
                for n in ('bipedo', 'gallo_espartano_huesos', 'gallo_espartano_clips', 'gallo_espartano_pelea'):
                    if n in sys.modules: importlib.reload(sys.modules[n])
                import gallo_espartano_clips as C
                import hashlib, inspect
                h = hashlib.md5(''.join(open(sys.modules[q].__file__).read() for q in ('bipedo', 'gallo_espartano_huesos', 'pano')).encode() + ''.join(inspect.getsource(q) for q in (C.B0, C.GU, C.p_idle, C.p_guardia, C.lanza, C.escu)).encode() + str(C.BASE).encode()).hexdigest()[:10]
                C.animar(m, G, G.ESCALA, None if cl == 'todos' else cl.split(','), guarda=None if cl == 'todos' else f'/tmp/gallo/reposos_{h}.pkl')
                for q in m.piezas.values():
                    q['pivote'] = q['pivote']*G.ESCALA
                    for f_ in q['caras']: f_[0] = f_[0]*G.ESCALA
                m.escala = G.ESCALA; print(m.escribir(sal, piel=True, sueltas=G.efectos_de(m)), '%.1f s' % (time.time() - t1))
            except BaseException: traceback.print_exc(); cod = 1
            sys.stdout.flush(); sys.stderr.flush(); open(fin, 'w').write(str(cod)); os._exit(cod)
        os.waitpid(pid, 0)
