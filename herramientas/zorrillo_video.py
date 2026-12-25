"""Videos del Zorrillo Granadero: uno con sus ataques y otro con su personalidad. En el de ataques, cada letrero dice el daño, el estado que pone
con su color y cuánto dura, y cómo se esquiva; sale de zorrillo_tabla.py. La cámara, el rodaje y las tomas son los del halcón (piloto_video.py).

Uso: python3 herramientas/zorrillo_video.py tiempos                                   saca del .glb dónde y cuándo pega cada cosa (correrlo primero y cada vez que cambie el modelo)
     python3 herramientas/zorrillo_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]
     python3 herramientas/zorrillo_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/zorrillo_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import piloto_video as PV
from piloto_video import *
from zorrillo_campo import Poligono, atardecer
import zorrillo_tabla as TB
GLB = os.environ.get('ZORRILLO', os.path.join(RAIZ, 'arte3d/pruebas/zorrillo/Zorrillo_granadero.glb')); REC = os.environ.get('RECLUTA', os.path.join(RAIZ, 'arte3d/pruebas/zorrillo/Recluta_del_zorrillo.glb')); OUT = os.environ.get('SALIDA', '/tmp/zorrillo_video'); TIEMPOS = os.path.join(OUT, 'tiempos.json')
PUNTOS = ('Cabeza', 'Casco', 'Cadera', 'PieD', 'PieI', 'ManoD', 'ManoI', 'Cola2', 'Cola4', 'Flor'); PUNTOS_R = PV.PUNTOS_R
HUM = lambda c, d, a: [[0, [*c, 0]], [.10, [*c, a]], [.5, [*d, a*.7]], [1, [*d, 0]]]
TIERRA = lambda a=.45: HUM((.46, .39, .28), (.62, .54, .42), a); VERDE = lambda a=.55: HUM((.42, .72, .16), (.62, .86, .34), a); LILA = lambda a=.55: HUM((.62, .40, .86), (.80, .66, .96), a); NEGRO_ = lambda a=.55: HUM((.16, .14, .14), (.34, .31, .32), a); BLANCO_ = lambda a=.5: HUM((.90, .92, .96), (.97, .98, 1), a)
FUEGO_ = [[0, [3.4, 2.6, 1.4, 0]], [.08, [3.2, 2.0, .7, .9]], [.35, [2.6, .9, .15, .8]], [.7, [1.2, .25, .05, .5]], [1, [.3, .06, .03, 0]]]
VER_ = [[0, [1.6, 3.2, .7, 1]], [.5, [.8, 2.4, .3, .9]], [1, [.3, 1.1, .1, 0]]]; LIL_ = [[0, [2.8, 1.8, 3.6, 1]], [.5, [1.7, .8, 3.0, .9]], [1, [.8, .3, 1.8, 0]]]

# ------------------------------------------------------------------------------ partículas
def polvo(t, p, n=26, r=.25, v=(.8, 2.8), tam=(.20, .58), a=.42, **k): return emisor(nombre='polvo', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.80, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=TIERRA(a), giro=[-1, 1], suave=.18, **k)
def terrones(t, p, n=14, f=1.0): return emisor(nombre='terrones', nodo='Mundo', pos=list(p), tex='gota', add=False, ventana=[t, t + .04], una_vez=True, cantidad=n, vida=.8, radio=.08, vel=[1.6*f, 4.0*f], dir=[0, 1, 0], abre=55, grav=[0, -9.0, 0], amort=.8, tam=[.03, .075], giro=[-5, 5], rampa=[[0, [.36, .29, .20, 1]], [.8, [.32, .26, .18, 1]], [1, [.3, .24, .17, 0]]])
def nube(t0, t1, p, r, rampa, n=60, vida=1.4, tam=(.45, 1.05), alto=.25, **k): return emisor(nombre='nube', nodo='Mundo', pos=[p[0], alto, p[2]], tex='humo', add=False, ventana=[t0, t1], cantidad=n, vida=vida, radio=r, vel=[.05, .30], abre=180, amort=1.0, grav=[0, .10, 0], tam=list(tam), curva=CRECE, rampa=rampa, giro=[-.7, .7], suave=.30, **k)
def boom(t, p, s=1.0, rampa=None, piso=True):
    """Una explosión: fogonazo, bola de fuego, humo, chispas y tierra."""
    o = fogonazo(t, p, .9*s, dura=.12) + [destello(t, p, (1, .72, .36), 2.6*s, 2.6*s, .26), emisor(nombre='bola', nodo='Mundo', pos=list(p), tex='humo', ventana=[t, t + .05], una_vez=True, cantidad=int(26*s), vida=.42, radio=.10*s, vel=[.6*s, 2.2*s], abre=180, amort=3.4, tam=[.24*s, .55*s], curva=CRECE, rampa=FUEGO_, giro=[-1, 1], suave=.2),
        humo(t + .03, p, int(24*s), .20*s, (.4, 1.6*s), (.30*s, .75*s), .50, .95, rampa=rampa or NEGRO_(.50)), chispas(t, p, int(36*s), .7 + .4*s, (0, 1, 0), 90)]
    return o + ([polvo(t, p, int(26*s), .20*s, (1.0*s, 3.2*s)), terrones(t, p, int(14*s), .8 + .3*s)] if piso else [])
def boca_(t, n=16, a=.42): return [emisor(nombre='boca', nodo='Arma', pos=BOCA, tex='humo', add=False, ventana=[t, t + .06], una_vez=True, cantidad=n, vida=.7, radio=.02, vel=[.3, 1.4], dir=[0, .25, 1], abre=30, amort=3.0, tam=[.10, .34], curva=CRECE, rampa=BLANCO_(a), giro=[-1, 1], suave=.12), luz(nodo='Arma', pos=BOCA, color=[1, .7, .35], energia=1.8, alcance=1.6, ventana=[t, t + .12], curva_t=[[t, 1], [t + .12, 0]])]
def estela(nodo, a, b, rampa=None, n=60, tam=(.06, .16)): return emisor(nombre='estela', nodo=nodo, pos=[0, 0, 0], sin_escala=True, tex='humo', add=False, ventana=[a, b], cantidad=n, vida=.45, radio=.02, vel=[0, .12], abre=180, tam=list(tam), curva=CRECE, rampa=rampa or BLANCO_(.34), giro=[-1, 1], suave=.10)
def llamas(t0, t1, p, caja, n=130, alto=1.0): return [emisor(nombre='llamas', nodo='Mundo', pos=list(p), tex='llama', ventana=[t0, t1], cantidad=n, vida=.60, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=10, vel=[.5*alto, 1.5*alto], tam=[.16, .36], curva=[[0, .5], [.3, 1], [1, .25]], rampa=FUEGO_, giro=[-.4, .4], suave=.12), emisor(nombre='humito', nodo='Mundo', pos=[p[0], p[1] + .5, p[2]], tex='humo', add=False, ventana=[t0 + .1, t1], cantidad=n//4, vida=1.0, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=12, vel=[.5, 1.2], tam=[.2, .5], curva=CRECE, rampa=NEGRO_(.28), giro=[-1, 1], suave=.2), luz(nodo='Mundo', pos=[p[0], .5, p[2]], color=[1, .55, .2], energia=1.7, alcance=2.6, ventana=[t0, t1], curva_t=[[t0, 0], [t0 + .15, 1], [t1 - .3, .9], [t1, 0]], parpadeo=.25)]
def aliento(t0, t1, n=26, rampa=None, dir=(0, .3, 1), pos=(0, .08, .40), nodo='Cabeza', v=(.3, .9), tam=(.05, .16)): return emisor(nombre='aliento', nodo=nodo, pos=list(pos), tex='humo', add=False, ventana=[t0, t1], cantidad=n, vida=.55, radio=.02, vel=list(v), dir=list(dir), abre=18, amort=2.4, tam=list(tam), curva=CRECE, rampa=rampa or BLANCO_(.35), giro=[-1, 1], suave=.1)
def espuma(t0, t1, nodo='Pecho', pos=(0, .04, .22), n=26, r=.14, vida=1.5): return emisor(nombre='espuma', nodo=nodo, pos=list(pos), tex='burbuja', add=False, ventana=[t0, t1], cantidad=n, vida=vida, radio=r, vel=[.08, .35], dir=[0, 1, .4], abre=70, amort=1.4, grav=[0, .12, 0], turb=.3, tam=[.03, .095], curva=[[0, .3], [.2, 1], [1, 1.1]], rampa=[[0, [1, 1, 1, 0]], [.1, [1, 1, 1, .95]], [.8, [.92, .97, 1, .8]], [1, [1, 1, 1, 0]]], suave=.05)
BOCA = [0, 0, .5]
def _boca():
    global BOCA
    try: import zorrillo_cuerpo, zorrillo; m = zorrillo.construir(False); P = m.piezas['Arma']['pivote']; BOCA = [float(x) for x in (np.asarray(m.arma['boca']) - np.asarray(P))]
    except Exception as e: print('boca', e)

# ------------------------------------------------------------------------------ dónde y cuándo pega: se lee del modelo ya animado
PAL = ('FxPum', 'FxBum', 'FxPaf', 'FxToc', 'FxFlop', 'FxPuaj', 'FxClic', 'FxEpa', 'FxAlerta')
def _lee(L):
    a, b = Escena(GLB), Escena(REC); r = {}; ix = {q['name']: k for k, q in enumerate(a.nodos)}; ib = {q['name']: k for k, q in enumerate(b.nodos)}; es = [n for n in ix if n.startswith(('FxEstrella', 'FxOnda', *PAL))]
    for c in L:
        antes = {}; G, S, P = [], [], []; N = int(round(a.duracion(c)*60)) + 1; Q, R = [], []
        for k in range(N):
            t = k/60; M = a.pose(c, t)
            if k % 2 == 0:
                Q.append([[round(float(x), 3) for x in M[ix[n]][:3, 3]] for n in PUNTOS])
                if c in b.anims: Mb = b.pose(c, t); R.append([[round(float(x), 3) for x in Mb[ib[n]][:3, 3]] for n in PUNTOS_R if n in ib] if np.linalg.norm(Mb[ib['Torax']][:3, 0]) > .1 else None)
            for n in es:
                m = M[ix[n]]; s = float(np.linalg.norm(m[:3, 0])); v = s > .06
                if v and not antes.get(n) and k > 0: (S if 'Onda' in n else G if 'Estrella' in n else P).append([round(t, 3), *(round(float(x), 3) for x in m[:3, 3]), round(s, 2)] + ([n] if 'Onda' not in n and 'Estrella' not in n else []))
                antes[n] = v
        r[c] = dict(golpes=G, suelo=S, dichos=P, dura=round(float(a.duracion(c)), 3), va=Q, riv=R)
    return r

def efectos(clip, T):
    """Humo, fuego, nubes de tufo y polvo en el mismo cuadro de cada cosa. Los efectos con forma están en el modelo; los que se deshacen, aquí."""
    f = Fx(); q = T[clip]; I = T['_pega'].get(clip, []); D = dict(Granadazo=3.0, Bomba_de_tufo=2.8, Chispazo=2.7, Bomba_de_cebolla=2.6, Huevo_podrido=2.5, Aji_picante=3.0, Mortero=3.1).get(clip, 3.0)
    for t, x, y, z, s in q['suelo']: f += polvo(t, (x, 0, z), 14 + int(8*s), .12 + .1*s, (.6, 1.4 + .8*s), (.16, .46))
    if clip == 'Granadazo': a, ha, b, hb = I; f += boca_(a) + boca_(b) + [estela('FxNar0', a, ha), estela('FxNar1', b, hb)] + boom(ha, (0, .45, 4.15), .8) + boom(hb, (0, .82, 2.8), .85, piso=False)
    elif clip == 'Bomba_de_tufo': a, h = I[:2]; P = (0, 0, D); f += boca_(a) + [estela('FxTufo', a, h, VERDE(.45)), humo(h, (0, .2, D), 44, .25, (.8, 2.6), (.35, .95), .6, 1.2, rampa=VERDE(.62)), nube(h, q['dura'] - .3, P, .72, VERDE(.42), 70), luz(nodo='Mundo', pos=[0, .7, D], color=[.5, 1, .25], energia=1.0, alcance=2.6, ventana=[h, q['dura']], curva_t=[[h, 0], [h + .2, 1], [q['dura'] - .4, .9], [q['dura'], 0]])]
    elif clip == 'Chispazo': h = I[1]; P = (0, .35, D); f += boca_(I[0]) + [nube(0, h + .05, (0, 0, D), .62, VERDE(.42), 70, 1.2), luz(nodo='Mundo', pos=[0, .6, D], color=[.5, 1, .25], energia=.9, alcance=2.4, ventana=[0, h])] + boom(h, P, 1.9) + [polvo(h, P, 60, .4, (2.4, 7.0), (.35, 1.1), .5), chispas(h, P, 90, 1.7, (0, .7, .2), 100)]
    elif clip == 'Bomba_de_cebolla': a, h = I[1:3]; f += [estela('FxCeb', a, h, LILA(.4)), humo(h, (0, .9, D - .1), 46, .22, (.8, 2.4), (.35, .9), .6, 1.2, rampa=LILA(.62)), chispas(h, (0, .9, D - .1), 40, .8, (0, .4, 0), 180, LIL_), nube(h, h + 1.6, (0, 0, D), .5, LILA(.30), 34, 1.2, alto=.9)]
    elif clip == 'Huevo_podrido': a, h = I[1:3]; f += [estela('FxHuevo', a, h)]; f += [emisor(nombre='clara', nodo='Mundo', pos=[0, .15, D], tex='gota', add=False, ventana=[h, h + .05], una_vez=True, cantidad=46, vida=.6, radio=.08, vel=[1.0, 3.4], dir=[0, 1, 0], abre=70, grav=[0, -8, 0], tam=[.05, .13], rampa=[[0, [1, .99, .94, 1]], [.8, [1, .97, .86, 1]], [1, [1, .96, .8, 0]]]), nube(h + .2, q['dura'] - .3, (0, 0, D), .5, HUM((.80, .78, .36), (.86, .86, .52), .20), 22, 1.4, (.3, .7))]
    elif clip == 'Aji_picante':
        a, h = I[:2]; zq = [g for g in q['golpes'] if g[4] > .3]; g_ = min(q['golpes'], key=lambda g: abs(g[0] - h)) if q['golpes'] else (h, 0, .2, 1.7, 1); z = g_[3]; f += boca_(a) + [estela('FxAji', a, h, HUM((.9, .4, .2), (.8, .5, .4), .4))] + boom(h, (0, .2, z), .9) + llamas(h + .05, q['dura'] - .5, (0, .08, z), (.95, .03, .14), 170)
        f += [emisor(nombre='prende', nodo='Mundo', pos=[0, .6, z + .3], tex='llama', ventana=[I[2] if len(I) > 2 else 2.7, (I[2] if len(I) > 2 else 2.7) + .3], cantidad=60, vida=.5, radio=.2, vel=[.3, 1.0], dir=[0, 1, 0], abre=30, tam=[.12, .26], rampa=FUEGO_)] if len(I) > 2 else []
    elif clip == 'Rafaga_del_tambor':
        for g in q['golpes']:
            if g[3] > 1.6 and g[4] > .4: f += boom(g[0], (g[1], max(.12, g[2]), g[3]), .62)
            elif g[3] < 1.2: f += boca_(g[0], 9, .34)
        f += [emisor(nombre='recalienta', nodo='Arma', pos=BOCA, tex='humo', add=False, ventana=[2.0, 4.6], cantidad=40, vida=1.1, radio=.02, vel=[.15, .5], dir=[0, 1, 0], abre=14, tam=[.05, .22], curva=CRECE, rampa=BLANCO_(.40), giro=[-1, 1], suave=.1)]
    elif clip == 'Mortero': a, b, c, ha, hb, hc, s0 = I; [f.__iadd__(boca_(t, 20)) for t in (a, b, c)]; f += [estela(f'FxNar{i}', t0, t1) for i, (t0, t1) in enumerate(((a, ha), (b, hb), (c, hc)))] + boom(ha, (0, .2, D), .85) + boom(hb, (.62, .2, D), .85) + boom(hc, (-.20, .3, D), 1.25) + [polvo(s0, (.2, 0, D + .5), 40, .3)]
    elif clip == 'Mina': up, s0 = I[3], I[5]; f += boom(up, (0, .12, 1.8), 1.0) + [polvo(s0, (0, 0, 1.9), 44, .35), emisor(nombre='sube', nodo='Mundo', pos=[0, .1, 1.8], tex='trazo', ventana=[up, up + 1.0], cantidad=60, vida=.5, radio=.35, vel=[1.6, 3.4], dir=[0, 1, 0], abre=6, alinear=True, estira=.08, tam=[.04, .08], rampa=[[0, [.6, 2.0, 2.6, .9]], [1, [.2, 1.0, 1.6, 0]]])]
    elif clip == 'Patada_a_la_granada': dr, a, h = I; f += [polvo(a, (.12, 0, .4), 14, .06, (.4, 1.4), (.1, .3)), estela('FxNar0', a, h, TIERRA(.4)), polvo(h + .45, (0, 0, 3.6), 22, .1)] + boom(h, (0, .25, 2.42), 1.05) + [emisor(nombre='frena', nodo='Mundo', pos=[0, .05, 3.4], tex='humo', add=False, ventana=[h + .05, h + .55], cantidad=60, vida=.6, radio=.25, vel=[.3, 1.2], dir=[0, .6, -1], abre=40, tam=[.14, .4], curva=CRECE, rampa=TIERRA(.4), giro=[-1, 1], suave=.15)]
    elif clip == 'Boleadoras': a, h, bo, s0 = I; f += boom(bo, (0, .42, 2.75), 1.05) + [polvo(s0, (0, 0, 3.3), 40, .3)] + [polvo(h + .56 + .30*i, (0, 0, 2.72), 12, .08, (.3, 1.0), (.1, .28)) for i in range(3)]
    elif clip == 'El_calcetin': s0, a, h = I; f += [emisor(nombre='peste', nodo='FxCalce', pos=[0, 0, 0], sin_escala=True, tex='humo', add=False, ventana=[a, q['dura']], cantidad=36, vida=.9, radio=.05, vel=[.05, .35], dir=[0, 1, 0], abre=60, tam=[.08, .26], curva=CRECE, rampa=VERDE(.40), giro=[-1, 1], suave=.1), emisor(nombre='peste2', nodo='Calce', pos=[0, 0, 0], sin_escala=True, tex='humo', add=False, ventana=[s0, a], cantidad=26, vida=.8, radio=.04, vel=[.05, .3], dir=[0, 1, 0], abre=60, tam=[.06, .20], curva=CRECE, rampa=VERDE(.38), giro=[-1, 1], suave=.1)]
    elif clip == 'Culatazo': a = I[0]; f += chispas(a, (.0, 1.02, .82), 34, 1.0, (0, .3, .6), 80) + destello(a, (0, 1.05, .9), (1, .84, .6), 1.4, 1.6) if False else [chispas(a, (.0, 1.02, .82), 34, 1.0, (0, .3, .6), 80), destello(a, (0, 1.05, .9), (1, .84, .6), 1.4, 1.6), polvo(a, (.14, 0, -.1), 12, .06, (.3, 1.0), (.1, .28))]
    elif clip == 'Coletazo': f += [emisor(nombre='barrida', nodo='Cadera', pos=[0, -.35, 0], tex='humo', add=False, ventana=[.95, 1.5], cantidad=150, vida=.6, forma='anillo', anillo=[.75, .12], vel_radial=[.6, 2.0], vel=[0, .3], tam=[.16, .46], curva=CRECE, rampa=TIERRA(.42), giro=[-1, 1], suave=.15), aliento(.98, 1.5, 40, VERDE(.4), (0, .2, -1), (0, 0, -.3), 'Cola4', (.1, .5), (.10, .3))]
    elif clip == 'Salto_cohete': a, s0 = I; f += boom(a, (.09, .15, .40), 1.35) + [emisor(nombre='cohete', nodo='Arma', pos=BOCA, tex='humo', add=False, ventana=[a, a + .55], cantidad=110, vida=.7, radio=.03, vel=[.8, 2.4], dir=[0, -1, .3], abre=20, amort=1.6, tam=[.12, .44], curva=CRECE, rampa=NEGRO_(.42), giro=[-1, 1], suave=.15), nube(a + .1, a + 1.0, (0, 0, .95), .25, NEGRO_(.40), 40, .8, (.25, .6), alto=.95), polvo(s0, (0, 0, -1.95), 34, .2)]
    elif clip == 'Trinchera': d1, d2, d3, sa, to, a, h, su = I; f += [x for t in (d1, d2, d3) for x in (terrones(t + .06, (.05, .10, .55), 16, .9), polvo(t + .04, (.05, 0, .55), 12, .08, (.3, 1.1), (.12, .34)))] + [polvo(sa, (0, 0, .62), 46, .4, (.8, 2.6)), polvo(to, (0, 0, .8), 10, .05, (.3, .9), (.1, .25))] + boca_(a) + [estela('FxNar0', a, h)] + boom(h, (0, .84, 2.8), .85, piso=False)
    elif clip == 'Cola_en_alto':
        p1, p2, p3, hs, so, h, ca = I; f += [polvo(t, (s*.13, 0, 0), 14, .06, (.4, 1.4), (.12, .34)) for t, s in ((p1, 1), (p2, -1), (p3, 1))]
        f += [emisor(nombre='chorro', nodo='Cola3', pos=[0, 0, 0], tex='humo', add=False, ventana=[so, so + .95], cantidad=230, vida=.95, radio=.12, vel=[2.6, 4.4], dir=[0, -.10, 1], abre=24, amort=.9, tam=[.26, .90], curva=CRECE, rampa=VERDE(.62), giro=[-1, 1], suave=.25), emisor(nombre='gotitas', nodo='Cola3', pos=[0, 0, 0], tex='gota', ventana=[so, so + .9], cantidad=120, vida=.7, radio=.08, vel=[3.0, 5.4], dir=[0, -.05, 1], abre=20, grav=[0, -1.5, 0], tam=[.03, .07], rampa=VER_), nube(so + .4, ca + 2.6, (0, 0, 2.3), .95, VERDE(.42), 110, 1.4, (.5, 1.2), alto=.5), luz(nodo='Mundo', pos=[0, .9, 2.0], color=[.5, 1, .25], energia=1.6, alcance=3.4, ventana=[so, ca + 2.4], curva_t=[[so, 0], [so + .3, 1], [ca + 1.6, .8], [ca + 2.4, 0]]), polvo(ca, (0, 0, -.4), 36, .3)]
    elif clip == 'Todo_el_cinturon':
        a, *H = I; sl = H.pop(); PO = ((-.92, 2.25), (.92, 2.18), (-.98, 3.32), (0, 1.78), (.96, 3.30), (0, 3.8)); RA = (None, VERDE(.6), LILA(.6), HUM((.96, .94, .80), (.98, .96, .86), .4), HUM((.8, .3, .15), (.5, .3, .28), .5), None)
        for i, (h, p) in enumerate(zip(H, PO)): f += boom(h, (p[0], .2, p[1]), .95, RA[i])
        f += [nube(H[1], H[1] + 2.4, (.92, 0, 2.18), .30, VERDE(.4), 34, 1.2, (.3, .7)), nube(H[2], H[2] + 1.8, (-.98, 0, 3.32), .30, LILA(.36), 30, 1.2, (.3, .7))] + llamas(H[4], H[4] + 2.2, (.96, .06, 3.30), (.26, .02, .26), 70) + [polvo(sl + .35, (0, 0, 2.6), 30, .3), aliento(5.3, 7.0, 14, None, (0, .2, 1))]
    # ------------------------------------------------------------------ la vida
    elif clip == 'Se_bana':
        f += [emisor(nombre='ducha', nodo='Mundo', pos=[0, 1.58, 0], tex='gota', add=False, ventana=[-1, 6.6], cantidad=220, vida=.55, forma='caja', caja=[.085, .01, .085], dir=[0, -1, 0], abre=5, vel=[1.6, 2.4], grav=[0, -5, 0], tam=[.030, .055], alinear=True, estira=.10, est_max=4, rampa=[[0, [.72, .90, 1, .95]], [.8, [.80, .94, 1, .85]], [1, [.9, .97, 1, 0]]]), emisor(nombre='salpica', nodo='Mundo', pos=[0, 1.12, .02], tex='gota', add=False, ventana=[-1, 6.7], cantidad=90, vida=.45, radio=.16, vel=[.5, 1.5], dir=[0, .8, .3], abre=80, grav=[0, -6, 0], tam=[.02, .045], rampa=[[0, [.85, .95, 1, .9]], [1, [.9, .97, 1, 0]]]),
              espuma(.2, 3.0, n=16, vida=1.0), espuma(4.2, 6.0, n=34, r=.20, vida=1.0), espuma(0, 7.6, 'Cabeza', (0, .30, .02), 14, .11, .9), espuma(0, 7.6, 'Mundo', (0, .04, .15), 16, .34, .9), aliento(3.86, 4.3, 26, VERDE(.4), (.6, .4, .3), (-.20, .06, .10), 'Pecho')]
    elif clip == 'Colonia': f += [emisor(nombre='pst', nodo='ManoD', pos=[0, 0, .05], sin_escala=True, tex='humo', add=False, ventana=[t, t + .14], cantidad=90, vida=.7, radio=.02, vel=[.4, 1.2], dir=d, abre=26, amort=2.4, tam=[.05, .20], curva=CRECE, rampa=HUM((.80, .70, .98), (.92, .88, 1), .5), giro=[-1, 1], suave=.1) for t, d in ((I[0], [-1, .3, 0]), (I[1], [1, .3, 0]), (I[2], [-1, .2, -.2]), (I[2] + .16, [-1, .2, -.2]), (I[2] + .32, [-1, .2, -.2]))] + [emisor(nombre='tufito', nodo='Pecho', pos=[0, .15, .1], tex='humo', add=False, ventana=[I[3] - .3, 5.6], cantidad=36, vida=1.3, radio=.30, vel=[.1, .4], dir=[0, 1, 0], abre=50, tam=[.12, .40], curva=CRECE, rampa=VERDE(.30), giro=[-1, 1], suave=.15)]
    elif clip == 'Estornudo': a = I[0]; f += [aliento(a, a + .10, 260, BLANCO_(.6), (0, -.1, 1), v=(1.4, 3.4), tam=(.08, .34)), emisor(nombre='puf', nodo='Cola0', pos=[0, 0, -.05], tex='humo', add=False, ventana=[a, a + .10], cantidad=340, vida=1.7, radio=.06, vel=[.5, 1.8], dir=[0, .3, -1], abre=50, amort=2.2, grav=[0, .22, 0], tam=[.18, .62], curva=CRECE, rampa=VERDE(.62), giro=[-1, 1], suave=.2)]
    elif clip == 'Limpia_a_Margarita': f += [aliento(I[0] - .02, I[0] + .22, 40, BLANCO_(.4), (-.2, -.3, 1))]
    elif clip == 'El_calcetin_formado': f += [emisor(nombre='peste', nodo='Calce', pos=[0, 0, 0], sin_escala=True, tex='humo', add=False, ventana=[0, 9], cantidad=24, vida=.9, radio=.05, vel=[.05, .30], dir=[0, 1, 0], abre=40, tam=[.06, .20], curva=CRECE, rampa=VERDE(.36), giro=[-1, 1], suave=.1)]
    elif clip == 'Malabares': f += [emisor(nombre='yema', nodo='Mundo', pos=[.16, .06, .62], tex='gota', add=False, ventana=[I[1] + .22, I[1] + .27], una_vez=True, cantidad=24, vida=.5, radio=.04, vel=[.6, 1.8], dir=[0, 1, 0], abre=70, grav=[0, -7, 0], tam=[.03, .08], rampa=[[0, [1, .97, .84, 1]], [1, [1, .9, .5, 0]]]), nube(I[1] + .3, 5.2, (.16, 0, .62), .14, HUM((.80, .78, .36), (.86, .86, .52), .30), 18, 1.2, (.14, .36), alto=.15)]
    elif clip == 'Victoria': f += boca_(I[0], 24) + [chispas(I[0] + .34, (.13, 2.15, .15), 40, .7, (0, .4, 0), 180, [[0, [4, 4, 3.6, 1]], [.5, [3.4, 2.6, 1.0, .9]], [1, [1.8, 1.0, .3, 0]]])]
    elif clip == 'Cuerpo_a_tierra': f += [polvo(I[1], (0, 0, .7), 44, .4, (.8, 2.8))]
    elif clip == 'Golpe_fuerte': f += [polvo(I[1], (0, 0, -.5), 34, .3)]
    elif clip == 'Muerte': f += [polvo(I[1], (0, 0, 0), 18, .15, (.4, 1.4)), polvo(I[2], (0, 0, .6), 46, .35, (.8, 2.8))]
    elif clip == 'Correr_loop': f += emisor(nombre='pasos', nodo='Mundo', pos=[0, .05, -.15], tex='humo', add=False, ventana=[-1, 9], cantidad=40, vida=.55, radio=.10, dir=[0, .35, -1], abre=26, vel=[1.6, 3.4], amort=1.5, tam=[.12, .34], curva=CRECE, rampa=TIERRA(.34), giro=[-1, 1], suave=.2)
    elif clip in ('Duerme_loop',): f += emisor(nombre='sueno', nodo='Cadera', pos=[0, .0, -.2], tex='humo', add=False, ventana=[-2, 9], cantidad=9, vida=1.6, radio=.05, dir=[0, 1, -.4], abre=30, vel=[.1, .3], tam=[.08, .26], curva=CRECE, rampa=VERDE(.30), giro=[-1, 1], suave=.1)
    if clip in ('Golpe', 'Bloqueo', 'Golpe_fuerte', 'Muerte'):
        for t, x, y, z, s in q['golpes'][:1]: f += chispas(t, (x, y, z), 20, .8, (0, .3, -.4), 80); f += fogonazo(t, (x, y, z), .30, dura=.10)
    return f.dic()

# ------------------------------------------------------------------------------ guion
def guiones(T):
    I = T['_pega']; h = lambda c, i=0: I[c][i]; fin = lambda c: T[c]['dura'] - .02
    def A_(c, *g, le=(), gr=(), a=.010, corta=0.0, t1=None, **k): k.setdefault('suelta', T[c]['dura'] - .5); return dict(E(TB.DE[c]['nombre'], c, t1 or fin(c) - corta, Auto(*g, **k), tiembla=[(h(c, i), a*2.4) for i in gr], lento=[(h(c, i), d) for i, d in le]), tabla=TB.DE[c])
    A = [
        E('El granadero del pelotón: pelea de lejos y el color avisa', 'Idle_loop', 3.0, C(0, 10, 4, 4.2, -.20, .78, 0), C(3.0, -20, 3, 3.4, -.14, .86, 0), titulo=True),
        E('Te vio', 'Te_vio', fin('Te_vio'), C(0, 16, 4, 3.2, 0, .84, 0), C(.50, 14, 3, 2.5, 0, .96, .05, 'd'), C(1.1, 12, 3, 2.7, 0, .88, .05), C(1.9, 2, 4, 3.0, 0, .82, .05), C(2.8, -14, 4, 3.3, 0, .80, .1)),
        A_('Granadazo', (0, -46, 6, 1), (1.6, -56, 6, 1), (3.4, -44, 6, 1), gr=(3,)),
        A_('Bomba_de_tufo', (0, -46, 7, 1), (1.9, -58, 8, 1), (4.8, -42, 8, 1), t1=4.4, tomas=((2.62, 'golpe', ((2.62, -112, 7, 1), (9, -100, 7, 1)), 3.4, 6.0),)),
        A_('Chispazo', (0, -50, 7, 1), (1.9, -60, 8, 1), (4.4, -44, 7, 1), gr=(1,), a=.014, le=((1, .16),)),
        A_('Bomba_de_cebolla', (0, -36, 6, 1), (1.6, -52, 6, 1), (5.0, -42, 7, 1), t1=4.5, tomas=((2.75, 'golpe', ((2.75, -116, 6, 1), (9, -104, 6, 1)), 3.4, 6.0),)),
        A_('Huevo_podrido', (0, -40, 7, 1), (1.8, -54, 9, 1), (5.2, -40, 9, 1), t1=4.6, tomas=((2.35, 'golpe', ((2.35, -114, 9, 1), (9, -102, 9, 1)), 3.4, 6.0),)),
        A_('Aji_picante', (0, -44, 7, 1), (1.1, -58, 8, 1), (4.6, -52, 9, 1), t1=4.3),
        A_('Rafaga_del_tambor', (0, -44, 6, 1), (1.8, -56, 6, 1), (3.2, -52, 6, 1), (5.6, -72, 6, 1), gr=(1, 3), a=.006, t1=5.2),
        A_('Mortero', (0, -40, 7, 1), (1.8, -54, 9, 1), (3.1, -60, 9, 1), (5.4, -46, 8, 1), gr=(5,), le=((5, .12),), t1=4.9, tomas=((3.0, 'golpe', ((3.0, -72, 8, 1), (9, -60, 8, 1)), 3.8, 6.5),)),
        A_('Mina', (0, -40, 7, 1), (2.6, -56, 7, 1), (3.4, -62, 4, 1), (5.4, -46, 7, 1), gr=(3,), le=((3, .14),), t1=5.0),
        A_('Patada_a_la_granada', (0, -52, 5, 1), (.9, -58, 5, .96), (2.0, -62, 6, 1), (3.8, -46, 6, 1), gr=(2,), le=((1, .10),), t1=3.3, tomas=((1.24, 'golpe', ((1.24, -74, 6, 1), (9, -64, 6, 1)), 4.0, 7.0),)),
        A_('Boleadoras', (0, -28, 6, 1), (1.3, -46, 6, 1), (3.0, -58, 6, 1), (5.0, -46, 7, 1), gr=(2,), t1=4.6, tomas=((1.86, 'golpe', ((1.86, -108, 6, 1), (5, -92, 6, 1)), 3.4, 6.0),)),
        A_('El_calcetin', (0, -24, 5, 1), (1.6, -44, 5, 1), (5.4, -40, 6, 1), t1=4.9, tomas=((2.55, 'golpe', ((2.55, -108, 5, 1), (9, -98, 5, 1)), 3.0, 5.5),)),
        A_('Culatazo', (0, -52, 5, 1), (.8, -62, 5, .96), (3.0, -44, 6, 1), gr=(0,), le=((0, .16),), dmin=3.0),
        A_('Coletazo', (0, -38, 14, 1), (1.1, -44, 18, 1), (3.4, -30, 10, 1), gr=(1,), le=((0, .10),)),
        A_('Salto_cohete', (0, -56, 6, 1), (1.0, -62, 5, 1), (3.8, -50, 6, 1), gr=(0,), le=((0, .14),)),
        A_('Trinchera', (0, -36, 9, 1), (1.4, -42, 10, 1), (3.6, -46, 9, 1), (6.4, -30, 12, 1), t1=6.1),
        A_('Cola_en_alto', (0, -40, 6, 1), (1.3, -48, 6, 1), (2.8, -54, 7, 1), (4.4, -42, 8, 1), (7.6, -30, 6, 1), gr=(4,), le=((4, .16),), tomas=((5.05, 'solo', ((5.0, -88, 4, 1), (7.6, -70, 4, 1)), 2.9, 4.5),)),
        A_('Todo_el_cinturon', (0, -34, 9, 1), (1.1, -40, 11, 1), (2.6, -50, 13, 1), (4.3, -42, 11, 1), (7.2, -30, 9, 1), gr=(1, 6), a=.012, tomas=((5.0, 'solo', ((5.0, -20, 5, 1), (7.2, -8, 5, 1)), 2.8, 4.5),)),
        E('Zorrillo Granadero, a la orden... desde allá, por favor', 'Saludo', fin('Saludo'), C(0, 16, 4, 3.4, 0, .84, 0), C(.6, 14, 3, 2.6, 0, .94, .02), C(3.0, 10, 3, 2.5, 0, .94, .02), apaga=.5),
    ]
    B = [
        E('El soldado más dulce del pelotón. Pero de lejos', 'Idle_loop', 3.6, C(0, 14, 4, 4.2, -.22, .78, 0), C(3.6, -10, 3, 2.7, -.04, .92, .02), titulo=True),
        E('Todas las mañanas se baña', 'Se_bana', fin('Se_bana'), C(0, 18, 4, 5.0, .05, .98, 0), C(2.3, 12, 4, 3.6, .05, .84, .05), C(3.3, 6, 4, 2.9, .02, .90, .05), C(3.95, 8, 3, 2.7, 0, .96, .05, 'd'), C(5.6, 16, 4, 3.5, .08, .80, .05), C(6.2, 10, 3, 2.9, 0, .92, .05), C(7.6, 14, 4, 4.0, .08, .80, .05)),
        E('Se echa colonia. Hasta la margarita se rinde', 'Colonia', fin('Colonia'), C(0, 14, 4, 3.3, 0, .82, .05), C(1.0, 18, 3, 2.7, 0, .90, .08), C(2.4, 8, 3, 3.0, 0, .86, .05), C(3.0, 6, 3, 2.7, 0, 1.14, .06, 'd'), C(4.2, 10, 3, 2.6, 0, 1.12, .06), C(5.8, 14, 3, 2.9, 0, .96, .05)),
        E('A la hora del rancho siempre guarda un puesto', 'Puesto_guardado', fin('Puesto_guardado'), C(0, 12, 9, 4.4, 0, .50, .25), C(1.6, 18, 10, 3.5, .08, .44, .30), C(3.2, 8, 8, 3.5, 0, .54, .22), C(4.6, 4, 7, 3.1, 0, .62, .18), C(6.2, 6, 8, 3.4, .10, .56, .22), C(6.75, 14, 10, 3.8, .14, .48, .30, 'd'), C(7.7, 10, 8, 3.0, .08, .54, .25), C(8.8, 8, 7, 2.9, .06, .58, .22), C(11.0, 14, 8, 3.8, .04, .52, .25)),
        E('La foto del pelotón: él es el de la esquina', 'La_foto', fin('La_foto'), C(0, 14, 4, 3.3, 0, .82, .05), C(1.6, 10, 4, 2.6, 0, .92, .08), C(3.4, 12, 4, 2.7, 0, .90, .10), C(4.0, 4, 4, 1.75, .02, .78, .22, 'd'), C(5.0, 2, 4, 1.8, .02, .82, .20), C(5.8, 6, 4, 2.6, -.02, 1.02, .10), C(7.4, 12, 4, 3.0, 0, 1.04, .05)),
        E('Margarita, su lanzagranadas', 'Limpia_a_Margarita', fin('Limpia_a_Margarita'), C(0, 16, 4, 3.0, 0, .80, .08), C(2.8, 6, 4, 2.6, .02, .82, .12), C(4.1, 10, 3, 2.7, .02, 1.04, .10), C(5.6, 14, 3, 3.0, 0, 1.06, .05)),
        E('Malabares con tres granadas', 'Malabares', fin('Malabares'), C(0, 14, 4, 3.6, 0, .86, .05), C(2.6, 6, 4, 3.4, 0, .92, .05), C(3.1, 10, 9, 4.0, .06, .52, .25, 'd'), C(3.9, 12, 8, 3.7, .05, .56, .20), C(5.4, 14, 5, 3.0, 0, .84, .08)),
        E('El calcetín ya se forma solo', 'El_calcetin_formado', fin('El_calcetin_formado'), C(0, 10, 5, 3.3, .06, .78, .10), C(1.3, 6, 9, 3.4, .12, .58, .25), C(2.7, 10, 8, 3.5, .10, .62, .20), C(4.2, 14, 8, 3.2, .10, .62, .22), C(5.6, 16, 7, 3.4, .06, .70, .15)),
        E('Fue Mechita', 'Estornudo', fin('Estornudo'), C(0, 16, 4, 3.0, 0, .86, .05), C(1.6, 12, 3, 2.5, 0, .96, .05), C(1.74, 26, 5, 4.1, 0, .98, -.05, 'd'), C(2.5, 24, 5, 3.9, 0, 1.00, 0), C(3.0, 12, 3, 2.4, 0, 1.04, .05), C(5.0, 8, 3, 2.4, 0, 1.02, .05), tiembla=[(1.72, .02)]),
        E('Marcha', 'Caminar_loop', 1.68, C(0, -58, 5, 3.6, 0, .74, 0), C(1.68, -32, 5, 3.3, 0, .76, 0), vel=.67),
        E('Corre con la cola al viento', 'Correr_loop', 1.5, C(0, -74, 5, 4.2, 0, .78, 0), C(1.5, -46, 5, 3.8, 0, .78, 0), vel=2.4),
        E('Y retrocede sin dejar de apuntar', 'Retirada_loop', 1.52, C(0, -34, 5, 3.6, 0, .76, 0), C(1.52, -58, 5, 3.8, 0, .76, 0), vel=-.68),
        E('¡Granada!', 'Cuerpo_a_tierra', fin('Cuerpo_a_tierra'), C(0, -30, 5, 3.2, 0, .82, .10), C(.5, -34, 5, 3.3, 0, .82, .15), C(1.0, -42, 12, 3.8, 0, .40, .55, 'd'), C(2.0, -36, 11, 3.5, 0, .38, .60), C(2.05, 0, 2, 2.7, 0, .36, .90, 'd'), C(2.95, 6, 3, 2.9, 0, .40, .80), C(3.45, 0, 5, 3.4, 0, .66, .25), C(4.6, -8, 5, 3.1, 0, .82, .05), tiembla=[(.98, .018)]),
        E('Le pegan fuerte y vuelve a su puesto', 'Golpe_fuerte', fin('Golpe_fuerte'), C(0, -46, 5, 3.6, 0, .74, 0), C(.6, -42, 7, 3.7, 0, .56, -.25), C(2.6, -30, 5, 3.4, 0, .74, 0), tiembla=[(.04, .02), (.58, .012)]),
        E('Mareado', 'Aturdido_loop', 1.8, C(0, -6, 4, 2.9, 0, .94, 0), C(1.8, 16, 4, 2.7, 0, .96, 0)),
        E('Duerme abrazado a su cola', 'Duerme_loop', 4.4, C(0, -20, 8, 3.2, .04, .54, 0), C(4.4, 14, 8, 2.8, .04, .56, 0)),
        E('Gana, y abre los brazos por si acaso', 'Victoria', fin('Victoria'), C(0, 10, 3, 3.4, 0, .82, 0), C(.95, 8, 1, 4.6, .05, 1.16, 0, 'd'), C(2.8, 10, 2, 4.4, 0, 1.06, 0), C(3.3, 8, 3, 3.3, 0, .90, 0), C(4.2, 8, 3, 2.8, 0, .96, 0), C(4.9, 6, 3, 2.1, 0, 1.06, .08), C(6.6, 10, 3, 2.6, 0, 1.04, .05)),
        E('Hasta la bandera blanca huele a flor', 'Muerte', fin('Muerte'), C(0, -34, 5, 3.4, 0, .78, 0), C(1.3, -30, 5, 3.0, 0, .70, 0), C(2.6, -40, 4, 2.7, 0, .78, .02), C(3.4, -54, 6, 3.4, 0, .62, .15), C(3.7, -64, 9, 3.9, 0, .56, .25, 'd'), C(5.2, -62, 9, 4.2, 0, .66, .25), C(7.0, -56, 9, 3.8, 0, .60, .25), tiembla=[(.05, .014), (3.55, .022)], apaga=.7),
    ]
    for e_, g_ in zip(B, (0, 62, 196, 118, 304, 236, 150, 40, 330, 0, 0, 0, 20, 0, 180, 270, 100, 0)): e_['campo'] = g_
    return dict(ataques=A, vida=B)

# ------------------------------------------------------------------------------ rodaje: el del halcón, con el letrero que explica el ataque
def etiqueta(i, e):
    """Número y nombre; si es un ataque, su daño, una ficha por estado con su color y cómo se esquiva."""
    k = 3; tb = e.get('tabla'); p, pn = letra(27*k, 650), letra(24*k, 800); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); L = lambda t, f: d0.textlength(t, font=f); num = f'{i + 1:02d}' if not tb else f"{[q['clip'] for q in TB.ATAQUES].index(tb['clip']) + 1:02d}"
    if not tb:
        w, h = int(L(num, pn) + L(e['texto'], p) + 62*k), 48*k; I = Image.new('RGBA', (w, h), (40, 28, 62, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h//2, fill=228); I.putalpha(m); d = ImageDraw.Draw(I); d.text((22*k, h/2), num, font=pn, fill=(*ORO, 255), anchor='lm'); d.text((22*k + L(num, pn) + 16*k, h/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
    pf, pq, pd = letra(21*k, 750), letra(20*k, 600), letra(21*k, 700); da = '' if not tb['danio'] else (f"{tb['golpes']} de " if tb['golpes'] > 1 else '') + TB.num(tb['danio']) + (f" + {TB.num(tb['extra'])}" if tb['extra'] and tb['golpes'] == 1 else '') + ' × ATQ'; F = [(TB.texto_estado(q), TB.color(q)) for q in tb['estados']] or [('Se cubre 60 % por 5 s', '#cdbb8a') if tb['clip'] == 'Trinchera' else ('Solo daño', '#cfc8dc')]; esq = 'Esquiva: ' + tb['esquiva']
    w1 = L(num, pn) + 16*k + L(tb['nombre'], p) + (L(da, pd) + 26*k if da else 0); w2 = sum(L(t, pf) + 40*k for t, _ in F) + 9*k*(len(F) - 1); w3 = L(esq, pq); w, h = int(max(w1, w2, w3) + 46*k), 124*k; I = Image.new('RGBA', (w, h), (40, 28, 62, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22*k, fill=230); I.putalpha(m); d = ImageDraw.Draw(I); x = 22*k
    d.text((x, 25*k), num, font=pn, fill=(*ORO, 255), anchor='lm'); x += L(num, pn) + 16*k; d.text((x, 25*k), tb['nombre'], font=p, fill=(*CLARO, 255), anchor='lm'); x += L(tb['nombre'], p) + 26*k; da and d.text((x, 25*k), da, font=pd, fill=(255, 214, 150, 255), anchor='lm'); x = 20*k
    for t, c in F: c = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)); a = L(t, pf) + 40*k; d.rounded_rectangle((x, 45*k, x + a, 78*k), 16*k, fill=(*c, 255)); d.ellipse((x + 11*k, 57*k, x + 20*k, 66*k), fill=(40, 28, 62, 255)); d.text((x + 28*k, 61.5*k), t, font=pf, fill=(36, 24, 54, 255), anchor='lm'); x += a + 9*k
    d.text((22*k, 101*k), esq, font=pq, fill=(226, 218, 240, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
class Rodaje(PV.Rodaje):
    def __init__(s, video, i, e=None):
        PV._CAMPO = PV._CAMPO or Poligono(); PV._CAMPO.gira((e or guiones(tiempos())[video][i]).get('campo', 0)); super().__init__(video, i, e); s.R = etiqueta(i, s.e); T = Image.new('RGBA', (1000, 74), (242, 238, 252, 0)); f = letra(48, 900)
        for dx, dy, col in ((2, 3, (44, 26, 70, 200)), (0, 0, (*CLARO, 255))): ImageDraw.Draw(T).text((2 + dx, 4 + dy), 'ZORRILLO GRANADERO', font=f, fill=col)
        s.Tt = np.array(T)
_sim = PV.Rodaje.cuadro
for k_, v_ in dict(GLB=GLB, REC=REC, OUT=OUT, TIEMPOS=TIEMPOS, _lee=_lee, efectos=efectos, guiones=guiones, Aerodromo=Poligono, cielo_claro=atardecer, Rodaje=Rodaje).items(): setattr(PV, k_, v_)
rodar, mirar, tiempos, lee_eventos = PV.rodar, PV.mirar, PV.tiempos, PV.lee_eventos
def _pon_boca():
    global BOCA
    if os.path.exists(TIEMPOS): BOCA = json.load(open(TIEMPOS)).get('_boca', BOCA)
_pon_boca()
if __name__ == '__main__':
    sys.modules['zorrillo_video'] = sys.modules['__main__']; a = sys.argv[1:]
    if a[0] == 'tiempos':
        import zorrillo_clips; os.makedirs(OUT, exist_ok=True); _boca(); q = lee_eventos(); q['_pega'] = {k: list(v) for k, v in zorrillo_clips.estados().items()}; q['_boca'] = BOCA; json.dump(q, open(TIEMPOS, 'w')); print({k: (len(v['golpes']), len(v['suelo'])) for k, v in q.items() if k[0] != '_'}, BOCA)
    elif a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] != '-' else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import zorrillo_sonido; zorrillo_sonido.junta(a[1], a[2])
