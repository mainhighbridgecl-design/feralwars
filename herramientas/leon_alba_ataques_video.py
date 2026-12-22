"""Video de los seis ataques nuevos del León del Alba (1280x720, 30 cuadros), con víctimas, efectos y sonido.

    python3 herramientas/leon_alba_ataques_video.py prueba 3 1.2,1.9 [hoja.jpg]    cuadros sueltos de una toma
    python3 herramientas/leon_alba_ataques_video.py 0 1 2                          dibuja esas tomas (se pueden correr dos a la vez)
    python3 herramientas/leon_alba_ataques_video.py junta salida.mp4               une las tomas y les pone el sonido

0 mordida, 1 coletazo, 2 embestida, 3 lanzas, 4 mirada, 5 caída del sol. Usa el escenario y las ayudas de leon_alba_video.py.
"""
import sys
import leon_alba_video as V
from leon_alba_video import *
import leon_alba_ataques as A
from leon_alba_clips import curva, campana, lleva, uni
from vfx import tramo
V.OUT = OUT = os.environ.get('LEON_VIDEO', '/tmp/leon/video_ataques')
Y1 = np.array([0, 1.0, 0]); ROJO = np.array([3.2, .10, .10])

# colores del fuego del alba (más dorado que el fuego común)
FUEGO = [[0, [2.6, 1.7, .7, 0]], [.08, [2.7, 1.35, .38, .50]], [.32, [2.5, .72, .12, .50]], [.68, [1.6, .24, .04, .36]], [1, [.5, .04, .02, 0]]]; LLAMA_C = [[0, .45], [.2, 1], [.7, .75], [1, .2]]
FURIA_R = [[0, [3.0, 1.2, .6, 0]], [.08, [3.0, .85, .34, .60]], [.4, [2.7, .24, .07, .55]], [1, [.7, .03, .02, 0]]]
HUMO = [[0, [.16, .11, .12, 0]], [.2, [.17, .12, .13, .34]], [1, [.26, .20, .22, 0]]]; ONDA = [[0, [2.7, 1.8, .7, .85]], [1, [2.0, .8, .2, 0]]]
def rampa(c, a=.9): c = list(c); return [[0, c + [0]], [.15, c + [a]], [1, [x*.6 for x in c] + [0]]]

def eje_ang(e, a): e = np.asarray(e, float)/max(1e-9, np.linalg.norm(e)); K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]]); return np.eye(3) + math.sin(a)*K + (1 - math.cos(a))*(K @ K)
def orto(M): R = M[:3, :3].copy(); return R/np.maximum(np.linalg.norm(R, axis=0), 1e-9)
def fijo(*p): return lambda t: M4(np.eye(3), np.array(p, float))
def mezcla(A_, B_, f):
    """Giro a mitad de camino entre dos giros."""
    D = A_.T @ B_; a = math.acos(max(-1, min(1, (np.trace(D) - 1)/2)))
    if a < 1e-5: return B_
    if a > math.pi - 1e-3: w, v = np.linalg.eigh((D + D.T)/2); e = v[:, -1]
    else: e = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]])
    return A_ @ eje_ang(e, a*f)


# ------------------------------------------------------------------------------ las víctimas
ALTO, GR = .90, 15.0; MAINE, SIAMES, NEGRO, HUSKY, GOLDEN, BEAGLE = 'gato_maine_coon', 'gato_siames', 'gato_gato_negro', 'perro_husky_siberiano', 'perro_golden_retriever', 'perro_beagle'
def cuerpo(raza, pose, c, R, tin=1.0): return raza, pose, M4(R, np.asarray(c, float) - R @ np.array([0, ALTO, 0])), tin
def parado(raza, x, z, cara, pose='quieto', y=0.0, inc=0.0, lado=0.0, tin=1.0): return cuerpo(raza, pose, (x, ALTO + y, z), RY(cara) @ RZ(lado) @ RX(inc), tin)
def mira(x, z, a=(0, .6)): return math.atan2(a[0] - x, a[1] - z)
def pelea(t, f=0.0, per=.62):
    """Pega con su arma mientras espera: dos cuadros de ataque y uno quieto."""
    k = ((t + f) % per)/per; return 'ataque1' if k < .30 else 'ataque2' if k < .58 else 'quieto'
def vuela(u, c0, v, cara, vueltas=1, piso=.34):
    """Alguien que sale volando: da vueltas hacia atrás, cae de espaldas, rebota y resbala. Devuelve centro, giro y cuándo cae."""
    c0, v = np.array(c0, float), np.array(v, float); u1 = (v[1] + math.sqrt(v[1]**2 + 2*GR*(c0[1] - piso)))/GR; h = np.array([v[0], 0, v[2]]); d = h/max(1e-6, np.linalg.norm(h)); k = min(1, u/u1); q = max(0, u - u1); c = c0 + h*min(u, u1) + h*.13*(1 - math.exp(-q*6))
    c[1] = c0[1] + v[1]*u - .5*GR*u*u if u < u1 else piso + .26*math.exp(-q*4)*abs(math.sin(math.pi*min(q, .56)/.28)); a = math.radians(90 + 360*vueltas)*(1 - (1 - k)**1.25) + .16*math.exp(-q*6)*math.sin(q*19)
    return c, eje_ang(np.cross(Y1, d), a) @ RY(cara), u1
def golpeado(raza, t, th, x, z, v, cara=None, antes=None, vueltas=1, alto=.95):
    """Está en su lugar hasta que le pegan (th) y sale volando con velocidad v."""
    cara = mira(x, z) if cara is None else cara
    if t < th: return antes(t) if antes else parado(raza, x, z, cara)
    c, R, _ = vuela(t - th, (x, alto, z), v, cara, vueltas); return cuerpo(raza, 'quieto', c, R, 2.6 if t - th < .07 else 1.0)
def donde_cae(x, z, v, alto=.95): c, _, u1 = vuela(9, (x, alto, z), v, 0); return c, u1


# ------------------------------------------------------------------------------ ayudas de efectos
def nada(): return {k: [] for k in ('pos', 'tam', 'rot', 'tex', 'col', 'add', 'suave', 'dir', 'estira')}
def pon(P, p, tam, col, tex='suave', add=True, su=.10, dir=None, est=1.0, rot=0.0): P['pos'].append(np.asarray(p, float)); P['tam'].append(tam); P['rot'].append(rot); P['tex'].append(vfx.TEX[tex]); P['col'].append(list(col)); P['add'].append(add); P['suave'].append(su); P['dir'].append(np.zeros(3) if dir is None else np.asarray(dir, float)); P['estira'].append(est)
def listo(P): return {k: np.array(v, float) for k, v in P.items()}
def losa(c, r, col, tex='suave', add=True, a=0.0, y=.035): u, v = np.array([math.cos(a), 0, math.sin(a)])*r, np.array([-math.sin(a), 0, math.cos(a)])*r; c = np.array([c[0], y, c[2]]); return ([c - u - v, c + u - v, c + u + v, c - u + v], vfx.TEX[tex], list(col), add)
def onda(t, pos, r, vida=.5, col=ONDA, nodo='Mundo', nombre='onda'): return emisor(nombre=nombre, nodo=nodo, pos=[pos[0], .05, pos[2]], ventana=[t, t + .05], una_vez=True, tex='onda', plano=True, cantidad=1, vida=vida, radio=0, vel=[0, 0], tam=[2*r, 2*r], curva=[[0, .12], [.35, .72], [1, 1]], rampa=col)
def estallido(t, pos, n=60, fuerza=1.0, rampa_=FUEGO, nodo='Mundo'):
    """Bola de fuego corta que se abre y sube."""
    k = dict(nodo=nodo, pos=list(pos), ventana=[t, t + .05], una_vez=True); return [
        emisor(nombre='fuego', tex='llama', cantidad=n, vida=.62, radio=.25*fuerza, vel=[1.0*fuerza, 3.8*fuerza], abre=75, amort=2.6, grav=[0, 1.6, 0], tam=[.45*fuerza, 1.05*fuerza], curva=LLAMA_C, rampa=rampa_, giro=[-2, 2], **k),
        emisor(nombre='brasas_vuelan', tex='chispa', cantidad=int(n*.6), vida=.7, radio=.15, vel=[2.5*fuerza, 7.0*fuerza], abre=70, amort=1.6, grav=[0, -8, 0], alinear=True, estira=.10, est_max=5, tam=[.06, .13], rampa=CHISPA, **k)]
