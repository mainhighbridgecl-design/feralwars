"""Videos del Halcón Piloto: uno con sus ataques y otro con su personalidad. La cámara sigue el vuelo sola y encuadra al halcón y al rival.

Uso: python3 herramientas/piloto_video.py tiempos                                   saca del .glb dónde y cuándo pega cada cosa (correrlo primero y cada vez que cambie el modelo)
     python3 herramientas/piloto_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]    cuadros chicos de cada escena
     python3 herramientas/piloto_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/piloto_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import json, math, os, subprocess, sys
import multiprocessing as mp
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'espectro_elementos')); RAIZ = os.path.dirname(AQUI)
from lamina_personaje import *
from prismas import V, uni
from shinobi_poses import ks as claves, sube, pulso, campana, lim, TAU
from shinobi_video import Sim, C, E, pega, Fx, humo, chispas, fogonazo, destello, CRECE, ORO_, ROJ_
from vfx import emisor, luz, halo
from piloto_campo import Aerodromo, cielo_claro
import estudio
def _rapido():
    """El mismo dibujo, sin recorrer entera la caja de los triángulos largos: en cada fila se saltan los puntos que quedan afuera. Es una copia aparte de la rutina de estudio.py, que no se toca."""
    if getattr(estudio, 'ya_rapido', False): return
    estudio.ya_rapido = True
    fila = 'for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f;'; assert estudio._C.count(fila) == 2
    nueva = """for(int y=y0;y<=y1;y++){ float py=y+.5f,l0=x0,l1=x1; { float e[3][2]; e[0][1]=(v[4]-v[7])*ia; e[0][0]=(v[3]*(v[7]-py)-v[6]*(v[4]-py))*ia; e[1][1]=(v[7]-v[1])*ia; e[1][0]=(v[6]*(v[1]-py)-v[0]*(v[7]-py))*ia; e[2][1]=-e[0][1]-e[1][1]; e[2][0]=1-e[0][0]-e[1][0];
      for(int q=0;q<3;q++){ if(e[q][1]>1e-7f) l0=mx(l0,-e[q][0]/e[q][1]-2.0f); else if(e[q][1]<-1e-7f) l1=mn(l1,-e[q][0]/e[q][1]+2.0f); } }
    for(int x=(int)l0;x<=(int)l1;x++){ float px=x+.5f;"""
    C = estudio._C.replace(fila, nueva); C = C.replace("if(z<Z[k]) Z[k]=z; } } }", "if(z<Z[k]) Z[k]=z; } } } }").replace("if(z>IZ[k]){IZ[k]=z;ID[k]=t;} } } }", "if(z>IZ[k]){IZ[k]=z;ID[k]=t;} } } } }"); estudio._C, estudio._lib.x = C, None
_rapido()
GLB = os.environ.get('HALCON', os.path.join(RAIZ, 'arte3d/pruebas/piloto/Halcon_piloto.glb')); REC = os.environ.get('RECLUTA', os.path.join(RAIZ, 'arte3d/pruebas/piloto/Recluta_del_halcon.glb')); OUT = os.environ.get('SALIDA', '/tmp/piloto_video'); W, H, FPS = 1280, 720, 30; TIEMPOS = os.path.join(OUT, 'tiempos.json'); T_ = {}; FOV = 30.0
POLVO_ = lambda a=.42: [[0, [.80, .80, .78, 0]], [.10, [.84, .83, .80, a]], [.5, [.88, .87, .84, a*.65]], [1, [.92, .91, .89, 0]]]
VAPOR = lambda a=.40: [[0, [.96, .98, 1, 0]], [.12, [.97, .99, 1, a]], [.5, [.98, .99, 1, a*.6]], [1, [1, 1, 1, 0]]]
CIEL_ = [[0, [.9, 1, 1, 1]], [.4, [.45, .85, 1, .9]], [1, [.2, .5, 1, 0]]]
def polvo(t, p, n=26, r=.25, v=(.8, 2.8), tam=(.22, .62), a=.40, **k): return emisor(nombre='polvo', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.80, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=POLVO_(a), giro=[-1, 1], suave=.18, **k)
def paja(t, p, n=14, f=1.0, dir=(0, .6, 1)): return emisor(nombre='paja', nodo='Mundo', pos=list(p), tex='trazo', add=False, ventana=[t, t + .04], una_vez=True, cantidad=n, vida=.8, radio=.05, vel=[.8*f, 3.0*f], dir=list(dir), abre=80, grav=[0, -5.0, 0], amort=1.8, alinear=True, estira=.05, est_max=3, tam=[.030, .055], rampa=[[0, [.98, .82, .36, 1]], [.8, [.92, .72, .28, 1]], [1, [.9, .7, .28, 0]]])
def plumitas(t, p, n=10, f=1.0): return emisor(nombre='plumitas', nodo='Mundo', pos=list(p), tex='trazo', add=False, ventana=[t, t + .04], una_vez=True, cantidad=n, vida=1.3, radio=.14, vel=[.5*f, 2.0*f], dir=[0, .8, .2], abre=100, grav=[0, -1.2, 0], amort=2.6, turb=.8, tam=[.05, .09], giro=[-4, 4], rampa=[[0, [.97, .98, 1, 1]], [.8, [.92, .95, 1, .9]], [1, [.9, .94, 1, 0]]])
def vapor(nodo, a, b, n=60, tam=(.10, .26), al=.30, vida=.55, pos=(0, 0, 0), **k): return emisor(nombre='vapor', nodo=nodo, pos=list(pos), tex='humo', add=False, ventana=[a, b], cantidad=n, vida=vida, radio=.03, vel=[0, .15], abre=180, tam=list(tam), curva=CRECE, rampa=VAPOR(al), giro=[-1, 1], suave=.12, **k)
def viento(a, b, p, dir, n=50, v=(3, 7), al=.30, radio=.35, tam=(.16, .40)): return emisor(nombre='viento', nodo='Mundo', pos=list(p), tex='humo', add=False, ventana=[a, b], cantidad=n, vida=.55, radio=radio, vel=list(v), dir=list(dir), abre=16, amort=1.6, tam=list(tam), curva=CRECE, rampa=VAPOR(al), giro=[-1, 1], suave=.2)

# ------------------------------------------------------------------------------ dónde y cuándo pega, y por dónde vuela: se lee del modelo ya animado
PUNTOS = ('Cabeza', 'Casco', 'Cadera', 'PieD', 'PieI', 'ManoD', 'ManoI', 'PunD7', 'PunI7', 'Cola'); PUNTOS_R = ('Cabeza', 'Torax', 'Cadera', 'PieD', 'PieI')
def _lee(L):
    a, b = Escena(GLB), Escena(REC); r = {}; ix = {q['name']: k for k, q in enumerate(a.nodos)}; ib = {q['name']: k for k, q in enumerate(b.nodos)}; es = [n for n in ix if n.startswith(('FxEstrella', 'FxOnda', 'FxPum', 'FxBum', 'FxPaf', 'FxCrac', 'FxToc', 'FxFiu', 'FxAu', 'FxEpa', 'FxAlerta'))]
    for c in L:
        antes = {}; G, S, P = [], [], []; N = int(round(a.duracion(c)*60)) + 1; Q, R = [], []
        for k in range(N):
            t = k/60; M = a.pose(c, t)
            if k % 2 == 0:
                Q.append([[round(float(x), 3) for x in M[ix[n]][:3, 3]] for n in PUNTOS if n in ix]); pc = M[ix['Paracaidas']]; pe = float(np.linalg.norm(pc[:3, 0]))
                if pe > .3: Q[-1] += [[round(float(pc[0, 3]) + a_, 3), round(float(pc[1, 3]) + b_*pe, 3), round(float(pc[2, 3]) + c_, 3)] for a_, b_, c_ in ((0, 1.85, 0), (0, 1.3, .9*pe), (0, 1.3, -.9*pe))]
                if c in b.anims: Mb = b.pose(c, t); R.append([[round(float(x), 3) for x in Mb[ib[n]][:3, 3]] for n in PUNTOS_R if n in ib] if np.linalg.norm(Mb[ib['Torax']][:3, 0]) > .1 else None)
            for n in es:
                m = M[ix[n]]; s = float(np.linalg.norm(m[:3, 0])); v = s > .06
                if v and not antes.get(n) and k > 0: (S if 'Onda' in n else G if 'Estrella' in n else P).append([round(t, 3), *(round(float(x), 3) for x in m[:3, 3]), round(s, 2)] + ([n] if 'Onda' not in n and 'Estrella' not in n else []))
                antes[n] = v
        r[c] = dict(golpes=G, suelo=S, dichos=P, dura=round(float(a.duracion(c)), 3), va=Q, riv=R)
    return r
def lee_eventos():
    L = sorted(Escena(GLB).anims, key=str); r = {}
    with mp.get_context('fork').Pool(4) as p: [r.update(q) for q in p.map(_lee, [L[i::12] for i in range(12)], 1)]
    return r
def tiempos():
    global T_
    if not T_: T_ = json.load(open(TIEMPOS))
    return T_
CALMOS = ('Te_vio', 'Saludo', 'Avioncito', 'Leccion_de_vuelo', 'Se_le_cayo_una_pluma', 'Se_peina', 'Lentes_de_aviador', 'Plan_de_vuelo')
def efectos(clip, T):
    """Polvo, vapor, plumas sueltas y chispas en el mismo cuadro de cada cosa."""
    f = Fx(); q = T[clip]; I = T['_pega'].get(clip, []); at = lambda t, n=0: q['va'][min(len(q['va']) - 1, int(t*30))][n]
    for t, x, y, z, s in q['golpes']:
        if clip in CALMOS or not any(abs(t - i) < .06 for i in I): continue
        k = .60 + .45*min(1.6, s/1.4); f += chispas(t, (x, y, z), int(26*k), .8 + .4*k, (0, .3, .4), 80); f += fogonazo(t, (x, y, z), .22 + .24*k, dura=.10); f += destello(t, (x, y, z), (1, .84, .60), .7*k, 1.4)
        if z > .3 and clip not in ('Golpe', 'Bloqueo', 'Golpe_fuerte', 'Muerte'): f += paja(t, (x, y, z), int(12*k), k)
        f += plumitas(t, (x, y, z), 6, .8)
    for t, x, y, z, s in q['suelo']: f += polvo(t, (x, 0, z), 22 + int(8*s), .20, (.8, 1.6 + .9*s))
    for t, x, z, n in POLVO.get(clip, ()): f += polvo(t, (x, 0, z), n, .10, (.4, 1.6), (.16, .42))
    puntas = lambda a, b, al=.22: [vapor(f'Pun{l}8', a, b, int(70*(b - a)) + 10, (.05, .15), al, .42) for l in 'DI']
    if clip == 'Picada_supersonica': f += puntas(1.5, 2.85) + [vapor('Cadera', 2.45, 2.92, 60, (.16, .44), .34, .5), polvo(2.94, (0, 0, 1.85), 60, .3, (2.0, 5.6), (.3, 1.0), .5), destello(2.92, (0, .95, 1.75), (.7, .9, 1), 2.4, 2.8, .25)]
    elif clip == 'Pasada_rasante': f += puntas(1.2, 2.9) + [emisor(nombre='rebufo', nodo='Cadera', pos=[0, -.55, 0], tex='humo', add=False, ventana=[1.75, 2.75], cantidad=110, vida=.6, radio=.20, vel=[.3, 1.3], dir=[0, 1, 0], abre=70, tam=[.20, .60], curva=CRECE, rampa=POLVO_(.42), giro=[-1, 1], suave=.2)]
    elif clip == 'Vendaval': f += [viento(a - .10, a + .16, (0, .85, .55), (0, .05, 1), 34, (4, 8), .30) for a in I[:5]] + [emisor(nombre='arrastra', nodo='Mundo', pos=[0, .05, 1.3], tex='humo', add=False, ventana=[.70, 2.3], cantidad=90, vida=.7, radio=.45, vel=[1.6, 4.2], dir=[0, .2, 1], abre=24, amort=1.4, tam=[.18, .5], curva=CRECE, rampa=POLVO_(.36), giro=[-1, 1], suave=.2)]
    elif clip == 'Frenada': f += puntas(.9, 1.6) + [viento(1.55, 1.80, (0, .8, 1.2), (0, -.1, 1), 40, (2, 5), .3)]
    elif clip == 'Cortina_de_humo': f += [emisor(nombre='cortina', nodo='Mundo', pos=[0, .5, .9], tex='humo', add=False, ventana=[I[0], I[0] + .5], cantidad=300, vida=2.0, radio=.60, vel=[.3, 2.0], abre=180, amort=2.4, tam=[.6, 1.5], curva=CRECE, rampa=[[0, [.80, .86, .92, 0]], [.08, [.86, .91, .96, .70]], [.7, [.90, .94, .98, .50]], [1, [.95, .97, 1, 0]]], giro=[-.6, .6], suave=.3), viento(2.75, 3.1, (0, 1.0, .5), (0, 0, 1), 30, (3, 6), .3)]
    elif clip == 'Desde_el_sol': f += puntas(1.6, 2.65) + [luz(nodo='Mundo', pos=[0, 3.2, -1.2], color=[1, .82, .45], energia=2.6, alcance=5.0, ventana=[1.1, 2.8], curva_t=[[1.1, 0], [1.6, 1], [2.6, .9], [2.8, 0]], parpadeo=.1), polvo(2.76, (0, 0, 1.7), 44, .3, (1.6, 4.6), (.3, .9), .45)]
    elif clip == 'Eyeccion': f += [emisor(nombre='cohete', nodo='Cadera', pos=[0, -.35, -.05], tex='humo', add=False, ventana=[I[0] - .02, I[0] + .55], cantidad=120, vida=.8, radio=.06, vel=[1.2, 3.0], dir=[0, -1, 0], abre=22, amort=1.6, tam=[.16, .60], curva=CRECE, rampa=POLVO_(.55), giro=[-1, 1], suave=.2), polvo(I[0], (0, 0, 0), 60, .25, (1.6, 5.0), (.3, .9), .5), chispas(I[0], (0, .25, 0), 50, 1.3, (0, -.2, 0), 100)]
    elif clip == 'Barrera_del_sonido': d = I[3]; f += puntas(.9, 2.3) + puntas(2.6, 3.4) + puntas(4.9, 6.1, .30) + [vapor('Cadera', 5.75, d, 90, (.20, .60), .40, .6), polvo(d + .02, (0, 0, 2.0), 130, .35, (2.6, 9.0), (.4, 1.5), .55), destello(d, (0, 1.0, 1.8), (.75, .92, 1), 5.0, 4.5, .40), chispas(d, (0, .9, 1.8), 120, 1.9, (0, .5, .5), 100, CIEL_), emisor(nombre='onda', nodo='Mundo', pos=[0, .9, 1.9], tex='humo', add=False, ventana=[d, d + .06], una_vez=True, cantidad=80, vida=.5, forma='anillo', anillo=[.4, .1], vel_radial=[6, 11], vel=[0, .4], abre=20, amort=1.4, tam=[.3, .9], curva=CRECE, rampa=VAPOR(.42), giro=[-1, 1], suave=.2)]
    elif clip == 'Tirabuzon': f += puntas(.9, 1.7, .26)
    elif clip == 'Tonel_y_aletazo': f += puntas(.7, 1.5, .24)
    elif clip == 'Victoria': f += [vapor('Cadera', 1.46, 4.1, 260, (.10, .26), .34, .9, (0, .1, -.1))]
    elif clip == 'Muerte': f += [polvo(5.42, (-.3, 0, -.55), 60, .7, (1.0, 3.4), (.3, .8), .45)]
    elif clip == 'Correr_loop': f += emisor(nombre='pasos', nodo='Mundo', pos=[0, .05, -.15], tex='humo', add=False, ventana=[0, 9], cantidad=40, vida=.55, radio=.10, dir=[0, .35, -1], abre=26, vel=[1.6, 3.4], amort=1.5, tam=[.12, .34], curva=CRECE, rampa=POLVO_(.30), giro=[-1, 1], suave=.2)
    return f.dic()
POLVO = dict(Se_peina=((1.70, .46, .34, 8),))

# ------------------------------------------------------------------------------ guion
class Auto:
    """Cámara que sigue el vuelo: giros = (segundo, giro, altura, aire); encuadra al halcón y al rival hasta `suelta`, con dmin de lo más cerca que se pone."""
    def __init__(s, *g, dmin=3.4, dmax=11.0, suelta=None, sube_=0.0, rapida=.20, alas=1.0, tomas=()):
        """tomas = ((segundo, 'dos' | 'solo' | 'golpe', giros, dmin, dmax), ...): cortes de cámara; solo sigue al halcón, golpe se queda con el rival y el halcón entra a cuadro."""
        s.tomas = tomas; s.g, s.dmin, s.dmax, s.suelta, s.sube_, s.rapida, s.alas = [(q[0], q[1:]) for q in g], dmin, dmax, suelta, sube_, rapida, alas
    def arma(s, q, I):
        va, ri = q['va'], q['riv']; n = len(va); To = [(0.0, 'dos', s.g, s.dmin, s.dmax)] + [(a, m, [(q_[0], q_[1:]) for q_ in g_], d1, d2) for a, m, g_, d1, d2 in s.tomas]; s.ini = [q_[0] for q_ in To]; cu = np.searchsorted(s.ini, np.arange(n)/30 + 1e-6, side='right') - 1; K = np.array([claves(i/30, *To[cu[i]][2]) for i in range(n)]); fin = s.suelta if s.suelta is not None else (I[-1] + .55 if I else 0); tv = math.tan(math.radians(FOV/2)); as_ = W/H; F = np.zeros((n, 3)); D = np.zeros(n)
        pes = np.array([1 - sube(i/30, fin, fin + .5) for i in range(n)])
        for i in range(n):
            g, al, ai = K[i]; g, al = math.radians(g), math.radians(al); o = np.array([math.sin(g)*math.cos(al), math.sin(al), math.cos(g)*math.cos(al)]); r = np.array([math.cos(g), 0, -math.sin(g)]); u = np.cross(o, r); P = np.array(va[i][:10], float); c0 = P[2]; P[5:9] = c0 + (P[5:9] - c0)*s.alas; P = np.concatenate([P, P[1:2] + [0, .24, 0], P[3:5] - [0, .04, 0]] + ([np.array(va[i][10:], float)] if len(va[i]) > 10 else []))
            mo = To[cu[i]][1]
            if mo == 'golpe' and ri and i < len(ri) and ri[i] is not None: Q = np.array(ri[i], float); Q = np.concatenate([Q, Q[:1] + [0, .26, 0], Q[3:] - [0, .06, 0]]); d = P - Q.mean(0); L = np.linalg.norm(d, axis=1, keepdims=True); P = np.concatenate([Q, Q.mean(0) + d*np.minimum(1, 1.75/np.maximum(L, 1e-6))])
            if mo == 'dos' and ri and i < len(ri) and ri[i] is not None and pes[i] > .01: Q = np.array(ri[i], float); Q = np.concatenate([Q, Q[:1] + [0, .26, 0], Q[3:] - [0, .06, 0]]); d = Q - c0; L = np.linalg.norm(d, axis=1, keepdims=True); Q = c0 + d*np.minimum(1, 3.6/np.maximum(L, 1e-6))*pes[i]; P = np.concatenate([P, Q])
            for d_ in q['dichos']:
                if mo != 'solo' and d_[0] - .08 <= i/30 <= d_[0] + .45: P = np.concatenate([P, np.array([d_[1:4]]) + [0, .16*d_[4], 0]])
            a, b, z = P @ r, P @ u, P @ o; ca, cb = (a.min() + a.max())/2, (b.min() + b.max())/2; F[i] = r*ca + u*cb + o*np.median(z); D[i] = max((np.abs(a - ca)/(tv*as_*.90) + z - np.median(z)).max(), (np.abs(b - cb)/(tv*.82) + z - np.median(z)).max())*ai
        for j, (_, _, _, d1, d2) in enumerate(To):
            q_ = cu == j
            if q_.any(): D[q_] = gaussian_filter1d(maximum_filter1d(np.clip(D[q_], d1, d2), 13, mode='nearest'), 7, mode='nearest'); F[q_] = gaussian_filter1d(F[q_], s.rapida*30, axis=0, mode='nearest')
        s.K, s.D, s.F, s.cu = K, D, F, cu
    def toma(s, t): return max(0, int(np.searchsorted(s.ini, t + 1e-6, side='right')) - 1)
    def en(s, t):
        x = max(0.0, min(len(s.D) - 1.001, t*30)); i = int(x); u = x - i; c = s.toma(t)
        if s.cu[i] != c: i, u = min(i + 1, len(s.D) - 1), 0.0
        elif s.cu[min(i + 1, len(s.D) - 1)] != c: u = 0.0
        m = lambda A: A[i]*(1 - u) + A[min(i + 1, len(A) - 1)]*u; k, d, f = m(s.K), m(s.D), m(s.F); return np.array([k[0], k[1], d, f[0], max(.42, f[1] + s.sube_), f[2]])
def guiones(T):
    I = T['_pega']; h = lambda c, i=0: I[c][i]; fin = lambda c: T[c]['dura'] - .02; gol = lambda c, *p, a=.010: [(h(c, i), a if i not in p else a*2.6) for i in range(len(I[c]))]
    def A_(txt, c, *g, le=(), gr=(), a=.010, t0=0.0, **k): return E(txt, c, fin(c), Auto(*g, **k), tiembla=gol(c, *gr, a=a), lento=[(h(c, i), d) for i, d in le])
    A = [
        E('El as del campamento: pelea desde el aire', 'Idle_loop', 2.7, C(0, 9, 4, 4.0, -.30, .80, 0), C(2.7, -22, 3, 3.5, -.26, .92, 0), titulo=True),
        E('¡Te vio! Baja la visera', 'Te_vio', fin('Te_vio'), C(0, -18, 4, 3.0, 0, .98, 0), C(.42, -16, 3, 2.3, 0, 1.12, .05, 'd'), C(1.0, -22, 3, 2.4, 0, 1.10, .05), C(1.4, -26, 4, 4.4, 0, 1.0, .1), C(2.7, -30, 5, 4.2, 0, 1.0, .1)),
        A_('Picada supersónica', 'Picada_supersonica', (0, -52, 4, 1), (1.4, -60, 2, 1), (2.5, -64, 5, .96), (3.4, -58, 7, 1), (5.8, -44, 6, 1), le=((0, .16),), gr=(0,), suelta=3.9, tomas=((1.30, 'solo', ((1.3, -30, -10, 1.15), (2.45, -44, -14, 1.1)), 3.4, 6), (2.45, 'golpe', ((2.45, -64, 4, 1), (3.5, -58, 7, 1)), 3.6, 6.4), (3.62, 'solo', ((3.6, -66, 2, 1.1), (4.8, -46, 5, 1), (5.8, -40, 5, 1)), 3.2, 6))),
        A_('Ráfaga de plumas', 'Rafaga_de_plumas', (0, -44, 5, 1), (1.2, -52, 5, 1), (2.6, -60, 6, 1), (3.4, -48, 6, 1)),
        A_('Garras: zarpazos sin tocar el piso', 'Garras', (0, -58, 5, 1), (1.0, -64, 5, .94), (2.5, -48, 6, 1), gr=(5,), le=((5, .12),)),
        A_('Pasada rasante', 'Pasada_rasante', (0, -48, 5, 1), (1.6, -62, 3, 1), (2.3, -70, 3, .95), (3.4, -78, 5, 1), (4.6, -64, 6, 1), le=((0, .12),), gr=(0,)),
        A_('Pluma teledirigida: la esquiva y vuelve', 'Pluma_teledirigida', (0, -44, 5, 1), (2.4, -58, 6, 1), (4.8, -46, 6, 1), gr=(2,), le=((2, .12),)),
        A_('Picoteo: se le para encima', 'Picoteo', (0, -56, 6, 1), (1.3, -62, 4, .92), (3.8, -46, 6, 1), gr=(7,)),
        A_('Tonel y aletazo', 'Tonel_y_aletazo', (0, -50, 5, 1), (1.2, -58, 4, .95), (2.9, -46, 6, 1), gr=(1,), le=((1, .12),)),
        A_('Rizo y patada', 'Rizo_y_patada', (0, -58, 4, 1), (.9, -66, 3, .96), (2.9, -48, 6, 1), gr=(0,), le=((0, .14),)),
        A_('Lo agarra, lo sube... y lo suelta', 'Agarra_y_suelta', (0, -52, 5, 1), (2.0, -60, 2, 1), (3.3, -64, 5, 1), (5.5, -46, 6, 1), gr=(1,), suelta=4.6),
        A_('Freno de aire: las garras primero', 'Frenada', (0, -50, 4, 1), (1.6, -64, 4, .96), (3.3, -50, 6, 1), gr=(0,), le=((0, .14),)),
        A_('Vendaval', 'Vendaval', (0, -44, 5, 1), (1.6, -58, 5, 1), (3.8, -46, 6, 1), gr=(5,)),
        A_('Aletazos: izquierda, derecha y hacia arriba', 'Aletazos', (0, -50, 5, 1), (1.2, -60, 5, .95), (2.9, -46, 6, 1), gr=(3,), le=((3, .12),)),
        A_('Tirabuzón', 'Tirabuzon', (0, -54, 5, 1), (1.4, -68, 3, .96), (3.8, -52, 6, 1), gr=(0,), le=((0, .12),)),
        A_('Cabezazo con casco', 'Cabezazo_de_casco', (0, -54, 5, 1), (1.1, -64, 4, .95), (3.1, -46, 6, 1), gr=(0,), le=((0, .12),)),
        A_('Cortina de humo... ¿dónde está?', 'Cortina_de_humo', (0, -44, 6, 1), (2.2, -52, 6, 1), (3.4, -62, 5, .96), (5.5, -48, 6, 1), gr=(2,), dmin=4.4),
        A_('Ataca desde el sol', 'Desde_el_sol', (0, -46, 4, 1), (1.6, -50, 0.6, 1), (2.7, -60, 5, .96), (4.9, -46, 6, 1), gr=(0,), le=((0, .14),), tomas=((1.15, 'solo', ((1.1, -44, -9, 1.2), (2.3, -52, -13, 1.15)), 3.6, 6), (2.30, 'golpe', ((2.3, -60, 4, 1), (3.3, -56, 6, 1), (4.9, -44, 6, 1)), 3.6, 7.2))),
        A_('Eyección: sale disparado y cae con todo', 'Eyeccion', (0, -46, 5, 1), (1.5, -54, 2, 1), (4.3, -58, 6, 1), (6.5, -42, 6, 1), gr=(0, 1), tomas=((1.32, 'solo', ((1.3, -40, -6, 1.1), (3.7, -58, 2, 1.06)), 3.6, 8), (3.72, 'golpe', ((3.7, -60, 4, 1), (5.0, -54, 6, 1)), 3.8, 6.4), (5.05, 'solo', ((5.0, -52, 5, 1), (6.6, -40, 5, 1)), 3.2, 6))),
        A_('BARRERA DEL SONIDO', 'Barrera_del_sonido', (0, -50, 4, 1), (2.3, -62, 3, 1), (3.4, -50, 3, 1), (4.6, -64, 3, 1), (5.6, -60, 1.5, 1), (6.3, -66, 6, 1), (8.5, -42, 5, 1), gr=(3,), a=.014, le=((3, .22),), suelta=7.0, tomas=((4.98, 'solo', ((4.9, -40, -8, 1.15), (5.9, -52, -14, 1.1)), 3.4, 6), (5.88, 'golpe', ((5.8, -66, 3, 1.1), (7.0, -58, 7, 1.1)), 5.4, 7.6), (7.0, 'solo', ((7.0, -52, 5, 1), (8.5, -40, 5, 1)), 3.2, 6))),
        E('Halcón Piloto, listo para despegar', 'Saludo', fin('Saludo'), C(0, -22, 4, 3.5, 0, .94, 0), C(.6, -18, 3, 2.5, 0, 1.06, .02), C(2.7, -12, 3, 2.35, 0, 1.08, .02), apaga=.5),
    ]
    B = [
        E('El mejor piloto de la selva. Pregúntenle a él', 'Idle_loop', 3.4, C(0, 11, 4, 4.0, -.30, .80, 0), C(3.4, -16, 3, 2.7, -.06, 1.06, .02), titulo=True),
        E('Sus lentes de galán', 'Lentes_de_aviador', fin('Lentes_de_aviador'), C(0, -14, 4, 3.0, 0, .96, 0), C(1.3, -10, 3, 2.3, 0, 1.08, .06), C(2.4, -16, 3, 3.0, 0, .96, .02), C(3.4, -8, 3, 2.2, 0, 1.10, .06), C(5.8, -14, 4, 2.8, 0, 1.0, .02)),
        E('Se le cayó UNA pluma', 'Se_le_cayo_una_pluma', fin('Se_le_cayo_una_pluma'), C(0, -26, 5, 3.6, .05, .82, .1), C(1.6, -22, 6, 3.5, .08, .72, .2), C(2.4, -20, 5, 2.9, .06, .98, .1, 'd'), C(3.4, -28, 7, 3.0, .10, .80, .22), C(4.4, -18, 5, 2.7, .08, .92, .18), C(5.6, -28, 7, 3.1, .10, .74, .25), C(6.7, -26, 5, 3.0, .06, .92, .1), C(7.4, -22, 4, 4.0, 0, .98, .05), C(8.5, -18, 4, 3.8, 0, .98, .05)),
        E('El avioncito que guarda desde polluelo', 'Avioncito', fin('Avioncito'), C(0, -20, 4, 3.4, 0, .94, 0), C(1.7, -28, 5, 2.7, 0, 1.0, .14), C(2.7, -30, 4, 3.1, .02, 1.06, .16), C(3.6, -26, 3, 4.8, .10, 1.30, .20), C(5.0, -20, 3, 4.6, 0, 1.28, .0), C(5.6, -12, 3, 3.0, 0, 1.12, .06, 'd'), C(6.6, -12, 3, 2.4, 0, 1.12, .06), C(7.6, -20, 5, 2.6, 0, .98, .08), C(8.9, -16, 4, 3.0, 0, .98, .02)),
        E('A escondidas le enseña a volar al Cabo Cascarón', 'Leccion_de_vuelo', fin('Leccion_de_vuelo'), C(0, -52, 7, 4.6, 0, .72, .40), C(2.0, -54, 7, 4.4, 0, .72, .42), C(3.4, -56, 9, 3.6, 0, .54, .55), C(4.6, -54, 7, 3.6, 0, .62, .50), C(5.6, -50, 6, 4.6, 0, .78, .42), C(7.0, -44, 4, 4.4, 0, 1.0, .35), C(8.1, -26, 4, 4.0, 0, 1.16, .08), C(8.8, -20, 4, 4.4, 0, 1.14, .05), C(10.3, -16, 4, 3.6, 0, 1.12, .05)),
        E('Hora de peinarse el copete', 'Se_peina', fin('Se_peina'), C(0, -10, 4, 3.4, .06, .90, .05), C(1.4, -6, 4, 3.6, .08, .92, .05), C(2.2, -4, 6, 3.9, .12, .66, .10), C(3.1, 0, 5, 2.6, .06, 1.06, .06), C(4.4, 2, 5, 3.0, .10, .90, .06), C(5.25, 0, 4, 2.2, .02, 1.16, .04, 'd'), C(6.4, -4, 5, 3.7, .10, .74, .05), C(7.2, -6, 4, 3.6, .04, 1.0, .05), C(8.7, -10, 4, 2.9, 0, 1.02, .02)),
        E('El mapa está al revés, piloto', 'Plan_de_vuelo', fin('Plan_de_vuelo'), C(0, -28, 10, 3.8, 0, .76, .2), C(1.0, -32, 16, 3.8, 0, .56, .36), C(3.0, -30, 17, 3.6, -.04, .56, .38), C(4.8, -26, 12, 3.7, 0, .66, .28), C(5.6, -24, 10, 3.6, 0, .70, .26), C(6.8, -28, 16, 3.6, 0, .56, .36), C(7.6, -22, 6, 3.1, 0, .88, .16), C(9.1, -18, 5, 3.1, 0, .92, .05)),
        E('En el piso camina como pato', 'Caminar_loop', 1.86, C(0, -64, 5, 3.8, 0, .74, 0), C(1.86, -36, 5, 3.5, 0, .76, 0), vel=.52),
        E('Corre para tomar vuelo', 'Correr_loop', 1.41, C(0, -80, 5, 4.4, 0, .80, 0), C(1.41, -44, 5, 4.0, 0, .80, 0), vel=2.3),
        E('Y en el aire no hay quien lo alcance', 'Planeo_loop', 3.6, C(0, -52, 24, 4.3, 0, 1.58, 0), C(1.7, -8, 34, 4.0, 0, 1.58, .05), C(2.7, 30, 14, 3.9, 0, 1.60, .05), C(3.6, 62, -9, 4.3, 0, 1.62, 0), vel=7.0),
        E('Le pegan fuerte: se recupera en el aire', 'Golpe_fuerte', fin('Golpe_fuerte'), Auto((0, -52, 5, 1), (2.3, -36, 5, 1), dmin=3.8), tiembla=[(.04, .022), (1.36, .010)]),
        E('Ve avioncitos', 'Aturdido_loop', 1.8, C(0, -20, 4, 2.9, 0, 1.04, 0), C(1.8, 6, 4, 2.7, 0, 1.06, 0)),
        E('Duerme en una pata, con la visera abajo', 'Duerme_loop', 4.4, C(0, -26, 4, 3.2, .04, .86, 0), C(4.4, 6, 5, 2.9, .04, .88, 0)),
        E('Gana y le escribe al cielo', 'Victoria', fin('Victoria'), C(0, -10, 3, 4.0, 0, .92, 0), C(1.2, -8, 1.5, 6.4, 0, 1.75, 0), C(3.9, 4, 1.5, 6.8, 0, 1.80, 0), C(4.9, 4, 2, 6.2, 0, 1.62, 0), C(5.8, 0, 2, 6.0, 0, 1.60, 0), C(7.3, -6, 2, 5.6, 0, 1.52, 0)),
        E('Una caída con mucho estilo', 'Muerte', fin('Muerte'), C(0, -34, 5, 3.6, 0, .88, 0), C(1.9, -26, 4, 2.9, 0, 1.0, 0), C(2.9, -30, 5, 3.3, 0, .90, 0), C(3.45, 44, 14, 4.2, 0, .40, -.35, 'd'), C(4.3, 42, 14, 3.8, .05, .48, -.45), C(4.7, 42, 11, 5.6, 0, 1.0, -.45), C(5.5, 40, 13, 4.8, -.10, .62, -.5), C(8.3, 34, 12, 4.2, -.02, .62, -.5), tiembla=[(.05, .014), (3.40, .026), (5.42, .010)], apaga=.7),
    ]
    return dict(ataques=A, vida=B)

# ------------------------------------------------------------------------------ rodaje
_CAMPO = None
def corre_z(q, dz): P = np.array(q[0], copy=True); P[..., 2] += dz; return (P, *q[1:])
class Rodaje:
    def __init__(s, video, i, e=None):
        """e: una toma suelta (para las láminas) en vez de una escena del guion."""
        global _CAMPO
        os.makedirs(OUT, exist_ok=True); s.T = tiempos(); s.i, s.e, s.a, s.b = i, e or guiones(s.T)[video][i], Escena(GLB), Escena(REC); s.st = Estudio(W, H, ss=2, R=2048); s.st.sin_sombra = .6; c = s.e['clip']
        s.riv = [q for q in [c] + [f'{c}__{k}' for k in (2, 3, 4)] if q in s.b.anims] if video == 'ataques' else []; s.dur = s.a.duracion(c); s.sim = Sim(s.a, efectos(c, s.T), fps=FPS); s.sim.fijar(c); s.sim.suelo = .010
        _CAMPO = _CAMPO or Aerodromo(); s.auto = s.e['cam'][0] if isinstance(s.e['cam'][0], Auto) else None
        if s.auto: s.auto.arma(s.T[c], s.T['_pega'].get(c, []))
        s.corre = s.e.get('vel', 0); ini = (s.auto.ini if s.auto else [0.0]) + [s.e['dur']]; s.fondos = []
        for a_, b_ in zip(ini, ini[1:]):          # cada toma esconde la utilería que le tapa la vista
            L = [s.cam(t)[0] for t in np.linspace(a_, b_ - .02, 9 if len(ini) < 3 else 7)]; g0 = float(np.median([math.degrees(q['giro']) for q in L])); ojos = [(camara(**q)[0], q['foco']) for q in L]
            s.fondos.append((g0, _CAMPO.tris(s.st, ojos, luz=LUZ_JUEGO, holgura=2.3) if not s.corre else [_CAMPO._t(s.st, k, LUZ_JUEGO) for k in range(len(_CAMPO.P))]))
        s.g0, s.fondo = s.fondos[0]
        p = letra(27, 600); t = f'{i + 1:02d}'; d = ImageDraw.Draw(Image.new('L', (4, 4))); w1, w2 = d.textlength(t, font=letra(24, 800)), d.textlength(s.e['texto'], font=p); w, h = int(w1 + w2 + 62), 48; k = 4; s.R = Image.new('RGBA', (w, h), (22, 34, 60, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=226); s.R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.R); d.text((22, h/2), t, font=letra(24, 800), fill=(*ORO, 255), anchor='lm'); d.text((22 + w1 + 16, h/2), s.e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R)
        T = Image.new('RGBA', (980, 74), (242, 238, 252, 0)); f = letra(48, 900)
        for dx, dy, col in ((2, 3, (16, 28, 54, 190)), (0, 0, (*CLARO, 255))): ImageDraw.Draw(T).text((2 + dx, 4 + dy), 'HALCÓN PILOTO', font=f, fill=col)
        s.Tt = np.array(T)
    def reloj(s, t):
        """Segundo del clip para el segundo t del video: en los golpes grandes el tiempo se estira un instante."""
        x = t
        for a, d in s.e.get('lento', ()):
            if x > a: x = a + max(.18*min(x - a, d), x - a - d*.82)
        return x
    def largo(s): return s.e['dur'] + sum(.82*d for _, d in s.e.get('lento', ()))
    def cam(s, t):
        v = s.auto.en(t) if s.auto else claves(t, *s.e['cam']); q = s.e.get('tiembla', []); q = [q] if isinstance(q, tuple) else q; dy = dx = 0.0
        for a, am in q:
            if t >= a: u = t - a; dy += am*math.exp(-8*u)*math.sin(u*70 + 1.3); dx += am*.7*math.exp(-8*u)*math.sin(u*57)
        return dict(giro=math.radians(v[0]), altura=math.radians(v[1]), distancia=v[2], foco=(v[3] + dx, v[4] + dy, v[5])), v[0]
    def cuadro(s, tv, letrero=True):
        e = s.e; t = s.reloj(tv); s.g0, s.fondo = s.fondos[s.auto.toma(t) if s.auto else 0]; tc = t % s.dur if e['clip'].endswith('_loop') else min(s.dur, max(0, t)); T = []; av = s.corre*t
        try: T.append(s.st.sobre_piso(s.st.triangulos(s.a, s.a.pose(e['clip'], tc), **LUZ_JUEGO)))
        except ValueError: pass          # en la cortina de humo desaparece de verdad
        for q in s.riv:
            try: T.append(s.st.sobre_piso(s.st.triangulos(s.b, s.b.pose(q, tc), **LUZ_JUEGO)))
            except ValueError: pass          # ese rival todavía no aparece
        c, g = s.cam(t); f = c['foco']; cm = camara(**c)
        if s.corre:          # el campo pasa de largo; lo que queda entre la cámara y él se esconde
            from piloto_campo import _tapa
            fo = []
            for k, q in enumerate(s.fondo):
                for vu in ((0, 24, -24) if k > 1 or s.corre > 4 else (0,)):
                    z0 = float(_CAMPO.P[k][1][2, 3]) - av + vu
                    if k > 1 and (not -17 < z0 < 17 or _tapa((_CAMPO.P[k][1][0, 3], 0, z0), cm[0], f, 1.6, 1.4)): continue
                    fo.append(corre_z(q, vu - av))
        else: fo = s.fondo
        P, pl = s.sim.particulas(t if not e['clip'].endswith('_loop') else tc); lejos = c['distancia'] > 5.2; U = s.st.dibujar(T + list(fo), cm, fov=FOV, amb=cielo_claro(s.g0), luces=s.sim.luces(t), particulas=P, planos=pl, corre=(0, av), centro=(f[0], max(.5, f[1]*.7), f[2]), radio=2.8 if c['distancia'] < 4.4 else (5.2 if lejos else 3.8), vineta=.20, glow=1.0); D = s.largo()
        if not letrero: return U
        if e.get('titulo'): pega(U, s.Tt, 32, 26, 1 - sube(tv, D - .45, D - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else sube(tv, -.05, .11))*(1 - sube(tv, D - .12, D)))
        if e.get('apaga') and tv > D - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - sube(tv, D - e['apaga'], D - .08)))
        return U

def cuadros_de(e): return int(round((e['dur'] + sum(.82*d for _, d in e.get('lento', ())))*FPS))
def _tramo(a):
    v, i, k0, k1_ = a; r = Rodaje(v, i); f = f'{OUT}/{v}_{i:02d}_{k0:04d}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
    for k in range(k0, k1_): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close(); p.wait(); return v, i, k0, f
def rodar(video, cuales=None, n=4, paso=30):
    G = guiones(tiempos())[video]; J = []; Aerodromo()
    for i in (cuales or range(len(G))): N = cuadros_de(G[i]); J += [(video, i, a, min(N, a + paso)) for a in range(0, N, paso)]
    R, falta = {}, {}
    for v, i, a, b in J: falta[i] = falta.get(i, 0) + 1
    with mp.get_context('fork').Pool(n) as p:
        for v, i, k0, f in p.imap_unordered(_tramo, J):
            R.setdefault(i, []).append((k0, f)); falta[i] -= 1
            if falta[i]: continue
            L = sorted(R[i]); l = f'{OUT}/{video}_{i:02d}.txt'; open(l, 'w').writelines(f"file '{f}'\n" for _, f in L); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', f'{OUT}/{video}_{i:02d}.mp4'], check=True); [os.remove(f) for _, f in L]; os.remove(l); print('lista', video, i, flush=True)
def _mira(a): v, i, ts, w, h = a; r = Rodaje(v, i); return i, [Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS) for t in ts]
def mirar(video, n, salida, cuales=None, w=480, h=270, tramos=None):
    G = guiones(tiempos())[video]; L = cuales or list(range(len(G))); J = []; Aerodromo()
    for i in L: D = cuadros_de(G[i])/FPS; a, b = tramos or (0, D); ts = [a + (b - a)*(k + .5)/n for k in range(n)]; J += [(video, i, ts[q::4], w, h) for q in range(4)] if len(L) < 3 else [(video, i, ts, w, h)]
    with mp.get_context('fork').Pool(4) as p: R = p.map(_mira, J, 1)
    if len(L) < 3: X = []; [X.extend(R[j*4 + q % 4][1][q//4] for q in range(n)) for j in range(len(L))]; ims = X
    else: ims = [im for _, q in R for im in q]
    c = 4 if len(L) < 3 else n; o = Image.new('RGB', (w*c, h*math.ceil(len(ims)/c)))
    for k, im in enumerate(ims): o.paste(im, ((k % c)*w, (k//c)*h))
    o.save(salida, quality=88)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'tiempos': import piloto_clips; os.makedirs(OUT, exist_ok=True); q = lee_eventos(); q['_pega'] = {k: list(v) for k, v in piloto_clips.estados().items()}; json.dump(q, open(TIEMPOS, 'w')); print({k: (len(v['golpes']), len(v['suelo'])) for k, v in q.items() if k != '_pega'})
    elif a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] != '-' else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import piloto_sonido; piloto_sonido.junta(a[1], a[2])
