"""taller.py : deja el lobo armado en memoria y atiende órdenes por /tmp/lobo/orden (una línea: salida.glb Clip,Clip). Cada orden corre en un hijo que
recarga los archivos de animación, así no hay que volver a modelar (32 s). Se cierra con la orden «fin»."""
import sys, os, time, importlib, traceback
sys.path.insert(0, '/home/claude/gatos-vs-perros/herramientas'); t0 = time.time()
import lobo_feroz as G
from prismas import *
m = Modelo(G.NOMBRE, 5); G.materiales(m); G.armar(m); m.hornear_luz(sin_mats=G.LUCES, sin_piezas=G.efectos_de(m), dirs=60)
import raton_ladron_huesos, buho_hechicero_huesos, pano, raton_ladron_clips        # que los hijos no los tengan que leer de nuevo
P = '/tmp/lobo/orden'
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
                for n in ('bipedo', 'lobo_feroz_huesos', 'lobo_feroz_clips', 'lobo_feroz_pelea'):
                    if n in sys.modules: importlib.reload(sys.modules[n])
                import lobo_feroz_clips as C
                import hashlib, inspect
                h = hashlib.md5(''.join(open(sys.modules[q].__file__).read() for q in ('bipedo', 'lobo_feroz_huesos', 'pano')).encode() + ''.join(inspect.getsource(q) for q in (C.B0, C.GU, C.p_idle, C.p_guardia, C.hacha, C.merienda, C.mm)).encode() + str(C.BASE).encode()).hexdigest()[:10]
                if cl.startswith('medir:'):                                # cuánto le falta a cada mano para llegar a donde se le pide (y a los pies)
                    import numpy as np, math
                    from bipedo import giro as g_
                    e = C.esqueleto(m, G); C.E_.update(e=e, R=G, m=m); Q = {q[0].replace('_loop', ''): q for q in C.clips(e, G)}
                    for n in cl[6:].split(','):
                        _, T, f, fx, fps, u = Q[n]; L = {}
                        for i in range(int(T*30) + 1):
                            t = i/30; p_ = f(t); o, W, pos = e.resolver(p_); r_ = e.raiz
                            for l in 'DI':
                                if p_['mano' + l][12] > .99: x = pos[r_] + W[r_] @ p_['mano' + l][:3]; d = float(np.linalg.norm(x - pos['Mano' + l])); L.setdefault('mano' + l, []).append((d, t))
                                x = pos[r_] + W[r_] @ (e.P['Pie' + l] + p_['pie' + l][:3]); 
                                if p_['pie' + l][7] < .1 and p_['pie' + l][3] < 1 and abs(p_['pie' + l][5]) < 1: d = float(np.linalg.norm(x - pos['Pie' + l])); L.setdefault('pie' + l, []).append((d, t))
                        out = []
                        for k, v in L.items():
                            mal = [(d, t) for d, t in v if d > .03]
                            if mal: d, t = max(mal); out.append('%s %.2f en %.2f (%.2f-%.2f)' % (k, d, t, mal[0][1], mal[-1][1]))
                        print(n, '; '.join(out) or 'llega a todo')
                    raise SystemExit(0)
                C.animar(m, G, G.ESCALA, None if cl == 'todos' else cl.split(','), guarda=None if cl == 'todos' else f'/tmp/lobo/reposos_{h}.pkl')
                for q in m.piezas.values():
                    q['pivote'] = q['pivote']*G.ESCALA
                    for f_ in q['caras']: f_[0] = f_[0]*G.ESCALA
                m.escala = G.ESCALA; print(m.escribir(sal, piel=True, sueltas=G.efectos_de(m)), '%.1f s' % (time.time() - t1))
            except BaseException: traceback.print_exc(); cod = 1
            sys.stdout.flush(); sys.stderr.flush(); open(fin, 'w').write(str(cod)); os._exit(cod)
        os.waitpid(pid, 0)