def cae_polvo(t, c, n=12, g=1.0): return polvo(t, 'Mundo', (c[0], .05, c[2]), n=n, r=.35*g, v=(.8*g, 2.2*g), tam=(.35*g, .8*g), alfa=.40, vida=.85)
def fondo(n=26, **nodos): a, L, h = comunes(n); return a, L, h, dict(Mundo=fijo(0, 0, 0), **nodos)
def arma(a, L, h, nodos): return dict(emisores=a, luces=L, halos=h, nodos=nodos)
def suma(d, g): d[0].extend(g[0]); d[1].extend(g[1]); d[2].extend(g[2])
def golpe_en(t, pos, dir, n=34, fuerza=1.0):
    g = golpe(t, pos, dir, n, fuerza)
    for q in g:
        for x in q: x['nodo'] = 'Mundo'
    return g


# ------------------------------------------------------------------------------ 0 · mordida
def t_mordida():
    t0 = .40; tm, ts, x0, z0 = t0 + A.T_MOR_GOLPE, t0 + A.T_MOR_SUELTA, 0.0, 3.0; v = np.array([-2.7, 3.3, 3.9]); LADO = np.stack([[0, 0, -1.0], [1.0, 0, 0], [0, -1.0, 0]], 1); memo = {}
    def boca(sim, t): H_ = orto(sim.nodo(t, 'Cabeza')); return sim.nodo(t, 'FxFulgor')[:3, 3] + H_ @ np.array([0, .02, .02]), H_
    def gatos(t, sim):
        if t < tm: k = suave((t - t0 - .12)/.25); return [parado(MAINE, x0, z0 + .10*k, math.pi, inc=.10*k)]
        if t < ts: p, _ = boca(sim, t); _, H1 = boca(sim, t - .045); f = suave((t - tm)/.17); return [cuerpo(MAINE, 'quieto', p + H1 @ np.array([0, -.10, .16])*f + np.array([0, -.12, .20])*(1 - f), mezcla(RY(math.pi), H1 @ LADO, f), 2.4 if t - tm < .07 else 1.0)]
        if 'p' not in memo: p, _ = boca(sim, ts); _, H1 = boca(sim, ts - .045); memo.update(p=p + H1 @ np.array([0, -.10, .16]), R=H1 @ LADO)
        c, _, u1 = vuela(t - ts, memo['p'], v, 0); k = min(1, (t - ts)/u1); largo = memo['R'][:, 1]*np.array([1, 0, 1]); largo /= np.linalg.norm(largo); fin = np.stack([np.cross(largo, Y1), largo, Y1], 1); R = eje_ang(largo, math.radians(-540)*k) @ memo['R']
        return [cuerpo(MAINE, 'quieto', c, mezcla(R, fin, suave((k - .55)/.45)))]
    cae = np.array([-.46 - 2.7*.80, 0, 2.6 + 3.9*.80]); tc = ts + .80
    d = fondo(28); suma(d, golpe_en(tm, (.0, 1.25, 2.85), (0, .5, 1), 46, 1.05)); d[0].extend([
        emisor(nombre='chispas_boca', nodo='FxFulgor', sin_escala=True, ventana=[tm + .05, ts], cantidad=34, vida=.45, radio=.30, vel=[1.0, 3.6], abre=180, grav=[0, -6, 0], amort=1.2, tex='chispa', alinear=True, estira=.12, est_max=5, tam=[.05, .11], rampa=CHISPA),
        emisor(nombre='luz_boca', nodo='FxFulgor', sin_escala=True, ventana=[t0 + .16, ts + .1], cantidad=26, vida=.5, radio=.22, vel=[.2, .9], abre=180, tex='destello', tam=[.07, .17], rampa=ORO, giro=[-2, 2]),
        polvo(t0 + .42, pos=(.12, .05, 1.0), n=9, r=.25), polvo(t0 + .72, pos=(-.12, .05, .6), n=8, r=.25), polvo(ts + .02, pos=(0, .05, .9), n=12, r=.5, alfa=.30), cae_polvo(tc, cae, 18, 1.1)]); d[0].extend([emisor(nombre='tironeo', nodo='Leon_del_Alba', pos=[0, .05, .8], ventana=[tm + .1, ts], tex='humo', add=False, cantidad=16, vida=.6, forma='anillo', anillo=[.7, .04], vel_radial=[.4, 1.2], vel=[.1, .4], amort=2, tam=[.22, .45], curva=CRECE, rampa=polvo_r(.26), giro=[-1, 1], suave=.25)])
    return dict(dur=2.75, etq='Mordida', des='Muerde, sacude a la presa y la lanza', tramos=[(0, 'Idle_loop', 0), (t0, 'Mordida', 0), (t0 + A.T_MOR, 'Idle_loop', 0)], gatos=gatos, sombra=(1.2, 6.8), amb=alba(sol_a(-1.0, 17), 6, -84),
                tiembla=lambda t: temblor(t, tm, .30, .085) + temblor(t, tc, .25, .05), cam=lambda t: cama(t, 2.75, (-1.12, .085, 10.4, (0, 1.75, 1.05)), (-1.02, .075, 11.6, (-.2, 1.60, 1.95)), lambda u: suave((u - .30)/.55)), defs=arma(*d))


# ------------------------------------------------------------------------------ 1 · coletazo de fuego
def t_coletazo():
    t0 = .62; C = np.array([0, 0, -.35]); B = ((SIAMES, -3.25, -2.15, .53, .10), (MAINE, .25, 3.55, .665, .30), (HUSKY, 3.75, .15, .755, .47))
    def vel(x, z): r = np.array([x, 0, z]) - C; r /= np.linalg.norm(r); tg = np.cross(Y1, r); return r*4.6 + tg*1.8 + Y1*5.4
    def gatos(t, sim):
        def uno(raza, x, z, h, f):
            def antes(t): p = pelea(t, f) if t < t0 + .40 else 'quieto'; q = .16*math.sin(math.pi*min(1, ((t + f) % .62)/.36)); r = suave((t - t0 - .30)/.18); a = mira(x, z, (0, -.3)); return parado(raza, x + math.sin(a)*(q - .22*r), z + math.cos(a)*(q - .22*r), a, p, inc=-.10*r)
            return golpeado(raza, t, t0 + h, x, z, vel(x, z), mira(x, z, (0, -.3)), antes)
        return [uno(*b) for b in B]
    a = [t0 + .40, t0 + .98]; d = fondo(30, Eje=fijo(*C)); d[0].extend([
        emisor(nombre='cola_fuego', nodo='Mecha', pos=[0, .45, 0], ventana=a, tex='llama', cantidad=420, vida=.52, radio=.42, vel=[.4, 1.6], abre=50, turb=.25, tam=[.55, 1.15], curva=LLAMA_C, rampa=FUEGO, giro=[-2, 2]),
        emisor(nombre='cola_nucleo', nodo='Mecha', pos=[0, .35, 0], ventana=a, tex='suave', cantidad=150, vida=.26, radio=.22, vel=[0, .3], tam=[.45, .85], curva=[[0, 1], [1, .2]], rampa=[[0, [3.0, 2.3, 1.2, .55]], [.5, [3.0, 1.4, .3, .35]], [1, [1.6, .3, .05, 0]]]),
        emisor(nombre='cola_chispas', nodo='Mecha', pos=[0, .5, 0], ventana=a, tex='chispa', cantidad=130, vida=.6, radio=.35, vel=[1.2, 4.5], abre=100, vel_radial=[1, 3], grav=[0, -7, 0], amort=1.2, alinear=True, estira=.10, est_max=5, tam=[.06, .13], rampa=CHISPA),
        emisor(nombre='anillo_fuego', nodo='Eje', pos=[0, .06, 0], ventana=[t0 + .56, t0 + .98], tex='llama', cantidad=260, vida=.60, forma='anillo', anillo=[4.0, .05], vel=[1.2, 3.0], abre=16, vel_radial=[.3, 1.2], tam=[.55, 1.15], curva=LLAMA_C, rampa=FUEGO, giro=[-1.5, 1.5]),
        emisor(nombre='humo', nodo='Eje', pos=[0, .4, 0], ventana=[t0 + .70, t0 + 1.1], tex='humo', add=False, cantidad=40, vida=.95, forma='anillo', anillo=[4.0, .1], vel=[.6, 1.6], tam=[.6, 1.2], curva=CRECE, rampa=HUMO, giro=[-1, 1], suave=.25),
        onda(t0 + .60, C, 4.6, .55, [[0, [2.6, 1.5, .5, .5]], [1, [1.8, .6, .15, 0]]]), onda(t0 + .72, C, 5.6, .60, [[0, [2.6, 1.1, .3, .5]], [1, [1.6, .4, .1, 0]]]), polvo(t0 + .42, pos=(0, .05, -.3), n=14, r=.8, v=(.6, 1.8), alfa=.36), polvo(t0 + .97, pos=(0, .05, .1), n=22, r=.9, v=(1.0, 2.6), tam=(.35, .8), alfa=.40)])
    for raza, x, z, h, _ in B: r = np.array([x, 0, z]) - C; suma(d, golpe_en(t0 + h, (x, 1.25, z), r/np.linalg.norm(r) + Y1*.4, 26, .8)); c, u1 = donde_cae(x, z, vel(x, z)); d[0].append(cae_polvo(t0 + h + u1, c, 14))
    env = [[t0 + .1, 0], [t0 + .45, 1], [t0 + .95, 1], [t0 + 1.35, 0]]; d[1].append(luz(nodo='Mecha', color=[1, .52, .18], energia=3.4, alcance=5.5, parpadeo=.15, ventana=[t0 + .1, t0 + 1.35], curva_t=env)); d[2].append(halo(nodo='Mecha', pos=[0, .45, 0], tam=3.4, color=[2.8, 1.2, .3, .26], ventana=[t0 + .1, t0 + 1.35], curva_t=env, pulso=.12))
    return dict(dur=2.55, etq='Coletazo de fuego', des='Gira y barre a todos los que lo rodean', tramos=[(0, 'Idle_loop', .5), (t0, 'Coletazo', 0), (t0 + A.T_COLA, 'Idle_loop', 0)], gatos=gatos, sombra=(0, 7.4), amb=alba(sol_a(-.80, 16), 7, -76),
                tiembla=lambda t: sum((temblor(t, t0 + b[3], .26, .06) for b in B), np.zeros(3)) + temblor(t, t0 + .96, .30, .07), cam=lambda t: cama(t, 2.85, (-.98, .30, 15.2, (0, 1.15, .2)), (-.72, .27, 15.8, (0, 1.05, .2)), lin), brillo=lambda t: 1 + .05*campana(t, t0 + .7, .3), defs=arma(*d))


