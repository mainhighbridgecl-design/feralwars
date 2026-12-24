"""Videos de la Hiena Carroñera: uno con sus ataques y otro con su personalidad. Todo va a 120 pulsos por minuto: cada escena dura compases enteros (2
segundos) y el golpe cae siempre en el primer tiempo de un compás, así la música pega junto con ella sin correr nada.
En el de ataques, cada letrero dice el daño, el estado que pone con su color y cuánto dura, y cómo se esquiva; sale de carronera_tabla.py.
La cámara, el rodaje y las tomas son los del halcón (piloto_video.py).

Uso: python3 herramientas/carronera_video.py tiempos                                   saca del .glb dónde y cuándo pega cada cosa (correrlo primero y cada vez que cambie el modelo)
     python3 herramientas/carronera_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]
     python3 herramientas/carronera_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/carronera_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP
LP.MONT = LP.MONT if os.path.exists(LP.MONT) else os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
import piloto_video as PV
from piloto_video import *
from carronera_campo import Escenario, ocaso
import carronera_tabla as TB
GLB = os.environ.get('CARRONERA', os.path.join(RAIZ, 'arte3d/pruebas/carronera/Hiena_carronera.glb')); REC = os.environ.get('RECLUTA', os.path.join(RAIZ, 'arte3d/pruebas/carronera/Recluta_de_la_carronera.glb')); OUT = os.environ.get('SALIDA', '/tmp/carronera_video'); TIEMPOS = os.path.join(OUT, 'tiempos.json')
PUNTOS = ('Cabeza', 'HombreraI', 'Cadera', 'PieD', 'PieI', 'ManoD', 'ManoI', 'TiCabeza', 'EsTrapo0', 'Cuchilla'); PUNTOS_R = PV.PUNTOS_R; B = .5
HUM = lambda c, d, a: [[0, [*c, 0]], [.10, [*c, a]], [.5, [*d, a*.7]], [1, [*d, 0]]]
def tono(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16)/255 for i in (0, 2, 4))
def nube(h, a=.5): c = tono(h); return HUM(c, tuple(.6*x + .4 for x in c), a)
TIERRA = lambda a=.45: HUM((.46, .37, .30), (.66, .56, .48), a); NEGRO_ = lambda a=.55: HUM((.18, .15, .16), (.38, .34, .34), a); BLANCO_ = lambda a=.5: HUM((.90, .88, .84), (.97, .95, .92), a)
FUEGO_ = [[0, [3.4, 2.6, 1.4, 0]], [.08, [3.2, 2.0, .7, .9]], [.35, [2.6, .9, .15, .8]], [.7, [1.2, .25, .05, .5]], [1, [.3, .06, .03, 0]]]
ORO_ = [[0, [4, 3.6, 2.4, 1]], [.5, [3.4, 2.2, .8, .9]], [1, [1.8, .8, .2, 0]]]; CO = lambda e: TB.color(dict(estado=e))

# ------------------------------------------------------------------------------ partículas
def polvo(t, p, n=26, r=.25, v=(.8, 2.8), tam=(.18, .52), a=.42, **k): return emisor(nombre='polvo', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.85, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=TIERRA(a), giro=[-1, 1], suave=.18, **k)
def soplo(t0, t1, p, d, n=60, v=(2, 5), rampa=None, r=.30, tam=(.18, .50), nodo='Mundo', abre=10, vida=.55): return emisor(nombre='soplo', nodo=nodo, pos=list(p), tex='humo', add=False, ventana=[t0, t1], cantidad=n, vida=vida, radio=r, vel=list(v), dir=list(d), abre=abre, amort=1.8, tam=list(tam), curva=CRECE, rampa=rampa or BLANCO_(.26), giro=[-1, 1], suave=.2)
def salpica(t, p, h, n=60, v=(1.0, 3.6), dir=(0, .7, -.3), abre=120, tam=(.03, .08)): c = tono(h); return emisor(nombre='salpica', nodo='Mundo', pos=list(p), tex='gota', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.7, radio=.08, vel=list(v), dir=list(dir), abre=abre, grav=[0, -8, 0], tam=list(tam), rampa=[[0, [*c, 1]], [.85, [*c, 1]], [1, [*c, 0]]])
def raspa(t0, t1, nodo, n=110, d=(0, .5, -1), v=(1.4, 3.8), pos=(0, 0, 0)): return emisor(nombre='raspa', nodo=nodo, pos=list(pos), sin_escala=True, tex='trazo', ventana=[t0, t1], cantidad=n, vida=.38, radio=.03, vel=list(v), dir=list(d), abre=30, grav=[0, -5, 0], alinear=True, estira=.05, tam=[.018, .042], rampa=ORO_)
def llamas(t0, t1, p, caja, n=130, alto=1.0): return [emisor(nombre='llamas', nodo='Mundo', pos=list(p), tex='llama', ventana=[t0, t1], cantidad=n, vida=.60, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=10, vel=[.5*alto, 1.5*alto], tam=[.16, .36], curva=[[0, .5], [.3, 1], [1, .25]], rampa=FUEGO_, giro=[-.4, .4], suave=.12), emisor(nombre='humito', nodo='Mundo', pos=[p[0], p[1] + .5, p[2]], tex='humo', add=False, ventana=[t0 + .1, t1], cantidad=n//4, vida=1.0, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=12, vel=[.5, 1.2], tam=[.2, .5], curva=CRECE, rampa=NEGRO_(.24), giro=[-1, 1], suave=.2), luz(nodo='Mundo', pos=[p[0], .5, p[2]], color=[1, .55, .2], energia=1.3, alcance=2.6, ventana=[t0, t1], curva_t=[[t0, 0], [t0 + .15, 1], [t1 - .3, .9], [t1, 0]], parpadeo=.25)]
def anillo_fuego(t0, t1, c, r, n=260): return [emisor(nombre='corona', nodo='Mundo', pos=[c[0], .05, c[1]], tex='llama', ventana=[t0, t1], cantidad=n, vida=.65, forma='anillo', anillo=[r, .25], dir=[0, 1, 0], abre=8, vel=[.7, 2.0], tam=[.18, .42], curva=[[0, .5], [.3, 1], [1, .25]], rampa=FUEGO_, giro=[-.4, .4], suave=.12)]
def fuego_dragon(t0, t1, p, d, s=1.0, n=260):
    """El chorro de Tizón: llamas alineadas, brasas y la luz que pinta todo de naranjo."""
    return [emisor(nombre='chorro', nodo='Mundo', pos=list(p), tex='llama', ventana=[t0, t1], cantidad=n, vida=.52, radio=.03, vel=[4.2*s, 7.0*s], dir=list(d), abre=13, amort=1.6, tam=[.10*s, .46*s], curva=[[0, .2], [.4, .9], [1, .5]], rampa=FUEGO_, giro=[-.5, .5], suave=.12), emisor(nombre='brasa', nodo='Mundo', pos=list(p), tex='trazo', ventana=[t0, t1], cantidad=n//4, vida=.8, radio=.04, vel=[3*s, 6*s], dir=list(d), abre=20, grav=[0, 1.0, 0], alinear=True, estira=.04, tam=[.014, .030], rampa=ORO_),
            emisor(nombre='humo_f', nodo='Mundo', pos=[p[0] + d[0]*1.4*s, p[1] + .1, p[2] + d[2]*1.4*s], tex='humo', add=False, ventana=[t0 + .15, t1 + .2], cantidad=n//7, vida=1.0, radio=.3*s, vel=[.4, 1.2], dir=[0, 1, .2], abre=30, tam=[.2, .55], curva=CRECE, rampa=NEGRO_(.26), giro=[-1, 1], suave=.2), luz(nodo='Mundo', pos=[p[0] + d[0]*.8*s, p[1], p[2] + d[2]*.8*s], color=[1, .55, .2], energia=2.0*s, alcance=3.6*s, ventana=[t0, t1 + .2], curva_t=[[t0, 0], [t0 + .08, 1], [t1, .9], [t1 + .2, 0]], parpadeo=.25)]
def terron(t, p, n=34, v=(1.6, 4.6), d=(0, 1, 0), abre=50): return emisor(nombre='terron', nodo='Mundo', pos=list(p), tex='gota', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.9, radio=.18, vel=list(v), dir=list(d), abre=abre, grav=[0, -9, 0], tam=[.025, .075], rampa=[[0, [.30, .23, .19, 1]], [.85, [.36, .28, .23, 1]], [1, [.36, .28, .23, 0]]])
def astillas(t, p, n=26, c=(.80, .64, .42), v=(1.0, 3.4), d=(0, .7, .2)): return emisor(nombre='astillas', nodo='Mundo', pos=list(p), tex='trazo', add=False, ventana=[t, t + .04], una_vez=True, cantidad=n, vida=.8, radio=.10, vel=list(v), dir=list(d), abre=90, grav=[0, -6, 0], alinear=True, estira=.05, tam=[.018, .040], rampa=[[0, [*c, 1]], [.8, [*c, 1]], [1, [*c, 0]]])
def ascuas(n=26): return emisor(nombre='ascuas', nodo='Mundo', pos=[0, .4, -.6], tex='suave', ventana=[-3, 99], cantidad=n, vida=3.6, forma='caja', caja=[3.2, .5, 2.4], dir=[.25, 1, .1], abre=20, vel=[.25, .7], turb=.7, tam=[.014, .030], rampa=[[0, [2.6, 1.2, .3, 0]], [.15, [2.6, 1.2, .3, .9]], [.7, [2.0, .6, .12, .7]], [1, [.6, .1, .04, 0]]])          # las brasas del campamento flotan siempre

# ------------------------------------------------------------------------------ dónde y cuándo pega: se lee del modelo ya animado
import carronera_fx as CF
PAL = tuple(sorted(CF.PALABRAS, key=len, reverse=True))
def _lee(L):
    a, b = Escena(GLB), Escena(REC); r = {}; ix = {q['name']: k for k, q in enumerate(a.nodos)}; ib = {q['name']: k for k, q in enumerate(b.nodos)}; es = [n for n in ix if n.startswith(('FxSplat', 'FxEstV', 'FxOnda', *PAL))]
    for c in L:
        antes = {}; G, S, P = [], [], []; N = int(round(a.duracion(c)*60)) + 1; Q, R = [], []
        for k in range(N):
            t = k/60; M = a.pose(c, t)
            if k % 2 == 0:
                Q.append([[round(float(x), 3) for x in M[ix[n]][:3, 3]] for n in PUNTOS])
                if c in b.anims: Mb = b.pose(c, t); R.append([[round(float(x), 3) for x in Mb[ib[n]][:3, 3]] for n in PUNTOS_R if n in ib] if np.linalg.norm(Mb[ib['Torax']][:3, 0]) > .1 else None)
            for n in es:
                m = M[ix[n]]; s = float(np.linalg.norm(m[:3, 0])); v = s > .06
                if v and not antes.get(n) and k > 0: (S if n.startswith('FxOnda') else G if n.startswith(('FxSplat', 'FxEstV')) else P).append([round(t, 3), *(round(float(x), 3) for x in m[:3, 3]), round(s, 2)] + ([n] if n.startswith(PAL) else []))
                antes[n] = v
        r[c] = dict(golpes=G, suelo=S, dichos=P, dura=round(float(a.duracion(c)), 3), va=Q, riv=R)
    return r

def efectos(clip, T):
    """Polvo, tierra, fuego, chispas y luces en el mismo cuadro de cada cosa. Los efectos con forma están en el modelo; los que se deshacen, aquí."""
    f = Fx(); q = T[clip]; I = T['_pega'].get(clip, []); at = lambda t, n=0: q['va'][min(len(q['va']) - 1, max(0, int(t*30)))][n]; riv = lambda t: (q['riv'][min(len(q['riv']) - 1, int(t*30))] or [[0, 1, 2]]*3)[1]; f += ascuas()
    for t, x, y, z, s in q['suelo']: f += polvo(t, (x, 0, z), 12 + int(7*min(s, 2)), .12 + .1*min(s, 2), (.6, 1.4 + .7*min(s, 2)), (.14, .40), .30)
    pasos = lambda T_, n=12: [polvo(t, (at(t, k)[0], 0, at(t, k)[2]), n, .08, (.3, 1.1), (.10, .30), .30) for t, k in T_]
    if clip in ('Tajo', 'Tres_tajos', 'Reves', 'Cabezazo', 'Desentierro', 'Bocado'):
        for t in I[:1] if clip == 'Desentierro' else I: p = riv(t); f += chispas(t, (p[0], max(.5, p[1]), p[2] - .18), 26, .8, (0, .4, .2), 90)
    if clip == 'Tajo': f += [polvo(I[0] + .04, (.1, 0, 1.6), 34, .15, (1, 3)), terron(I[0] + .04, (.1, .05, 1.6), 26)]
    elif clip == 'Tres_tajos': f += [polvo(t, (0, 0, at(t, 2)[2] + 1.3), 26, .15) for t in I] + [terron(I[2], (0, .05, at(I[2], 2)[2] + 1.4), 30)] + pasos([(t - .06, 3 + i % 2) for i, t in enumerate(I)])
    elif clip == 'Reves': p = riv(I[0]); f += [soplo(I[0] - .08, I[0] + .10, (.3, 1.0, 1.2), (-1, .1, .2), 60, (3, 7), HUM((.60, .34, .18), (.72, .52, .36), .34), .28, (.12, .36)), salpica(I[0], (p[0], 1.0, p[2] - .2), '#a35a2c', 40, (1.0, 3.4), (-.6, .4, .2), 60, (.014, .034))]
    elif clip == 'Cabezazo': f += [polvo(t, (.27, 0, -.40), 14, .10, (.6, 1.8)) for t in (.86, 1.18)] + [chispas(I[0], (0, 1.2, 1.35), 40, 1.1, (0, .8, 0), 160)]
    elif clip == 'Desentierro': p = riv(I[1]); f += [polvo(I[0] - .5, (.1, 0, 1.4), 20, .12), polvo(I[0], (0, 0, 1.6), 70, .30, (1.4, 4.4)), terron(I[0], (0, .05, 1.7), 90, (3.0, 7.6), (0, 1, .15), 26), soplo(I[0], I[0] + .30, (0, .2, 1.7), (0, 1, .1), 90, (3, 7), TIERRA(.42), .25, (.2, .6), abre=16), polvo(I[1], (p[0], 0, p[2]), 50, .30, (1.0, 3.4))]
    elif clip == 'Aplaston': z = at(I[0] + .05, 2)[2]; f += [polvo(1.42, (0, 0, .1), 30, .25), polvo(I[0], (0, 0, z), 110, .7, (2.0, 6.0), (.24, .75), .46), terron(I[0], (0, .05, z), 70, (2.0, 5.6), (0, 1, 0), 70), soplo(I[0], I[0] + .15, (0, .15, z), (0, 1, 0), 40, (1, 3), TIERRA(.36), .8)]
    elif clip == 'Bocado': p = riv(I[0]); f += [salpica(1.35, (p[0], 1.5, p[2]), '#f6f2ea', 50, (.2, .8), (0, -.4, 0), 60, (.008, .016)), salpica(I[0], (p[0], 1.1, p[2] - .2), '#f6f2ea', 26, (.6, 2.2), (0, .6, 0), 120, (.008, .016))]
    elif clip == 'Cuchilla': f += [raspa(I[0] - .22, I[0] + .3, 'Cuchilla', 60, (0, .3, -1)), chispas(I[0], (riv(I[0])[0], 1.0, riv(I[0])[2]), 34, 1.0, (0, .4, .4), 90)] + pasos([(3.05 + .16*i, 3 + i % 2) for i in range(6)], 18) + [polvo(I[1], (riv(I[1])[0], 0, riv(I[1])[2]), 50, .3, (1.0, 3.6)), chispas(I[1], riv(I[1]), 34, 1.0, (0, .4, .4), 90)]
    elif clip == 'Red': p = riv(I[0]); f += [soplo(I[0] - .02, I[0] + .1, (p[0], 1.0, p[2]), (0, .3, 0), 30, (.6, 2.0), TIERRA(.36), .3, abre=140)]
    elif clip == 'Tambor': f += [x for t in I for x in (polvo(t, (0, 0, .95), 40, .45, (1.6, 5.0), (.16, .5), .36), soplo(t, t + .06, (0, .72, .95), (0, 1, 0), 16, (.6, 1.8), BLANCO_(.30), .22, (.08, .24)))]
    elif clip == 'Cuerno': h = I[0]; f += [soplo(h, h + 1.1, (-.05, 1.42, .95), (0, -.04, 1), 170, (4.5, 9.5), BLANCO_(.24), .07, (.10, .60), abre=14, vida=.6), soplo(h, h + 1.1, (0, .12, 1.2), (0, .10, 1), 90, (3.0, 6.0), TIERRA(.34), .5, (.16, .5), abre=20)]
    elif clip == 'Estandarte': p = (-.30, 0, .75); f += [polvo(I[0], p, 60, .20, (1.2, 4.2)), terron(I[0], (p[0], .05, p[2]), 36), luz(nodo='Mundo', pos=[0, 1.6, .9], color=list(tono(CO('enfurecida'))), energia=1.3, alcance=3.2, ventana=[I[0], I[0] + 1.4], curva_t=[[I[0], 1], [I[0] + 1.4, 0]]), polvo(3.98, (p[0] + .1, 0, p[2] + .3), 12, .08)]
    elif clip == 'Aliento': h = I[0]; c = at(h + .1, 7); f += fuego_dragon(h, h + 1.25, (c[0], c[1] + .06, c[2] + .10), (0, -.34, 1), 1.15, 420) + llamas(h + .35, h + 2.6, (0, .06, 2.6), (.75, .02, .75), 150, .8)
    elif clip == 'Estofado': h = I[0]; p = riv(h); f += [salpica(h, (p[0], .25, p[2]), CO('veneno'), 90, (1.6, 4.6), (0, 1, 0), 60, (.03, .09)), soplo(h, h + 3.2, (p[0], .12, p[2]), (0, 1, 0), 60, (.2, .7), nube(CO('veneno'), .26), 1.1, (.2, .6), abre=30, vida=1.2)]
    elif clip == 'Soldado': h = I[0]; f += [polvo(1.36, (0, 0, .6), 40, .25, (1.0, 3.4)), astillas(1.36, (0, .5, .6), 18), polvo(h, (0, 0, riv(h)[2]), 26, .22), astillas(h, (0, 1.3, riv(h)[2]), 30)]
    elif clip == 'Ariete': h = I[0]; f += pasos([(.5 + .25*i, 3 + i % 2) for i in range(4)] + [(1.5 + .16*i, 3 + i % 2) for i in range(8)], 20) + [chispas(h, (riv(h)[0], 1.0, riv(h)[2] - .2), 34, 1.0, (0, .4, .4), 90), polvo(2.75, (0, 0, 9.0), 90, .5, (1.8, 5.4), (.24, .7), .46), astillas(2.75, (0, .9, 8.7), 60, v=(1.4, 5.0), d=(0, .7, -.5)), terron(2.75, (0, .8, 8.8), 40, (1.4, 4.6), (0, .6, -.6), 70)]
    elif clip == 'Mil_voces': h = I[0]; f += [soplo(h - .55, h + .6, (x, .25, -1.2), (0, .05, 1), 60, (7, 12), HUM((.30, .22, .26), (.46, .36, .40), .34), .25, (.2, .6), abre=6, vida=.8) for x in (-2.55, -.85, .85, 2.55)] + [luz(nodo='Mundo', pos=[0, 1.6, .8], color=list(tono(CO('aterrorizado'))), energia=1.3, alcance=3.4, ventana=[h, h + .9], curva_t=[[h, 1], [h + .9, 0]])]
    elif clip == 'Horda': h = I[0]; z = 3.0; f += [polvo(t, (x, 0, z_), 16, .10) for t, x, z_ in ((.75, .25, 5.75), (1.25, 2.0, 2.85), (1.75, -1.75, 2.8))] + [polvo(5.44, (0, 0, 0), 40, .3)] + anillo_fuego(h + .02, h + .95, (0, 3.2), 3.4, 420) + anillo_fuego(h, h + .8, (0, 3.2), 1.7, 180) + [polvo(h, (0, 0, z), 130, .7, (2.4, 7.0), (.26, .85), .48), terron(h, (0, .05, z), 110, (2.6, 7.6), (0, 1, 0), 70), luz(nodo='Mundo', pos=[0, 1.6, 3.2], color=[1, .55, .2], energia=2.6, alcance=5.6, ventana=[h, h + 1.3], curva_t=[[h, 1], [h + .7, .7], [h + 1.3, 0]], parpadeo=.2)]
    # ------------------------------------------------------------------ la vida
    elif clip == 'Te_vio': f += [soplo(I[1], I[1] + .5, (.0, 1.42, .75), (0, -.02, 1), 40, (2, 5), BLANCO_(.16), .06, (.08, .34), abre=16)]
    elif clip == 'Sopa': f += [soplo(-1, 11.7, (.20, .30, .62), (0, 1, 0), 26, (.25, .6), BLANCO_(.20), .10, (.08, .30), abre=16, vida=1.3), soplo(I[4], I[4] + .35, (0, .95, .55), (0, .1, 1), 30, (1.5, 3.5), nube(CO('veneno'), .30), .04, (.08, .34), abre=18)]
    elif clip == 'Nadie_se_queda_atras': f += [astillas(I[0], (.62, .42, .58), 26), polvo(I[0] + .62, (.3, 0, .9), 34, .3)] + [astillas(t, (.62, .60, .48), 8, v=(.6, 2.0)) for t in I[1:4]]
    elif clip == 'Fuego_de_Tizon': b = I[1]; c = at(b, 7); f += fuego_dragon(b + .02, b + .95, (c[0], c[1] + .04, c[2] + .10), (-.05, .06, 1), .62, 260) + [soplo(I[0], I[0] + .12, (c[0], c[1], c[2] + .12), (0, .3, 1), 14, (.5, 1.4), BLANCO_(.5), .02, (.05, .16), vida=.8)]
    elif clip == 'Baila_loop': f += [x for k in range(-2, 14) for x in pasos([(k*.5, 3 + k % 2)], 14)]
    elif clip == 'Victoria': f += [polvo(t, (0, 0, 0), 40, .30, (1.0, 3.6)) for t in I[:3]]
    elif clip == 'Golpe_fuerte': f += [polvo(I[1], (0, 0, -.6), 50, .35, (1.0, 3.6)), polvo(.98, (.98, 0, -.1), 14, .1)]
    elif clip == 'Muerte': f += [polvo(I[2], (0, 0, .4), 90, .5, (1.2, 4.2), (.22, .66), .46), terron(I[2], (0, .05, .5), 26, (1.0, 3.0))]
    elif clip == 'Saludo': f += [soplo(I[1], 6.9, (-.26, 1.10, 1.04), (0, 1, 0), 9, (.15, .35), BLANCO_(.16), .03, (.04, .12), abre=12, vida=.8)]
    elif clip == 'Corre_loop': f += [emisor(nombre='estela', nodo='Mundo', pos=[0, .06, -.35], tex='humo', add=False, ventana=[-1, 9], cantidad=70, vida=.7, radio=.20, dir=[0, .35, -1], abre=26, vel=[1.6, 3.6], amort=1.5, tam=[.14, .46], curva=CRECE, rampa=TIERRA(.38), giro=[-1, 1], suave=.2)]
    elif clip == 'Camina_loop': f += [emisor(nombre='pasos', nodo='Mundo', pos=[0, .05, .1], tex='humo', add=False, ventana=[-1, 9], cantidad=20, vida=.6, radio=.24, dir=[0, .30, -1], abre=30, vel=[.4, 1.1], amort=1.5, tam=[.08, .26], curva=CRECE, rampa=TIERRA(.28), giro=[-1, 1], suave=.2)]
    if clip in ('Golpe', 'Bloqueo', 'Golpe_fuerte', 'Muerte'):
        for t, x, y, z, s in q['golpes'][:1]: f += chispas(t, (x, y, z), 20, .8, (0, .3, -.4), 80); f += fogonazo(t, (x, y, z), .30, dura=.10)
    return f.dic()

# ------------------------------------------------------------------------------ guion
CP = 2.0          # un compás
def guiones(T):
    I = T['_pega']; h = lambda c, i=0: I[c][i]
    OTRO = ('Reves', 'Desentierro', 'Bocado', 'Red', 'Cuerno', 'Aliento', 'Soldado', 'Mil_voces')
    def A_(c, *g, gr=(0,), a=.008, t1=4.0, **k): k.setdefault('suelta', 99.0); k.setdefault('dmin', 4.0); return dict(E(TB.DE[c]['nombre'], c, t1, Auto(*g, **k), tiembla=[(h(c, i), a*2.4) for i in gr], lento=[]), tabla=TB.DE[c], campo=180 if c in OTRO else 0)
    A = [
        E('La caudilla de una horda de mil. Bueno, de tres', 'Idle_loop', 2*CP, C(0, 14, 3, 6.0, -.55, 1.36, 0), C(1.6, 2, 3, 5.2, -.30, 1.24, 0), C(2*CP, -20, 2, 4.2, -.08, 1.24, 0), titulo=True, campo=-14),
        E('Cuando te ve, llama a su ejército', 'Te_vio', 2*CP, C(0, 14, 3, 4.6, 0, 1.24, 0), C(1.4, 8, 2, 3.6, 0, 1.36, .05), C(1.9, 4, 2, 5.4, .10, 1.36, 0), C(2.6, -8, 4, 6.4, .15, 1.44, -.1), C(2*CP, -14, 5, 6.0, .15, 1.36, -.1), tiembla=[(h('Te_vio', 1), .022)], campo=-8),
        A_('Tajo', (0, -46, 6, 1), (1.4, -60, 6, .98), (4, -48, 6, 1), a=.014),
        A_('Tres_tajos', (0, -48, 6, 1), (1.4, -58, 7, 1), (3.0, -62, 8, 1), (4, -50, 7, 1), gr=(0, 1, 2), a=.010),
        A_('Reves', (0, -40, 7, 1), (1.4, -52, 9, 1), (4, -44, 7, 1), a=.012),
        A_('Cabezazo', (0, -58, 5, 1), (1.4, -70, 5, 1), (4, -46, 6, 1), a=.016),
        A_('Desentierro', (0, -52, 6, 1), (1.4, -62, 5, 1), (4, -50, 7, 1), gr=(0, 1), a=.014),
        A_('Aplaston', (0, -50, 7, 1), (1.3, -60, 5, 1), (2.0, -56, 9, 1), (4.2, -42, 8, 1), (6, -34, 7, 1), a=.026, t1=3*CP),
        A_('Bocado', (0, -54, 5, 1), (1.3, -66, 5, 1), (4, -46, 5, 1), a=.012, dmin=3.7),
        A_('Cuchilla', (0, -50, 6, 1), (1.4, -56, 6, 1), (2.6, -52, 7, 1.06), (3.6, -62, 7, 1.04), (6, -46, 6, 1.12), gr=(0, 1), a=.012, t1=3*CP),
        A_('Red', (0, -48, 7, 1), (1.4, -58, 7, 1), (4, -46, 7, 1), a=.004),
        A_('Tambor', (0, -44, 9, 1), (1.4, -52, 13, 1), (4.2, -48, 13, 1), (6, -40, 8, 1), gr=(0, 1, 2), a=.010, t1=3*CP),
        A_('Cuerno', (0, -48, 7, 1), (1.4, -58, 8, 1), (4, -50, 7, 1), a=.012),
        A_('Estandarte', (0, -40, 6, 1), (1.4, -48, 5, 1), (2.6, -44, 7, 1), (6, -52, 6, 1), a=.012, t1=3*CP),
        A_('Aliento', (0, -46, 7, 1), (1.4, -58, 9, 1), (3.4, -50, 8, 1), (6, -32, 5, 1), a=.006, t1=3*CP, tomas=((3.9, 'solo', ((3.9, -26, 5, 1), (6, -14, 4, .95)), 3.4, 5.0),)),
        A_('Estofado', (0, -48, 8, 1), (1.4, -56, 11, 1), (4, -48, 11, 1), a=.008),
        A_('Soldado', (0, -52, 6, 1), (1.3, -62, 6, 1), (6, -48, 7, 1), a=.010, t1=3*CP, tomas=((2.55, 'golpe', ((2.55, -96, 6, .9), (4.2, -110, 6, .9)), 3.2, 5.2), (4.2, 'solo', ((4.2, -30, 5, 1), (6, -20, 4, 1)), 3.8, 5.6))),
        A_('Ariete', (0, -48, 6, 1), (1.4, -58, 6, 1), (2.75, -66, 7, 1.05), (4.2, -52, 7, 1), (6, -40, 6, 1), gr=(0,), a=.012, t1=3*CP, tomas=((3.45, 'solo', ((3.45, -34, 6, 1), (6, -18, 5, 1)), 4.2, 6.4),)),
        A_('Mil_voces', (0, -36, 11, 1), (1.2, -42, 15, 1), (2.6, -46, 11, 1), (6, -34, 6, 1), a=.012, t1=3*CP, tomas=((3.2, 'solo', ((3.2, 24, 5, 1), (4.4, 34, 5, 1.05), (6, 20, 5, 1)), 4.2, 6.0),)),
        A_('Horda', (0, -36, 12, 1), (2.0, -42, 17, 1), (5.4, -50, 20, 1), (8.4, -36, 12, 1), (12, -30, 7, 1), a=.030, t1=6*CP, tomas=((2.3, 'solo', ((2.3, -20, 4, 1), (4.0, -4, 5, 1)), 4.6, 6.4), (4.0, 'dos', ((4.0, -40, 20, 1.15), (6.4, -52, 24, 1.15), (8.2, -46, 18, 1.1)), 8.0, 11.0), (8.2, 'dos', ((8.2, -30, 9, 1), (12, -14, 6, 1)), 4.6, 7.0))),
        E('Y si te portas bien, te invita sopa', 'Saludo', 3*CP, C(0, 14, 3, 4.8, 0, 1.28, 0), C(1.4, 8, 3, 4.0, 0, 1.34, .02), C(3.0, -4, 4, 4.2, -.02, 1.26, .10), C(4.4, -14, 5, 3.7, -.05, 1.22, .15), C(3*CP, -18, 4, 3.5, -.05, 1.30, .12), apaga=.5, campo=-10),
    ]
    V_ = [
        E('Donde otros ven chatarra, ella ve un soldado', 'Idle_loop', 2*CP, C(0, 14, 3, 6.0, -.55, 1.36, 0), C(1.6, 6, 3, 4.8, -.24, 1.28, 0), C(2*CP, -10, 2, 3.7, -.04, 1.34, .02), titulo=True),
        E('Llama a la horda. La horda no contesta', 'Te_vio', 4*CP, C(0, 14, 3, 4.6, 0, 1.24, 0), C(1.4, 8, 2, 3.6, 0, 1.36, .05), C(1.9, 4, 2, 5.4, .10, 1.36, 0), C(3.0, -4, 4, 6.4, .20, 1.30, -.1), C(3.9, 6, 4, 6.2, .55, 1.16, -.4), C(4.9, 4, 4, 5.6, .40, 1.16, -.3), C(5.5, -4, 3, 3.7, .05, 1.34, .05), C(4*CP, -14, 4, 4.8, 0, 1.24, .1), tiembla=[(h('Te_vio', 1), .022)]),
        E('Todas las mañanas pasa lista', 'Pasa_lista', 6*CP, C(0, -14, 6, 5.6, -1.25, 1.06, .5), C(2.4, -10, 6, 4.8, -1.35, 1.12, .5), C(3.6, -6, 6, 4.8, -.55, 1.10, .5), C(5.2, -4, 6, 4.8, -.35, 1.10, .5), C(6.3, -2, 6, 4.6, .55, 1.12, .5), C(7.4, 4, 6, 4.8, 1.0, .98, .5), C(8.6, 14, 7, 3.9, 1.25, .70, .5), C(10.0, 10, 5, 5.0, 1.12, .92, .5), C(6*CP, 8, 6, 4.5, 1.22, .82, .55)),
        E('Una porción de sopa para cada soldado', 'Sopa', 6*CP, C(0, -26, 12, 5.8, 0, .70, .35), C(2.2, -20, 11, 4.9, 0, .72, .35), C(4.6, -14, 11, 5.8, .10, .70, .35), C(6.4, -8, 8, 4.8, .05, .82, .25), C(7.6, -4, 7, 4.0, 0, .92, .15), C(9.3, -8, 7, 4.4, 0, .92, .15), C(10.4, -22, 8, 5.4, -.10, .84, .2), C(6*CP, -30, 8, 4.8, -.25, .84, .2), tiembla=[(h('Sopa', 4), .020)]),
        E('Escoba se quiebra, y nadie se queda atrás', 'Nadie_se_queda_atras', 6*CP, C(0, 32, 6, 5.0, .20, 1.10, .2), C(1.2, 34, 7, 4.9, .24, 1.0, .25), C(2.4, 40, 8, 4.4, .30, .86, .3), C(3.9, 44, 8, 3.8, .30, .94, .3), C(4.8, 30, 4, 3.8, .10, 1.30, .15), C(6.4, 26, 4, 4.0, .15, 1.16, .2), C(7.8, 48, 6, 4.4, .30, 1.04, .3), C(9.6, 76, 6, 4.0, .35, 1.04, .3), C(6*CP, 40, 6, 4.8, .25, 1.10, .2), tiembla=[(h('Nadie_se_queda_atras', 4), .016)]),
        E('Tizón cree que es un dragón. Nadie le ha dicho nada', 'Fuego_de_Tizon', 5*CP, C(0, -22, 7, 4.4, -.10, .82, .5), C(1.8, -18, 7, 3.6, -.16, .74, .6), C(3.0, -6, 8, 3.4, -.14, .74, .5), C(4.2, -30, 7, 4.6, -.05, .82, .8), C(5.2, -22, 5, 5.0, 0, 1.12, .4), C(6.6, -10, 4, 5.4, .05, 1.34, .3), C(8.4, -4, 3, 3.9, 0, 1.52, .15), C(5*CP, 2, 3, 3.6, 0, 1.56, .15)),
        E('Afila a Herrumbre y se arregla la olla', 'Afila', 5*CP, C(0, 30, 10, 4.4, 0, .74, .15), C(2.4, 24, 10, 3.7, -.04, .70, .2), C(3.8, 14, 9, 3.8, -.02, .76, .2), C(4.9, -36, 6, 3.6, .04, .98, .2), C(5.4, -34, 5, 3.3, .04, 1.02, .2), C(7.4, -30, 5, 3.2, .04, 1.10, .2), C(5*CP, -22, 5, 4.0, 0, 1.0, .15)),
        E('La danza de guerra, con cuerpo de baile', 'Baila_loop', 2*CP, C(0, -26, 5, 6.2, 0, 1.18, -.1), C(2*CP, 22, 5, 5.8, 0, 1.18, -.1), tiembla=[(k*.5, .008) for k in range(8)]),
        E('Marcha al ritmo de su tambor', 'Camina_loop', 2*CP, C(0, -64, 4, 5.4, 0, 1.18, -.1), C(2*CP, -30, 4, 4.9, 0, 1.24, -.05), vel=1.03),
        E('Con apuro, en cuatro patas y la cuchilla en los dientes', 'Corre_loop', 2*CP, C(0, -76, 5, 5.6, 0, .92, .2), C(2*CP, -34, 6, 5.0, 0, .96, .25), vel=3.0),
        E('Alguien toca. Mira quién es', 'Bloqueo', 2*CP, C(0, -26, 4, 4.8, 0, 1.24, .1), C(.7, -22, 4, 4.6, 0, 1.24, .1), C(1.5, -12, 3, 3.5, .04, 1.36, .15), C(2*CP, -4, 3, 3.3, .04, 1.38, .15), tiembla=[(h('Bloqueo'), .022)]),
        E('¿Quién apagó la luz?', 'Golpe_fuerte', 3*CP, C(0, -40, 5, 5.4, 0, 1.24, -.05), C(.5, -38, 5, 5.4, 0, 1.24, -.2), C(1.1, -34, 6, 4.6, 0, .94, -.35), C(2.4, -26, 5, 3.7, 0, 1.0, -.35), C(4.0, -20, 4, 3.6, 0, 1.06, -.35), C(3*CP, -26, 5, 4.8, 0, 1.16, -.2), tiembla=[(.05, .022), (h('Golpe_fuerte', 1), .020)]),
        E('Mareada', 'Aturdido_loop', CP, C(0, -8, 3, 4.0, 0, 1.34, 0), C(CP, 12, 3, 3.7, 0, 1.36, 0)),
        E('Duerme abrazada a su ejército', 'Duerme_loop', 4*CP, C(0, 38, 24, 5.2, 0, .40, -.55), C(4*CP, 16, 30, 4.4, 0, .44, -.60)),
        E('La victoria es de los soldados', 'Victoria', 6*CP, C(0, -12, 3, 5.4, 0, 1.24, 0), C(2.7, -4, 4, 6.9, 0, 1.58, 0), C(3.5, -2, 4, 6.9, 0, 1.58, 0), C(4.6, 6, 4, 5.4, 0, 1.12, 0), C(6.4, 10, 4, 4.0, 0, 1.12, .2), C(8.0, 6, 4, 4.1, 0, 1.22, .2), C(9.0, 1, 3, 5.9, 0, 1.62, .1), C(10.2, -2, 3, 5.7, 0, 1.58, .1), C(6*CP, -8, 3, 4.2, 0, 1.30, .15), tiembla=[(h('Victoria', i), .014) for i in range(3)]),
        E('Cae saludando a su horda', 'Muerte', 7*CP, C(0, -34, 5, 5.2, .05, 1.16, 0), C(1.8, -28, 5, 4.8, .08, 1.16, .05), C(3.6, -20, 4, 4.2, .05, 1.20, .1), C(4.3, -30, 9, 5.6, 0, .60, .2), C(5.4, -26, 11, 5.8, -.15, .72, .1), C(7.6, 40, 17, 4.9, 0, .62, -.05), C(9.4, 50, 18, 4.5, 0, .60, -.10), C(7*CP, 60, 16, 4.1, 0, .60, -.10), tiembla=[(.05, .018), (h('Muerte', 2), .030)], apaga=.9),
    ]
    for e_, g_ in zip(V_, (0, 0, 0, 200, 180, 12, 200, 0, 0, 0, 180, 0, 10, 10, 0, 180)): e_['campo'] = g_
    return dict(ataques=A, vida=V_)

# ------------------------------------------------------------------------------ rodaje: el del halcón, con el letrero que explica el ataque
FO, ORO = (38, 26, 26), (255, 176, 74)
def etiqueta(i, e):
    """Número y nombre; si es un ataque, su daño, una ficha por estado con su color y cómo se esquiva."""
    k = 3; tb = e.get('tabla'); p, pn = letra(27*k, 650), letra(24*k, 800); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); L = lambda t, f: d0.textlength(t, font=f); num = '' if e.get('_sin') and not tb else f'{i + 1:02d}' if not tb else f"{[q['clip'] for q in TB.ATAQUES].index(tb['clip']) + 1:02d}"
    if not tb:
        x0 = 22*k + (L(num, pn) + 16*k if num else 4*k); w, h = int(x0 + L(e['texto'], p) + 26*k), 48*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h//2, fill=232); I.putalpha(m); d = ImageDraw.Draw(I); d.text((22*k, h/2), num, font=pn, fill=(*ORO, 255), anchor='lm'); d.text((x0, h/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
    pf, pq, pd = letra(21*k, 750), letra(20*k, 600), letra(21*k, 700); da = '' if not tb['danio'] else (f"{tb['golpes']} de " if tb['golpes'] > 1 else '') + TB.num(tb['danio']) + (f" + {TB.num(tb['extra'])}" if tb.get('extra') and tb['golpes'] == 1 else '') + ' × ATQ'; F = [(TB.texto_estado(q), TB.color(q)) for q in tb['estados']] or [('Solo daño', '#cfc8bc')]; esq = 'Esquiva: ' + tb['esquiva']
    w1 = L(num, pn) + 16*k + L(tb['nombre'], p) + (L(da, pd) + 26*k if da else 0); w2 = sum(L(t, pf) + 40*k for t, _ in F) + 9*k*(len(F) - 1); w3 = L(esq, pq); w, h = int(max(w1, w2, w3) + 46*k), 124*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22*k, fill=234); I.putalpha(m); d = ImageDraw.Draw(I); x = 22*k
    d.text((x, 25*k), num, font=pn, fill=(*ORO, 255), anchor='lm'); x += L(num, pn) + 16*k; d.text((x, 25*k), tb['nombre'], font=p, fill=(*CLARO, 255), anchor='lm'); x += L(tb['nombre'], p) + 26*k; da and d.text((x, 25*k), da, font=pd, fill=(255, 208, 160, 255), anchor='lm'); x = 20*k
    for t, c in F: c = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)); a = L(t, pf) + 40*k; d.rounded_rectangle((x, 45*k, x + a, 78*k), 16*k, fill=(*c, 255)); d.ellipse((x + 11*k, 57*k, x + 20*k, 66*k), fill=(*FO, 255)); d.text((x + 28*k, 61.5*k), t, font=pf, fill=(36, 18, 20, 255), anchor='lm'); x += a + 9*k
    d.text((22*k, 101*k), esq, font=pq, fill=(240, 232, 224, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
class Rodaje(PV.Rodaje):
    def __init__(s, video, i, e=None):
        e0 = e or guiones(tiempos())[video][i]; PV._CAMPO = PV._CAMPO or Escenario(); PV._CAMPO.gira(e0.get('campo', 0))
        if e0.get('vel'): PV._CAMPO.P = [(f_, M if q in ('terreno', 'orilla') or M[0, 3] > 2.75 else M + np.array([[0]*4, [0]*4, [0, 0, 0, 1e4], [0]*4]), q) for f_, M, q in PV._CAMPO.P]          # nada atravesado en su camino
        super().__init__(video, i, e); s.R = etiqueta(i, dict(s.e, _sin=video == 'ataques')); T = Image.new('RGBA', (1100, 74), (242, 238, 230, 0)); f = letra(48, 900)
        for dx, dy, col in ((2, 3, (40, 20, 18, 220)), (0, 0, (*CLARO, 255))): ImageDraw.Draw(T).text((2 + dx, 4 + dy), 'HIENA CARROÑERA', font=f, fill=col)
        s.Tt = np.array(T)
for k_, v_ in dict(GLB=GLB, REC=REC, OUT=OUT, TIEMPOS=TIEMPOS, _lee=_lee, efectos=efectos, guiones=guiones, Aerodromo=Escenario, cielo_claro=ocaso, Rodaje=Rodaje).items(): setattr(PV, k_, v_)
rodar, mirar, tiempos, lee_eventos = PV.rodar, PV.mirar, PV.tiempos, PV.lee_eventos
if __name__ == '__main__':
    sys.modules['carronera_video'] = sys.modules['__main__']; a = sys.argv[1:]
    if a[0] == 'tiempos':
        import carronera_clips; os.makedirs(OUT, exist_ok=True); q = lee_eventos(); [v['dichos'].extend([d[0] + .45, d[1], d[2] + .10, *d[3:]] for d in list(v['dichos'])) for v in q.values()]; q['_pega'] = {k: list(v) for k, v in carronera_clips.estados().items()}; json.dump(q, open(TIEMPOS, 'w')); print({k: (len(v['golpes']), len(v['suelo'])) for k, v in q.items() if k[0] != '_'})
    elif a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] != '-' else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import carronera_sonido; carronera_sonido.junta(a[1], a[2])