# ------------------------------------------------------------------------------ 2 · embestida solar
TE0 = .15; TE1 = TE0 + A.T_EMC; TE2 = TE1 + 2.5*A.T_EMB; TE3 = TE2 + A.T_EMF
_tt = np.arange(0, 6, 1/240); _vv = np.interp(_tt, [0, TE1 - .02, TE1 + .10, TE2 + .02], [0, 0, 1, 1])*np.where(_tt > TE2 + .02, np.clip(1 - (_tt - TE2 - .02)/.58, 0, 1)**1.5, 1)*A.V_EMB; _zz = np.concatenate([[0], np.cumsum((_vv[1:] + _vv[:-1])/480)])
def z_emb(t): return float(np.interp(t, _tt, _zz))
def t_embestida():
    B = [(SIAMES, .55, TE1 + .36, (5.6, 6.2, 10.5)), (HUSKY, -.35, TE1 + .62, (1.2, 10.0, 11.4)), (GOLDEN, .45, TE1 + .88, (6.0, 6.6, 8.8))]; zc = z_emb(9) + 4.05; tv = TE2 + .30
    def gatos(t, sim):
        L = []
        for raza, x, th, v in B:
            z = z_emb(th) + 2.75; k = suave((t - th + .30)/.2); L.append(golpeado(raza, t, th, x, z, v, math.pi, lambda t, raza=raza, x=x, z=z, k=k: parado(raza, x, z, math.pi, inc=-.18*k), 2))
        if t > tv - 1.2:                                                            # el último: el león frena en su cara y el viento lo tumba
            u = t - tv - .42; tiri = .015*math.sin(t*75)*suave((t - tv + .3)/.2)
            if u < 0: L.append(parado(MAINE, tiri, zc, math.pi, inc=-.30*suave((t - tv)/.35)))
            else: k = lin(u/.34); a = -.30 - 1.27*k*k; q = max(0, u - .34); a += .14*math.exp(-q*7)*math.sin(q*22); R = RY(math.pi) @ RX(a); L.append((MAINE, 'quieto', M4(R, np.array([0, .04 + .30*k*k, zc + .1*k])), 1.0))
        return L
    d = fondo(40, Rastro=lambda t: M4(np.eye(3), np.array([0, 0, z_emb(t)]))); c = [TE1 - .02, TE2 + .34]; e0 = TE0 + .40; prende = [[TE0 + .5, 0], [TE1, 1], [TE2 + .1, 1], [TE2 + .7, 0]]
    d[0].extend([polvo(TE0 + .14 + .25 + .38*k, 'PieFrenteD', (0, -.05, -.1), n=12, r=.12, v=(.2, .6), tam=(.25, .6), alfa=.44, dir=(0, .6, -1), vel=(1.4, 3.4), dt=.09) for k in (0, 1.053)])
    d[0].extend([
        emisor(nombre='resoplido', nodo='FxFulgor', sin_escala=True, pos=[0, .10, .22], ventana=[TE0 + .50, TE0 + .72], tex='humo', add=False, cantidad=26, vida=.55, radio=.08, dir=[0, -.35, 1], abre=24, vel=[1.6, 3.2], amort=3, tam=[.18, .42], curva=CRECE, rampa=[[0, [.75, .70, .72, 0]], [.15, [.75, .70, .72, .30]], [1, [.75, .70, .72, 0]]], giro=[-1, 1]),
        emisor(nombre='junta_luz', nodo='Cuello', ventana=[e0, TE1 - .05], tex='destello', cantidad=90, vida=.5, forma='superficie', radio=2.7, vel_radial=[-4.6, -3.0], tam=[.06, .16], rampa=ORO, giro=[-2, 2]),
        emisor(nombre='aura', nodo='Cuello', ventana=[TE1 - .25, c[1]], tex='llama', cantidad=330, vida=.36, forma='superficie', radio=1.12, vel=[.2, 1.2], abre=60, vel_radial=[.4, 1.6], tam=[.55, 1.15], curva=LLAMA_C, rampa=FUEGO, giro=[-2, 2]),
        emisor(nombre='aura_grupa', nodo='Grupa', ventana=[TE1 - .1, c[1]], tex='llama', cantidad=140, vida=.40, forma='superficie', radio=.80, vel=[.2, 1.2], abre=60, tam=[.45, .95], curva=LLAMA_C, rampa=FUEGO, giro=[-2, 2]),
        emisor(nombre='rastro', nodo='Rastro', pos=[0, .08, -.4], ventana=[TE1 + .02, TE2 + .42], tex='llama', cantidad=520, vida=1.15, forma='caja', caja=[1.0, .04, .25], vel=[.5, 1.7], abre=18, turb=.25, tam=[.45, 1.0], curva=LLAMA_C, rampa=FUEGO, giro=[-1.5, 1.5]),
        emisor(nombre='rastro_luz', nodo='Rastro', pos=[0, .04, -.4], ventana=[TE1 + .02, TE2 + .42], tex='suave', plano=True, cantidad=30, vida=1.3, radio=.05, vel=[0, 0], tam=[2.6, 3.4], curva=[[0, 1], [1, .7]], rampa=[[0, [2.6, 1.1, .3, .55]], [.5, [2.0, .5, .1, .30]], [1, [.8, .1, .02, 0]]]),
        emisor(nombre='chispas_paso', nodo='Rastro', pos=[0, .15, .3], ventana=[TE1, TE2 + .30], tex='chispa', cantidad=120, vida=.6, forma='caja', caja=[.8, .05, 1.2], dir=[0, 1, .3], abre=55, vel=[2.0, 6.5], grav=[0, -10, 0], amort=1, alinear=True, estira=.08, est_max=5, tam=[.06, .13], rampa=CHISPA),
        onda(TE1, (0, 0, .2), 4.6, .5), polvo(TE1 + .02, 'Mundo', (0, .05, -1.2), n=24, r=.7, v=(1.0, 3.0), tam=(.45, 1.1), alfa=.46, dir=(0, .5, -1), vel=(1.5, 4.0)), *estallido(TE1, (0, 1.2, -.3), 60, 1.2)])
    for k, q in enumerate((.10, .17, .25, .34, .44)): d[0].append(polvo(TE2 + q, 'Mundo', (0, .05, z_emb(TE2 + q) + 1.0), n=16 - 2*k, r=.6, v=(.8, 2.0), tam=(.45, 1.05), alfa=.46 - .05*k, dir=(0, .6, 1), vel=(2.0, 5.5), vida=.9))
    d[0].append(emisor(nombre='viento', nodo='Mundo', pos=[0, 1.1, zc - 1.6], ventana=[tv + .02, tv + .42], cantidad=60, vida=.4, forma='caja', caja=[1.2, .9, .3], dir=[0, .05, 1], abre=10, vel=[7, 14], tex='trazo', alinear=True, estira=.05, est_max=7, tam=[.08, .16], rampa=[[0, [2.4, 1.6, .7, 0]], [.2, [2.4, 1.6, .7, .55]], [1, [1.8, .8, .2, 0]]])); d[0].append(cae_polvo(tv + .78, (0, 0, zc + .5), 12))
    for raza, x, th, v in B: suma(d, golpe_en(th, (x, 1.2, z_emb(th) + 2.8), (np.sign(x)*.6, .6, 1), 40, 1.15)); q, u1 = donde_cae(x, z_emb(th) + 2.75, v); d[0].append(cae_polvo(th + u1, q, 14))
    d[1].append(luz(nodo='Cuello', color=[1, .55, .2], energia=3.0, alcance=6.0, parpadeo=.14, ventana=[TE0 + .5, TE2 + .7], curva_t=prende)); d[2].extend([halo(nodo='Cuello', tam=5.6, color=[2.6, 1.1, .3, .16], ventana=[TE0 + .5, TE2 + .7], curva_t=prende, pulso=.1), halo(nodo='FxFulgor', sin_escala=True, pos=[0, .1, .35], tam=3.0, color=[3.0, 2.0, .9, .20], ventana=[TE1 - .1, TE2 + .35], curva_t=[[TE1 - .1, 0], [TE1 + .1, 1], [TE2, 1], [TE2 + .3, 0]], pulso=.14)])
    def extra(t, sim):                                                             # casco de luz: líneas que resbalan por delante y hacia atrás, como un cometa
        P = nada(); f = suave((t - TE1 - .02)/.16)*(1 - suave((t - TE2 - .02)/.22))
        if f > .02:
            n = sim.nodo(t, 'FxFulgor')[:3, 3] + np.array([0, .05, .62]); eje = np.array([0, 1.55, n[2]])
            for j in range(150):
                r = [vfx.azar(j*7 + int(t/.30 + vfx.azar(j, 3, 0))*1009, 5, q).item() for q in range(4)]; u = (t/.30 + vfx.azar(j, 3, 0).item()) % 1; a = 2*math.pi*r[0]; b = u*5.4; rr = (1.02 + .22*r[1])*math.sqrt(b + .01)*.98; dr = .5*rr/(b + .05)
                if eje[1] + rr*math.sin(a) < .1: continue
                w = np.array([math.cos(a), math.sin(a), 0]); p = eje + w*rr + np.array([0, 0, -b]); q = uni(w*dr - np.array([0, 0, 1.0])); al = f*(1 - u)**1.3*suave(u/.10)*(.35 + .4*r[2]); pon(P, p, .11 + .10*r[3], [3.0, 2.1 - 1.2*u, .9 - .75*u, al], 'trazo', dir=q, est=5.5)
        return listo(P), [], []
    def cam(t):
        if t < TE1 - .08: return cama(t, TE1 - .08, (-.74, .050, 8.8, (0, 1.28, .95)), (-.84, .045, 7.9, (0, 1.24, 1.05)), lin)
        u = suave((t - TE1 + .08)/.34); w = suave((t - TE2 + .05)/.55); atr = -3.4*campana(t, TE1 + .26, .30); return dict(giro=mz(mz(-.84, -1.20, u), -1.12, w), altura=mz(mz(.045, .085, u), .07, w), distancia=mz(mz(7.9, 15.6, u), 12.6, w), foco=np.array([0, mz(1.24, 1.62, u) - .1*w, mz(mz(1.05, 1.3, u), 1.9, w) + atr]))
    return dict(dur=TE3 + .25, etq='Embestida solar', des='Corre envuelto en fuego y se lleva todo por delante', tramos=[(0, 'Idle_loop', 0), (TE0, 'Embestida_carga', 0), (TE1, 'Embestida_loop', 0), (TE2, 'Embestida_frena', 0), (TE3, 'Idle_loop', 0)], lugar=lambda t: (0, 0, z_emb(t)), sigue=True, gatos=gatos, extra=extra, sombra=(1.4, 7.6),
                amb=alba(sol_a(-1.10, 16), 6, -96), tiembla=lambda t: sum((temblor(t, b[2], .28, .10) for b in B), np.zeros(3)) + temblor(t, TE1, .35, .10) + .022*np.array([math.sin(t*83), math.sin(t*97), 0])*float(TE1 < t < TE2 + .3), cam=cam, defs=arma(*d))


# ------------------------------------------------------------------------------ 3 · lanzas del alba
def t_lanzas():
    t0 = .20; X = A.LANZAS; r8, r16 = X[8], X[16]; vb, vh = (.0, 6.6, 4.6), (4.2, 5.2, 3.2)
    def gatos(t, sim):
        def antes(t): u = t - t0; x = .10*math.sin(9*u)*suave((u - 1.2)/.3); return parado(MAINE, x, 4.75, math.pi, inc=-.20*suave((u - .6)/.4) + .06*math.sin(11*u)*suave((u - 1.3)/.3))
        return [golpeado(MAINE, t, t0 + r8['cae'], 0, 4.75, vb, math.pi, antes, 2), golpeado(HUSKY, t, t0 + r16['cae'], 1.12, 4.55, vh, math.pi, lambda t: parado(HUSKY, 1.12, 4.55, math.pi, inc=-.16*suave((t - t0 - .6)/.4)))]
    d = fondo(30); esc_ = Escena(V.RUTA); m0 = esc_.pose(); ix = {n['name']: j for j, n in enumerate(esc_.nodos)}; punta = {}
    for i in X:                                                                    # el rayo gira sobre su centro: hacia dónde apunta (eje largo) y medio largo
        q = np.concatenate([p[0] for p in esc_.prims[esc_.nodos[ix[f'Rayo{i}']]['mesh']]]); ej = np.linalg.svd(q - q.mean(0), full_matrices=False)[2][0]; af = m0[ix[f'Rayo{i}']][:3, 3] - m0[ix['Rayos']][:3, 3]; punta[i] = ej*np.sign(ej @ af)*np.abs(q @ ej).max()
    for i, L in X.items():
        k = A.ORDEN_LANZAS.index(i); n = f'Rayo{i}'; sale_, cae, b = t0 + L['sale'], t0 + L['cae'], L['blanco']; ta = t0 + .16 + .035*k; fu = 1.5 if i == 8 else 1.0; rev = t0 + L['cae'] + .38
        d[0].extend([emisor(nombre='suelta', nodo=n, sin_escala=True, ventana=[ta, ta + .05], una_vez=True, tex='destello', cantidad=8, vida=.55, radio=.12, vel=[.4, 1.6], abre=90, tam=[.08, .20], rampa=ORO, giro=[-2, 2]),
            emisor(nombre='carga', nodo=n, ventana=[ta + .1, sale_], tex='destello', cantidad=5, vida=.6, radio=.25, vel=[.1, .4], tam=[.06, .14], rampa=ORO, giro=[-2, 2]),
            emisor(nombre='estela', nodo=n, ventana=[sale_, cae], tex='suave', cantidad=110, vida=.30, radio=.03, vel=[0, 0], tam=[.24*fu, .34*fu], curva=[[0, 1], [1, .1]], rampa=[[0, [3.0, 2.3, 1.2, .50]], [.4, [2.8, 1.4, .4, .32]], [1, [1.6, .3, .06, 0]]]),
            emisor(nombre='estela_brasa', nodo=n, ventana=[sale_, cae], tex='chispa', cantidad=60, vida=.45, radio=.06, vel=[.2, .9], abre=180, grav=[0, -3, 0], tam=[.05, .10], rampa=CHISPA),
            polvo(cae, 'Mundo', (b[0], .05, b[2]), n=9, r=.2, v=(.8*fu, 2.2*fu), tam=(.28, .62), alfa=.38), onda(cae, b, 1.35*fu, .38), *estallido(cae, (b[0], .15, b[2]), int(20*fu*fu), .60*fu),
            *([] if i == 8 else estallido(rev, (b[0], .35, b[2]), 16, .55)), emisor(nombre='vuelve', nodo=n, sin_escala=True, ventana=[t0 + 2.66 + .045*abs(i - 8), t0 + 2.71 + .045*abs(i - 8)], una_vez=True, tex='destello', cantidad=9, vida=.6, radio=.15, vel=[.5, 1.8], abre=90, tam=[.09, .22], rampa=ORO, giro=[-2, 2])])
        d[2].extend([halo(nodo='Mundo', pos=[b[0], .04, b[2]], plano=True, tex='anillo', tam=1.55*fu, color=[3.2, .55, .16, .80], pulso=.05, ventana=[sale_ - .55, cae], curva_t=[[sale_ - .55, 0], [sale_ - .35, 1.15], [sale_ - .25, 1], [cae, .72]]), halo(nodo='Mundo', pos=[b[0], .035, b[2]], plano=True, tex='suave', tam=1.5*fu, color=[2.4, .35, .08, .40], pulso=.1, ventana=[sale_ - .5, cae], curva_t=[[sale_ - .5, 0], [cae, 1]]),
            halo(nodo=n, sin_escala=True, tex='destello', tam=1.0, color=[3.0, 2.2, 1.0, .30], ventana=[ta, cae + .36], curva_t=[[ta, 0], [ta + .2, 1], [sale_, 1.15], [cae + .36, .8]], pulso=.2), halo(nodo='Mundo', pos=[b[0], .3, b[2]], tex='destello', tam=2.3*fu, color=[3.2, 2.2, 1.0, .55], ventana=[cae, cae + .16], curva_t=[[cae, .5], [cae + .03, 1], [cae + .16, 0]], pulso=0)])
        d[1].append(luz(nodo='Mundo', pos=[b[0], .7, b[2]], color=[1, .62, .25], energia=2.2*fu, alcance=3.4, ventana=[cae, cae + .5], curva_t=[[cae, 1], [cae + .16, .35], [cae + .38, .5], [cae + .5, 0]]))
    def extra(t, sim):
        P = nada()
        for i, L in X.items():
            k = A.ORDEN_LANZAS.index(i); u = t - t0; g = suave((u - .16 - .035*k)/.25)*(1 - suave((u - L['cae'] - .34)/.12)); vu = suave((u - L['sale'])/.05)*(1 - suave((u - L['cae'] - .02)/.10))
            if g < .02: continue
            m = sim.nodo(t, f'Rayo{i}'); c_ = m[:3, 3]; q = m[:3, :3] @ punta[i]; lar = float(np.linalg.norm(q)); q = q/max(lar, 1e-6); pon(P, c_, .62, [3.0, 1.6, .50, (.30 + .40*vu)*g], 'suave', su=.06, dir=q, est=max(1.01, 2.5*lar/.62)); pon(P, c_, .24, [3.2, 2.5, 1.4, (.40 + .45*vu)*g], 'suave', su=.02, dir=q, est=max(1.01, 2.1*lar/.24))
            if vu > .02: pon(P, c_ + q*.85*lar, 1.0, [3.2, 2.2, 1.0, .55*vu], 'destello', su=.05)
        return listo(P), [], []
    suma(d, golpe_en(t0 + r8['cae'], (0, 1.1, 4.7), (0, .7, .8), 50, 1.35)); suma(d, golpe_en(t0 + r16['cae'], (1.12, 1.1, 4.5), (.6, .6, .6), 28, .85))
    for x, z, v, th in ((0, 4.75, vb, t0 + r8['cae']), (1.12, 4.55, vh, t0 + r16['cae'])): c, u1 = donde_cae(x, z, v); d[0].append(cae_polvo(th + u1, c, 14))
    return dict(dur=3.80, etq='Lanzas del alba', des='Dispara los rayos de su espalda, uno por uno', tramos=[(0, 'Idle_loop', 2.0), (t0, 'Lanzas_del_alba', 0), (t0 + A.T_LAN, 'Idle_loop', 0)], gatos=gatos, extra=extra, sombra=(1.8, 8.0), amb=alba(sol_a(-.90, 17), 7, -80),
                tiembla=lambda t: sum((temblor(t, t0 + L['cae'], .20, .045 if i != 8 else .16) for i, L in X.items()), np.zeros(3)), cam=lambda t: cama(t, 3.8, (-.86, .035, 12.8, (0, 2.20, .55)), (-1.02, .12, 15.6, (0, 1.60, 2.35)), lambda u: suave((u - .12)/.32)), defs=arma(*d))


# ------------------------------------------------------------------------------ 4 · mirada fulminante
def t_mirada():
    t0 = .15; a, b = t0 + A.MIR0, t0 + A.MIR1; T = lambda u: a + (b - a)*u; M = lambda t: A.MIRA(t - t0); DEMORA = .46; EXP = [(T(u) + DEMORA, M(T(u))) for u in np.linspace(.04, .98, 11)]
    def cruce(x): u = np.linspace(0, 1, 400); return T(u[int(np.argmin([abs(M(T(q))[0] - x) for q in u]))])
    B = [(GOLDEN, 1.20, (2.4, 7.2, 3.6)), (NEGRO, -.80, (-2.0, 7.0, 4.0))]; B = [(r, x, float(M(cruce(x))[2]) - .40, cruce(x), v) for r, x, v in B]
    def gatos(t, sim):
        L = []
        for raza, x, z, tq, v in B:
            def antes(t, raza=raza, x=x, z=z, tq=tq): q = t - tq; s = suave(q/.06)*(1 - suave((q - .30)/.12)) if q > 0 else 0; return parado(raza, x + .03*math.sin(t*90)*s, z + .22*suave(q/.12)*(q > 0), math.pi, inc=-.34*s - .12*suave((t - t0 - .55)/.3), tin=np.array([2.6, .75, .6]) if 0 < q < .10 else 1.0)
            L.append(golpeado(raza, t, tq + DEMORA, x, z + .22, v, math.pi, antes, 2))
        return L
    d = fondo(24, Contacto=lambda t: M4(np.eye(3), M(min(b, max(a, t))))); w = [a + .02, b]
    d[0].extend([emisor(nombre='junta_furia', nodo='Cabeza', pos=[0, .10, .30], ventana=[t0 + .22, a - .12], tex='trazo', cantidad=110, vida=.42, forma='superficie', radio=1.9, vel_radial=[-4.6, -3.4], alinear=True, estira=.25, est_max=5, tam=[.05, .11], rampa=[[0, [3.2, .3, .2, 0]], [.4, [3.4, .3, .2, .8]], [1, [3.4, 1.4, 1.0, .9]]]),
        emisor(nombre='contacto_chispas', nodo='Contacto', pos=[0, .06, 0], ventana=w, tex='chispa', cantidad=230, vida=.50, radio=.12, dir=[0, 1, .25], abre=62, vel=[2.5, 8.5], grav=[0, -11, 0], amort=1.2, alinear=True, estira=.09, est_max=6, tam=[.06, .14], rampa=[[0, [4.0, 2.4, 1.4, 1]], [.4, [3.6, .8, .3, .95]], [1, [1.6, .1, .05, 0]]]),
        emisor(nombre='contacto_fuego', nodo='Contacto', pos=[0, .06, 0], ventana=w, tex='llama', cantidad=210, vida=.75, forma='caja', caja=[.18, .03, .16], vel=[.5, 1.8], abre=22, tam=[.32, .75], curva=LLAMA_C, rampa=FURIA_R, giro=[-2, 2]),
        emisor(nombre='contacto_humo', nodo='Contacto', pos=[0, .2, 0], ventana=w, tex='humo', add=False, cantidad=34, vida=1.0, radio=.15, vel=[.7, 1.7], abre=22, tam=[.35, .8], curva=CRECE, rampa=HUMO, giro=[-1, 1], suave=.25)])
    for te, p in EXP: d[0].extend([*estallido(te, (p[0], .12, p[2]), 34, 1.0, FURIA_R), onda(te, p, 1.35, .34, [[0, [3.2, .9, .4, .8]], [1, [2.0, .2, .1, 0]]]), polvo(te, 'Mundo', (p[0], .05, p[2]), n=6, r=.25, v=(.6, 1.6), alfa=.30)]); d[1].append(luz(nodo='Mundo', pos=[p[0], .8, p[2]], color=[1, .34, .16], energia=2.4, alcance=3.4, ventana=[te, te + .30], curva_t=[[te, 1], [te + .3, 0]])); d[2].append(halo(nodo='Mundo', pos=[p[0], .45, p[2]], tex='suave', tam=2.6, color=[3.2, .8, .3, .34], ventana=[te, te + .20], curva_t=[[te, .5], [te + .04, 1], [te + .20, 0]], pulso=0))
    for raza, x, z, tq, v in B: suma(d, golpe_en(tq, (x, 1.0, z - .2), (0, .5, 1), 18, .6)); c, u1 = donde_cae(x, z + .22, v); d[0].append(cae_polvo(tq + DEMORA + u1, c, 14))
    def extra(t, sim):
        P, L, S = nada(), [], []; f = suave((t - a + .02)/.05)*(1 - suave((t - b)/.10))
        for j in range(96):                                                        # la línea quemada: primero al rojo vivo, después negra
            tp = T(j/95); q = t - tp
            if q < 0: continue
            p = M(tp); hot = math.exp(-q/.40); ap = 1 - suave((q - 1.5)/.5); S.append(losa(p, .30, [.030, .020, .022, .30*ap*suave(q/.12)], add=False, y=.030)); S.append(losa(p, .26 + .10*hot, [3.4*hot + .5, .9*hot + .05, .35*hot, .30*max(hot, .30*(1 - suave((q - DEMORA)/.3)))], y=.036))
        if f > .02:
            G = M(min(b, max(a, t))); tit = 1 + .10*math.sin(t*121) + .06*math.sin(t*77)
            for l, sg in (('D', 1), ('I', -1)):
                m = sim.nodo(t, 'FxMirada' + l); o, fin = m[:3, 3], m[:3, 3] + m[:3, 2]; lar = float(np.linalg.norm(m[:3, 2]))
                if lar < .5: continue
                u_ = (fin - o)/lar; n = int(lar/.10)
                for j in range(n + 1): p = o + u_*lar*j/n; pon(P, p, .80*tit, [3.0, .12, .12, .085*f], su=.05); pon(P, p, .30*tit, [3.4, .40, .30, .20*f], su=.02)
                for j in range(26): u = (t*3.2 + j/26*1.0) % 1; p = o + u_*lar*u; pon(P, p, .10, [4.0, 2.4, 2.0, .7*f*math.sin(math.pi*u)], 'trazo', dir=u_, est=5.0)
                pon(P, o, 1.5*tit, [3.2, .5, .4, .36*f], 'destello', su=.05); pon(P, o, .85, [3.2, .6, .5, .22*f], su=.1); L.append((o + u_*.5, ATAQUE, 1.6*f, 2.4))
            pon(P, G + np.array([0, .15, 0]), 2.5*tit, [3.4, 1.1, .7, .48*f], 'destello', su=.10); pon(P, G + np.array([0, .15, 0]), 1.7*tit, [3.4, .8, .4, .42*f], su=.3); L.append((G + np.array([0, .45, -.1]), np.array([1, .28, .14]), 3.4*f, 4.6))
        return listo(P), L, S
    env = [[a - .06, 0], [a, 1], [b, 1], [b + .15, 0]]
    return dict(dur=3.40, etq='Mirada fulminante', des='Quema el piso con los ojos y después explota', tramos=[(0, 'Idle_loop', 1.0), (t0, 'Mirada_fulminante', 0), (t0 + A.T_MIR, 'Idle_loop', 0)], gatos=gatos, extra=extra, sombra=(1.8, 7.6), amb=alba(sol_a(-.92, 17), 6, -78),
                tiembla=lambda t: .030*np.interp(t, *zip(*env))*np.array([math.sin(t*81), math.sin(t*99 + 1), 0]) + temblor(t, a, .25, .08) + sum((temblor(t, e[0], .16, .035) for e in EXP), np.zeros(3)),
                cam=lambda t: cama(t, 3.05, (-.86, .040, 10.0, (0, 1.58, 1.45)), (-.96, .150, 14.0, (0, 1.22, 2.15)), lambda u: suave((u - .20)/.20)), defs=arma(*d))


# ------------------------------------------------------------------------------ 5 · caída del sol
def t_caida():
    t0 = .25; tg = t0 + A.T_SOL_GOLPE; TC = tg + .13; C = np.array([0, 0, 5.1]); R = 2.15; D = .62; B = [(SIAMES, -.95, 4.65, (-2.2, 9.4, 3.4), 1), (HUSKY, .95, 4.95, (4.4, 9.6, 1.6), 2), (MAINE, -.05, 5.85, (-.6, 10.2, 5.0), 2)]
    def gatos(t, sim):
        L = []
        for n, (raza, x, z, v, vu) in enumerate(B):
            def antes(t, raza=raza, x=x, z=z, n=n): s = suave((t - t0 - .75 - .08*n)/.35); return parado(raza, x, z, mira(x, z), inc=-.30*s + .03*math.sin(t*13 + n)*s)
            L.append(golpeado(raza, t, TC + .03*n, x, z, v, mira(x, z), antes, vu))
        return L
    d = fondo(46, Sol=fijo(*C)); av = [t0 + .50, TC]; col = [TC, TC + D]
    d[0].extend([polvo(tg, pos=(0, .05, .55), n=30, r=.7, v=(1.8, 4.2), tam=(.45, 1.05), alfa=.48, vida=.9), onda(tg, (0, 0, .5), 3.4, .45),
        emisor(nombre='motas_suben', nodo='Sol', pos=[0, .05, 0], ventana=av, tex='destello', cantidad=80, vida=.9, forma='disco', radio=R*.92, vel=[1.0, 3.0], abre=6, tam=[.06, .16], rampa=ORO, giro=[-2, 2]),
        emisor(nombre='rugido_luz', nodo='FxFulgor', sin_escala=True, ventana=[t0 + .76, t0 + 1.14], tex='trazo', cantidad=46, vida=.45, radio=.16, dir=[0, .9, .55], abre=24, vel=[5, 11], alinear=True, estira=.05, est_max=7, tam=[.09, .19], rampa=[[0, [2.8, 2.0, 1.0, 0]], [.2, [2.8, 2.0, 1.0, .55]], [1, [2.2, 1.0, .3, 0]]]),
        emisor(nombre='lluvia_luz', nodo='Sol', pos=[0, 9.0, 0], ventana=[TC - .04, TC + D], tex='trazo', cantidad=170, vida=.34, forma='caja', caja=[R*.72, 4.0, R*.72], dir=[0, -1, 0], abre=1, vel=[24, 34], alinear=True, estira=.05, est_max=9, tam=[.13, .28], rampa=[[0, [3.2, 2.4, 1.2, .9]], [.8, [3.2, 2.0, .8, .9]], [1, [2.8, 1.2, .3, 0]]]),
        emisor(nombre='corona', nodo='Sol', pos=[0, .08, 0], ventana=[TC, TC + D + .10], tex='llama', cantidad=300, vida=.62, forma='anillo', anillo=[R, .06], vel=[1.6, 5.2], abre=20, vel_radial=[.6, 2.4], tam=[.65, 1.45], curva=LLAMA_C, rampa=FUEGO, giro=[-2, 2]),
        emisor(nombre='chispas_sol', nodo='Sol', pos=[0, .4, 0], ventana=[TC, TC + .05], una_vez=True, tex='chispa', cantidad=170, vida=1.0, radio=.9, vel=[4.0, 14.0], abre=78, grav=[0, -11, 0], amort=1.1, alinear=True, estira=.08, est_max=6, tam=[.08, .18], rampa=CHISPA),
        emisor(nombre='polvo_sol', nodo='Sol', pos=[0, .1, 0], ventana=[TC, TC + .06], una_vez=True, tex='humo', add=False, cantidad=64, vida=1.25, forma='anillo', anillo=[R*.8, .08], vel_radial=[3.0, 8.0], vel=[.3, 1.6], amort=2.6, tam=[.8, 1.7], curva=CRECE, rampa=polvo_r(.46), giro=[-1, 1], suave=.3),
        emisor(nombre='cenizas', nodo='Sol', pos=[0, 1.6, 0], ventana=[TC + .25, TC + 1.4], tex='destello', cantidad=130, vida=1.6, forma='caja', caja=[2.4, 1.6, 2.4], vel=[.4, 1.8], abre=40, turb=.5, tam=[.06, .17], rampa=ORO, giro=[-2, 2]),
        emisor(nombre='brasas_piso', nodo='Sol', pos=[0, .05, 0], ventana=[TC + .1, TC + 1.3], tex='llama', cantidad=110, vida=.7, forma='disco', radio=R*.95, vel=[.3, 1.1], abre=15, tam=[.25, .60], curva=LLAMA_C, rampa=FUEGO, giro=[-1.5, 1.5]),
        onda(TC, C, 5.6, .60), onda(TC + .09, C, 7.6, .75, [[0, [2.6, 1.2, .35, .7]], [1, [1.6, .4, .1, 0]]]), onda(TC + .20, C, 4.6, .55)])
    cr = [[av[0], 0], [av[0] + .28, 1.06], [av[0] + .40, 1], [TC, 1]]; d[2].extend([halo(nodo='Sol', pos=[0, .045, 0], plano=True, tex='runas', gira=.9, tam=2*R*1.04, color=[3.0, 1.7, .5, .70], ventana=av, curva_t=cr, pulso=.05), halo(nodo='Sol', pos=[0, .040, 0], plano=True, tex='anillo', tam=2*R*1.12, color=[3.2, 1.1, .3, .85], ventana=av, curva_t=cr, pulso=.03), halo(nodo='Sol', pos=[0, .036, 0], plano=True, tex='suave', tam=2*R*1.25, color=[2.6, 1.0, .25, .42], ventana=[av[0], TC], curva_t=[[av[0], 0], [TC, 1]], pulso=.08),
        halo(nodo='Sol', pos=[0, .05, 0], plano=True, tex='suave', tam=2*R*1.55, color=[3.0, 1.5, .5, .85], ventana=[TC, TC + 1.9], curva_t=[[TC, 1.1], [TC + D, .95], [TC + 1.9, .35]], pulso=.05), halo(nodo='Sol', pos=[0, .055, 0], plano=True, tex='runas', gira=.9, tam=2*R*1.04, color=[3.2, 2.0, .8, .75], ventana=[TC + D, TC + 1.9], curva_t=[[TC + D, 1], [TC + 1.0, 1], [TC + 1.9, 0]], pulso=.05),
        halo(nodo='Sol', pos=[0, 2.6, 0], tex='suave', tam=9.5, color=[3.2, 2.1, .9, .40], ventana=[TC, TC + .30], curva_t=[[TC, .4], [TC + .04, 1], [TC + .30, 0]], pulso=0), halo(nodo='Sol', pos=[0, 3.4, 0], tex='destello', tam=9, color=[3.2, 2.3, 1.1, .35], ventana=[TC, TC + .30], curva_t=[[TC, .4], [TC + .04, 1], [TC + .30, 0]], pulso=0)])
    d[1].extend([luz(nodo='Sol', pos=[0, 1.6, 0], color=[1, .70, .34], energia=6.5, alcance=12, ventana=[TC, TC + 1.6], curva_t=[[TC, .4], [TC + .04, 1], [TC + D, .8], [TC + .95, .22], [TC + 1.6, 0]], parpadeo=.06), luz(nodo='Sol', pos=[0, .8, 0], color=[1, .60, .24], energia=1.4, alcance=4.5, ventana=av, curva_t=cr), luz(nodo='Rayos', color=[1, .74, .38], energia=2.2, alcance=4.5, ventana=[t0 + .5, tg + .3], curva_t=[[t0 + .5, 0], [t0 + .9, 1], [tg, 1], [tg + .3, 0]])]); d[2].append(halo(nodo='Rayos', tam=5.2, color=[2.8, 1.8, .7, .20], ventana=[t0 + .5, tg + .3], curva_t=[[t0 + .5, 0], [t0 + .9, 1], [tg, 1.1], [tg + .3, 0]], pulso=.08))
    def extra(t, sim):
        P, S = nada(), []; pre = suave((t - av[0] - .15)/.5)*(t < TC); k = t - TC
        if pre > .02:                                                              # hilo de luz que avisa desde el cielo
            for y in np.arange(.1, 16, .30): pon(P, C + Y1*y, .50 + .06*math.sin(9*t + y), [2.8, 1.7, .6, .10*pre], su=.1, dir=Y1, est=2.5); pon(P, C + Y1*y, .13, [3.0, 2.5, 1.6, .16*pre], su=.02, dir=Y1, est=9)
        if 0 <= t - tg < .20:                                                      # la luz corre por el piso, de las manos al círculo
            u = (t - tg)/.13
            for j in range(40):
                q = j/39
                if q <= u: p = np.array([.10*math.sin(q*23), 0, .8 + (C[2] - R - .8)*q]); S.append(losa(p, .42, [3.2, 1.9, .7, .50*(1 - .6*max(0, u - 1))])); pon(P, p + Y1*.12, .55, [3.0, 1.8, .6, .10], su=.2)
        if 0 <= k < D + .34:
            w = curva(((0, .25), (.05, 1.18), (.12, 1.0), (D, .92), (D + .34, .02)), k)*(1 + .03*math.sin(t*70)); al = curva(((0, .8), (.05, 1.25), (.15, 1.0), (D, .85), (D + .34, 0)), k)
            for y in np.arange(.2, 17, .34): pon(P, C + Y1*y, 2*R*1.75*w, [2.6, 1.35, .38, .030*al], su=.5); pon(P, C + Y1*y, 2*R*1.02*w, [2.9, 1.9, .75, .055*al], su=.4); pon(P, C + Y1*y, 2*R*.48*w, [3.0, 2.6, 1.7, .11*al], su=.3)
            for j in range(12): a_ = 2*math.pi*j/12 + t*3.4; r = R*w*.98; q = C + np.array([math.cos(a_)*r, 0, math.sin(a_)*r]); [pon(P, q + Y1*(1.0 + 2.1*i), .26, [3.0, 2.0, .8, .16*al], 'trazo', dir=Y1, est=9) for i in range(7)]
        return listo(P), [], S
    env = lambda t: float(np.interp(t, [TC - .01, TC + .03, TC + .25, TC + D, TC + 1.1], [0, 1, .45, .30, 0]))
    def cam(t):
        a = cama(t, tg - .1, (-1.02, .015, 13.8, (0, 2.10, 1.45)), (-.92, -.030, 14.6, (0, 2.45, 1.60))); u = suave((t - t0 - .62)/.50); w = lin((t - TC)/1.9); return dict(giro=mz(a['giro'], -.98, u) + .08*w, altura=mz(a['altura'], .035, u) + .02*w, distancia=mz(a['distancia'], 17.6, u) - .9*suave(w), foco=a['foco']*(1 - u) + np.array([0, 2.45, 2.7])*u)
    return dict(dur=4.00, etq='Caída del sol', des='Golpea el piso y cae una columna de luz', titulo=False, apaga=.55, tramos=[(0, 'Idle_loop', 0), (t0, 'Caida_del_sol', 0), (t0 + A.T_SOL, 'Idle_loop', 0)], gatos=gatos, extra=extra, sombra=(2.2, 9.0), amb=alba(sol_a(-.94, 18), 7, -84),
                tiembla=lambda t: temblor(t, tg, .28, .12) + temblor(t, TC, .75, .30), cam=cam, brillo=lambda t: 1 + .22*env(t), defs=arma(*d))


V.TOMAS = TOMAS = [t_mordida, t_coletazo, t_embestida, t_lanzas, t_mirada, t_caida]; V.ORDEN = ORDEN = [0, 1, 2, 3, 4, 5]


# ------------------------------------------------------------------------------ sonido
def fuego_(d, g0=300, g1=1500): n = int(d*SR); r = SN.ruido(n); return SN.banda(r, g0, g1)*np.sin(np.pi*np.linspace(0, 1, n))**.7*(1 + .5*np.sign(SN.pasa(SN.ruido(n), 30)))
def sonido_toma(i, y, t0):
    e = TOMAS[i](); p = lambda x, t, g: SN.poner(y, x, t0 + t, g)
    if i == 0:
        c = .40; tm, ts = c + A.T_MOR_GOLPE, c + A.T_MOR_SUELTA; p(fx('animal_pantera', .58), .02, .45); p(fx('lince_rugido', .70), c + .16, .60); p(SN.soplo(.22, 500, 2400), tm - .18, .55); p(fx('hab_garras', .72), tm - .03, .70); p(fx('impacto_critico', .84), tm, .75); p(pum(58, .35, .11), tm, 1.0); p(fx('gato_herido'), tm + .06, .36)
        for q in range(5): p(fx('perro_sacudir', .60), tm + .12 + .16*q, .30); p(SN.soplo(.14, 300, 1300), tm + .10 + .115*q*1.35, .34); p(fx(f'paso_piedra_{q%3 + 1}', .7), tm + .14 + .15*q, .24)
        p(fx('animal_pantera', .66), tm + .10, .50); p(SN.soplo(.42, 400, 2200), ts - .10, .75); p(fx('gato_herido', 1.08), ts + .05, .34); p(fx('aterrizar', .9), ts + .79, .65); p(pum(62, .3, .09), ts + .79, .7); p(aliento(.7, 800), ts + .45, .14)
    if i == 1:
        c = .62; [p(fx('blandir_espada', 1 + .06*q), .10 + .21*q, .30) for q in range(4)]; p(fx('animal_pantera', .56), c + .02, .45); p(fx('salto', .7), c + .40, .55); p(fx('lince_rugido', .68), c + .38, .55); p(SN.soplo(.62, 260, 1500), c + .36, .95); p(fx('hab_fuego', .82), c + .40, .95); p(fuego_(.85), c + .42, .55)
        for q, h in enumerate((.53, .665, .755)): p(fx('impacto_contundente', .86 + .06*q), c + h, .72); p(pum(66 - 4*q, .28, .09), c + h, .70); p(fx('perro_herido' if q == 2 else 'gato_herido', 1.0 + .05*q), c + h + .05, .26); p(fx('aterrizar', .95), c + h + .86, .38)
        p(fx('aterrizar', .62), c + .95, .75); p(pum(52, .4, .12), c + .95, .8); p(aliento(.7, 800), c + 1.35, .14)
    if i == 2:
        [p(fx('hab_tierra', 1.25), TE0 + .14 + .16 + .40*q, .42) for q in (0, 1)]; [p(SN.soplo(.22, 300, 1400), TE0 + .14 + .18 + .40*q, .45) for q in (0, 1)]; p(fx('jabali_bufido', .70), TE0 + .48, .55); p(fx('animal_pantera', .5), TE0 + .10, .45); p(fx('hab_cargar', .8), TE0 + .45, .45)
        p(fx('jefe_rugido', 1.12), TE1 - .12, .75); p(fx('hab_fuego', .70), TE1 - .04, 1.0); p(pum(46, .6, .18), TE1, 1.1); p(SN.soplo(TE2 - TE1 + .3, 350, 1200), TE1, .60); p(fuego_(TE2 - TE1 + .7, 200, 1100), TE1, .55); n = 0
        for c in range(3):
            for l, f in sorted(FASE_COR.items(), key=lambda q: q[1]):
                t = TE1 + (c + f)*A.T_EMB
                if t < TE2: n += 1; p(fx(f'paso_piedra_{n%3 + 1}', .66 + .05*(n % 2)), t, .75); p(pum(56 + 4*(n % 3), .2, .06), t, .55)
        for q in (.36, .62, .88): p(fx('impacto_critico', .84), TE1 + q, .70); p(fx('impacto_contundente', .74), TE1 + q, .85); p(pum(50, .4, .13), TE1 + q, 1.0); p(fx('gato_herido' if q < .5 else 'perro_herido'), TE1 + q + .05, .30)
        p(fx('hab_tierra', .75), TE2 + .06, .80); n = int(.55*SR); p(SN.banda(SN.ruido(n), 400, 2600)*np.linspace(1, 0, n)**1.5, TE2 + .08, .50); p(SN.soplo(.45, 400, 1800), TE2 + .28, .50); p(fx('aterrizar', 1.05), TE2 + 1.05, .5); p(aliento(.5, 1000), TE2 + .72, .22)
    if i == 3:
        c = .20; p(fx('hab_luz', .8), c + .10, .55); p(fx('hab_cargar', .95), c + .30, .50); p(fx('animal_pantera', .54), c + .10, .40); [p(brillo_(.5, (1320 + 110*k, 1980 + 165*k)), c + .16 + .035*k, .075) for k in range(9)]
        for k, i_ in enumerate(A.ORDEN_LANZAS):
            L = A.LANZAS[i_]; g = 1.0 if i_ != 8 else 1.6; p(fx('disparo_arco', .88 + .03*(k % 3)), c + L['sale'] - .02, .50); p(SN.soplo(.24, 900, 4200), c + L['sale'], .38); p(fx('impacto_flecha', .72), c + L['cae'], .60); p(fx('impacto_magia', .90 + .04*(k % 3)), c + L['cae'], .42*g); p(pum(70 - 2*k, .24, .07), c + L['cae'], .52*g)
            if i_ != 8: p(fx('impacto_magia', 1.3), c + L['cae'] + .38, .20)
        t = c + A.LANZAS[8]['cae']; p(fx('impacto_critico', .8), t, .85); p(fx('hab_fuego', .9), t, .5); p(pum(44, .6, .18), t, 1.1); p(fx('gato_herido'), t + .06, .32); p(fx('perro_herido'), c + A.LANZAS[16]['cae'] + .05, .28); p(fx('aterrizar'), t + 1.0, .5); [p(brillo_(.45, (1760 + 90*k, 2640 + 120*k)), c + 2.66 + .09*k, .075) for k in range(5)]
    if i == 4:
        c = .15; a, b = c + A.MIR0, c + A.MIR1; p(fx('animal_pantera', .5), c + .05, .55); p(fx('hab_cargar', .85), c + .18, .75); n = int((A.MIR0 - .2)*SR); t = np.arange(n)/SR; p(np.sin(2*np.pi*np.cumsum(180 + 900*(t/t[-1])**2)/SR)*(t/t[-1])**1.5, c + .2, .16)
        n = int((b - a + .08)*SR); t = np.arange(n)/SR; z = np.zeros(n)
        for f, g in ((96, .6), (192.8, .5), (289, .35), (579, .22), (1160, .12), (2316, .06)): z += g*np.sign(np.sin(2*np.pi*f*t + 1.2*np.sin(2*np.pi*31*t)))
        z = SN.pasa(z, 2400)*(1 + .25*np.sin(2*np.pi*31*t))*np.minimum(1, t/.02)*np.minimum(1, (t[-1] - t)/.08); p(z, a, .30); p(fx('hab_electricidad', .75), a, .55); p(fx('hab_luz', .6), a, .5); p(pum(52, .4, .12), a, .9); p(fuego_(b - a + .3, 500, 3200), a, .40); p(fx('lince_rugido', .60), a - .04, .45)
        for q, u in enumerate(np.linspace(.04, .98, 11)): t = a + (b - a)*u + .46; p(fx('impacto_magia', .70 + .04*(q % 4)), t, .42); p(fx('hab_fuego', 1.1 + .05*(q % 3)), t, .32); p(pum(60 - 1.2*q, .34, .10), t, .72)
        p(fx('perro_herido'), a + .42, .30); p(fx('gato_herido', .95), a + .78, .30); p(fx('aterrizar'), a + 1.85, .4); p(fx('aterrizar', .9), a + 2.0, .4)
    if i == 5:
        c = .25; tg = c + A.T_SOL_GOLPE; TC = tg + .13; p(fx('animal_pantera', .52), c + .05, .5); p(aliento(.5, 1200), c + .28, .24); p(fx('jefe_rugido', .86), c + .72, 1.0); p(fx('hab_luz', .7), c + .5, .55); n = int((TC - c - .5)*SR); t = np.arange(n)/SR; p(sum(np.sin(2*np.pi*f*t*(1 + .06*t/t[-1])) for f in (220, 330, 440, 660))/4*(t/t[-1])**2, c + .5, .22)
        p(SN.soplo(.26, 300, 1800), tg - .24, .6); p(fx('impacto_contundente', .60), tg, 1.0); p(pum(48, .5, .16), tg, 1.1); p(fx('hab_tierra', .8), tg, .7)
        p(fx('impacto_critico', .66), TC, .9); p(fx('hab_fuego', .62), TC, 1.1); p(fx('hab_luz', .55), TC, .9); p(pum(36, 1.3, .45), TC, 1.5); n = int(1.5*SR); q = np.linspace(0, 1, n); p(SN.pasa(SN.ruido(n), 260)*(1 - q)**1.4, TC, 1.3); p(SN.banda(SN.ruido(n), 700, 4200)*np.minimum(1, q*40)*(1 - q)**2.2, TC, .60); t = np.arange(n)/SR; p(sum(np.sin(2*np.pi*f*t) for f in (146.8, 220, 293.7, 440, 587.3))/5*np.minimum(1, t/.03)*(1 - q)**1.5, TC, .50)
        p(fx('gato_herido'), TC + .08, .28); p(fx('perro_herido'), TC + .14, .26); [p(fx('aterrizar', .9 + .06*k), TC + 1.32 + .09*k, .42) for k in range(3)]; p(brillo_(1.8, (2349, 1760, 1480, 1174.7)), TC + .85, .12); p(aliento(.9, 700), TC + 1.25, .16)
V.sonido_toma = sonido_toma

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'prueba':
        r = V.Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; c = 2 if len(ims) > 1 else 1; o = Image.new('RGB', (W*c, H*((len(ims) + c - 1)//c)))
        for k, q in enumerate(ims): o.paste(q, ((k % c)*W, (k//c)*H))
        os.makedirs(OUT, exist_ok=True); o.save(a[3] if len(a) > 3 else f'{OUT}/prueba_{a[1]}.jpg', quality=90)
    elif a[0] == 'junta': V.junta(a[1])
    elif a[0] == 'sonido': V.sonido(a[1])
    else:
        for i in a: V.rodar(int(i))
