"""Videos de la Hiena Punk: uno con sus ataques y otro con su personalidad. Todo va a 180 pulsos por minuto: cada escena dura compases enteros (4/3 de
segundo) y el golpe cae siempre en el primer tiempo de un compás, así la música pega junto con ella sin correr nada.
En el de ataques, cada letrero dice el daño, el estado que pone con su color y cuánto dura, y cómo se esquiva; sale de punk_tabla.py.
La cámara, el rodaje y las tomas son los del halcón (piloto_video.py).

Uso: python3 herramientas/punk_video.py tiempos                                   saca del .glb dónde y cuándo pega cada cosa (correrlo primero y cada vez que cambie el modelo)
     python3 herramientas/punk_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]
     python3 herramientas/punk_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/punk_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP
LP.MONT = LP.MONT if os.path.exists(LP.MONT) else os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
import piloto_video as PV
from piloto_video import *
from punk_campo import Escenario, tarde
import punk_tabla as TB
GLB = os.environ.get('PUNK', os.path.join(RAIZ, 'arte3d/pruebas/punk/Hiena_punk.glb')); REC = os.environ.get('RECLUTA', os.path.join(RAIZ, 'arte3d/pruebas/punk/Recluta_del_punk.glb')); OUT = os.environ.get('SALIDA', '/tmp/punk_video'); TIEMPOS = os.path.join(OUT, 'tiempos.json')
PUNTOS = ('Cabeza', 'Hombrera', 'Cadera', 'PieD', 'PieI', 'ManoD', 'ManoI', 'Pelusa', 'Cola3', 'Tabla'); PUNTOS_R = PV.PUNTOS_R; B = 1/3
HUM = lambda c, d, a: [[0, [*c, 0]], [.10, [*c, a]], [.5, [*d, a*.7]], [1, [*d, 0]]]
def tono(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16)/255 for i in (0, 2, 4))
def spray_(h, a=.5): c = tono(h); return HUM(c, tuple(.6*x + .4 for x in c), a)
TIERRA = lambda a=.45: HUM((.56, .55, .54), (.74, .73, .72), a); NEGRO_ = lambda a=.55: HUM((.18, .15, .20), (.38, .34, .42), a); BLANCO_ = lambda a=.5: HUM((.90, .92, .96), (.97, .97, 1), a)
FUEGO_ = [[0, [3.4, 2.6, 1.4, 0]], [.08, [3.2, 2.0, .7, .9]], [.35, [2.6, .9, .15, .8]], [.7, [1.2, .25, .05, .5]], [1, [.3, .06, .03, 0]]]
ORO_ = [[0, [4, 3.6, 2.4, 1]], [.5, [3.4, 2.2, .8, .9]], [1, [1.8, .8, .2, 0]]]
MAG, LIM, CIA, NAR, AMA = '#ff2f8f', '#c8f02e', '#38d6ea', '#ff7a2a', '#ffc928'; COLORES = tuple(list(tono(c)) for c in (MAG, LIM, CIA, NAR, AMA)); CO = lambda e: TB.color(dict(estado=e))
TINTA = dict(Pintura_en_la_cara='cegado', Firma_pegajosa='frenado', Raya_caliente='quemado', Obra_maestra='quemado')

# ------------------------------------------------------------------------------ partículas
def polvo(t, p, n=26, r=.25, v=(.8, 2.8), tam=(.18, .52), a=.38, **k): return emisor(nombre='polvo', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.80, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=TIERRA(a), giro=[-1, 1], suave=.18, **k)
def soplo(t0, t1, p, d, n=60, v=(2, 5), rampa=None, r=.30, tam=(.18, .50), nodo='Mundo', abre=10, vida=.55): return emisor(nombre='soplo', nodo=nodo, pos=list(p), tex='humo', add=False, ventana=[t0, t1], cantidad=n, vida=vida, radio=r, vel=list(v), dir=list(d), abre=abre, amort=1.8, tam=list(tam), curva=CRECE, rampa=rampa or BLANCO_(.26), giro=[-1, 1], suave=.2)
def rocio(t0, t1, a, b, h, n=110, abre=9, v=(3.5, 7.0)):
    """La niebla de la lata, de la mano hacia donde apunta."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/max(1e-6, np.linalg.norm(b - a)); L = float(np.linalg.norm(b - a)); return [soplo(t0, t1, a, d, n, v, spray_(h, .42), .02, (.07, .30), abre=abre, vida=min(.6, L/v[0]*.9 + .1)), emisor(nombre='gotitas', nodo='Mundo', pos=list(a), tex='gota', add=False, ventana=[t0, t1], cantidad=n, vida=.45, radio=.02, vel=[v[0], v[1]*1.1], dir=list(d), abre=abre + 4, grav=[0, -2.0, 0], tam=[.010, .026], rampa=[[0, [*tono(h), 1]], [.8, [*tono(h), .9]], [1, [*tono(h), 0]]])]
def salpica(t, p, h, n=60, v=(1.0, 3.6), dir=(0, .7, -.3), abre=120, tam=(.03, .08)): c = tono(h); return emisor(nombre='salpica', nodo='Mundo', pos=list(p), tex='gota', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.7, radio=.08, vel=list(v), dir=list(dir), abre=abre, grav=[0, -8, 0], tam=list(tam), rampa=[[0, [*c, 1]], [.85, [*c, 1]], [1, [*c, 0]]])
def raspa(t0, t1, nodo, n=110, d=(0, .5, -1), v=(1.4, 3.8), pos=(0, 0, 0)): return emisor(nombre='raspa', nodo=nodo, pos=list(pos), sin_escala=True, tex='trazo', ventana=[t0, t1], cantidad=n, vida=.38, radio=.03, vel=list(v), dir=list(d), abre=30, grav=[0, -5, 0], alinear=True, estira=.05, tam=[.018, .042], rampa=ORO_)
def rueda_(t0, t1, n=70): return emisor(nombre='ruedas', nodo='Tabla', pos=[0, -.06, -.3], sin_escala=True, tex='humo', add=False, ventana=[t0, t1], cantidad=n, vida=.55, radio=.08, vel=[.2, .8], abre=80, tam=[.08, .28], curva=CRECE, rampa=TIERRA(.30), giro=[-1, 1], suave=.15)
def llamas(t0, t1, p, caja, n=130, alto=1.0): return [emisor(nombre='llamas', nodo='Mundo', pos=list(p), tex='llama', ventana=[t0, t1], cantidad=n, vida=.60, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=10, vel=[.5*alto, 1.5*alto], tam=[.16, .36], curva=[[0, .5], [.3, 1], [1, .25]], rampa=FUEGO_, giro=[-.4, .4], suave=.12), emisor(nombre='humito', nodo='Mundo', pos=[p[0], p[1] + .5, p[2]], tex='humo', add=False, ventana=[t0 + .1, t1], cantidad=n//4, vida=1.0, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=12, vel=[.5, 1.2], tam=[.2, .5], curva=CRECE, rampa=NEGRO_(.24), giro=[-1, 1], suave=.2), luz(nodo='Mundo', pos=[p[0], .5, p[2]], color=[1, .55, .2], energia=1.3, alcance=2.6, ventana=[t0, t1], curva_t=[[t0, 0], [t0 + .15, 1], [t1 - .3, .9], [t1, 0]], parpadeo=.25)]
def anillo_fuego(t0, t1, c, r, n=260): return [emisor(nombre='corona', nodo='Mundo', pos=[c[0], .05, c[1]], tex='llama', ventana=[t0, t1], cantidad=n, vida=.65, forma='anillo', anillo=[r, .25], dir=[0, 1, 0], abre=8, vel=[.7, 2.0], tam=[.18, .42], curva=[[0, .5], [.3, 1], [1, .25]], rampa=FUEGO_, giro=[-.4, .4], suave=.12)]
def confeti(t, p=(0, 2.6, .3), n=60): return [emisor(nombre=f'confeti{i}', nodo='Mundo', pos=[p[0] + .4*(-1)**i, p[1], p[2]], tex='trazo', add=False, ventana=[t, t + .10], una_vez=True, cantidad=n//5, vida=2.6, radio=.4, vel=[.4, 1.6], dir=[0, .6, .2], abre=120, grav=[0, -1.5, 0], amort=1.6, turb=.8, tam=[.05, .09], giro=[-6, 6], rampa=[[0, [*c, 1]], [.85, [*c, 1]], [1, [*c, 0]]]) for i, c in enumerate(COLORES)]

# ------------------------------------------------------------------------------ dónde y cuándo pega: se lee del modelo ya animado
PAL = ('FxClanc', 'FxZum', 'FxCrac', 'FxPsss', 'FxFuaa', 'FxVamos', 'FxClic', 'FxToc', 'FxPaf', 'FxSkrrr', 'FxNac', 'FxPlop', 'FxPlaf', 'FxOtra', 'FxGrr', 'FxAlerta', 'FxEpa', 'FxObra', 'FxJaja', 'FxAuu')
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
    """Polvo, humo, pintura, chispas y luces en el mismo cuadro de cada cosa. Los efectos con forma están en el modelo; los que se deshacen, aquí."""
    f = Fx(); q = T[clip]; I = T['_pega'].get(clip, []); at = lambda t, n=0: q['va'][min(len(q['va']) - 1, max(0, int(t*30)))][n]; riv = lambda t: (q['riv'][min(len(q['riv']) - 1, int(t*30))] or [[0, 1, 2]]*3)[1]; at_ = clip in TB.DE; MI = lambda t: at(t, 6)
    for t, x, y, z, s in q['suelo']: f += polvo(t, (x, 0, z), 12 + int(7*min(s, 2)), .12 + .1*min(s, 2), (.6, 1.4 + .7*min(s, 2)), (.14, .40), .28)
    if at_ and clip not in ('Pintura_en_la_cara', 'Firma_pegajosa', 'Carcajada', 'Globo_de_chicle', 'Pogo', 'Obra_maestra', 'Raya_caliente'):
        for t in dict(Paseo=I[:1], Palanca=I[:1]).get(clip, I[:5]): p = riv(t); f += chispas(t, (p[0], max(.4, p[1]), p[2] - .18), 26, .8, (0, .4, .2), 90)
    if clip == 'Candadazo': f += [chispas(I[0] + .15, (.08, .08, 1.75), 30, .9, (0, .6, 0), 90), polvo(I[0] + .15, (.08, 0, 1.75), 22, .12)]
    elif clip == 'Vaiven': f += [soplo(t - .10, t + .08, (0, .95, 1.2), (((-1)**i), .05, .1), 40, (3, 7), BLANCO_(.20), .25, (.12, .34)) for i, t in enumerate(I)]
    elif clip == 'Rompehuesos': p = riv(I[0]); f += [polvo(I[0] - .3, (0, 0, .5), 20, .12), chispas(I[0], (p[0], 1.0, p[2] - .2), 34, 1.0, (0, .5, 0), 120)]
    elif clip == 'Pintura_en_la_cara': h = I[0]; f += rocio(h - .05, h + .50, MI(h), (0, 1.05, 1.80), CO('cegado'), 170, 10) + rocio(2.92, 3.04, MI(2.95), (.03, 1.0, 1.8), CO('cegado'), 40, 4) + [salpica(h, (0, 1.08, 1.70), CO('cegado'), 60)]
    elif clip == 'Firma_pegajosa': f += [x for k in range(4) for x in rocio(.82 + .13*k, .95 + .13*k, MI(.82 + .13*k), (.45*(-1)**k, .02, 2.2), CO('frenado'), 46, 7)] + [salpica(t, (riv(t)[0], .08, riv(t)[2]), CO('frenado'), 14, (.6, 1.8), (0, 1, 0), 60, (.02, .05)) for t in (1.9, 2.45, 3.0, 3.55)]
    elif clip == 'Raya_caliente': h = I[0]; f += llamas(h, h + 2.3, (0, .06, 2.7), (.20, .02, 2.2), 240, 1.0) + [chispas(h - .03, (.1, .08, .7), 60, 1.2, (0, .7, .4), 90)]
    elif clip == 'Paseo': f += [rueda_(.5, 4.2, 120), raspa(I[0] + .3, 3.4, 'Tabla', 160, (0, .4, -1), pos=(0, -.10, -.35))] + [polvo(t, (riv(t)[0], 0, riv(t)[2]), 12, .12, (.4, 1.4)) for t in np.arange(1.9, 3.4, .22)]
    elif clip == 'Candado_al_tobillo': f += [raspa(I[0] - .22, I[0] + .02, 'Candado', 90, (0, .5, -1)), polvo(riv(I[0])[2]*0 + I[0], (0, 0, riv(I[0])[2]), 18, .15)]
    elif clip == 'Palanca': a, b = I; p = riv(b); f += [polvo(a, (0, 0, .9), 34, .18, (1.0, 3.0)), soplo(a, a + .25, (0, .3, 1.2), (0, 1, .1), 46, (3, 6), r=.18), polvo(b, (p[0], 0, p[2]), 46, .30, (1.0, 3.4))]
    elif clip == 'Patineta_suelta': f += [rueda_(.9, 3.3, 130), raspa(I[0], I[0] + .10, 'Tabla', 40, (0, .7, 0)), polvo(I[0] + .55, (riv(I[0] + .55)[0], 0, riv(I[0] + .55)[2]), 40, .25)]
    elif clip == 'Derrape': h = I[0]; f += [rueda_(.7, h + .5, 120), raspa(h - .30, h + .45, 'Tabla', 200, (0, .6, 1), (2.0, 5.0), (0, -.10, 0)), soplo(h - .05, h + .35, (0, .15, at(h, 2)[2] + .3), (0, .35, 1), 90, (3, 7), TIERRA(.34), .25)]
    elif clip == 'Hoyo_pintado': h = I[0]; p = riv(h - .1); f += [x for x in rocio(.42, .95, MI(.6), (0, .02, .8), '#4a4458', 90, 12)] + [polvo(h, (p[0], 0, p[2]), 60, .5, (1.2, 4.0)), salpica(h, (p[0], .1, p[2]), '#3a3448', 60, (2, 5), (0, 1, 0), 40, (.04, .10)), salpica(.98 + .4, (0, .06, .75), '#3a3448', 30, (1, 2.6), (0, 1, 0), 40)]
    elif clip == 'Carcajada': h = I[0]; f += [soplo(h, h + 1.1, (0, 1.30, .55), (0, -.05, 1), 110, (3, 7), spray_(CO('aterrorizado'), .24), .10, (.16, .5), abre=16), emisor(nombre='saliva', nodo='Mundo', pos=[0, 1.28, .5], tex='gota', add=False, ventana=[h, h + .8], cantidad=36, vida=.6, radio=.05, vel=[1.6, 3.8], dir=[0, .1, 1], abre=20, grav=[0, -4, 0], tam=[.012, .028], rampa=[[0, [.92, .96, 1, .9]], [1, [.92, .96, 1, 0]]])]
    elif clip == 'Bombardeo': f += [x for k, t in enumerate(I) for x in (salpica(t, (riv(t)[0], .9, riv(t)[2]), (MAG, LIM, CIA)[k], 60, (1.2, 4.2), (0, .8, 0), 110), soplo(t, t + .10, (riv(t)[0], .9, riv(t)[2]), (0, 1, 0), 26, (.5, 2.2), spray_((MAG, LIM, CIA)[k], .5), .12, (.18, .5), abre=120))]
    elif clip == 'Remolino': f += [soplo(I[0] - .5, I[2] + .1, (0, .9, 0), (0, .12, 0), 90, (.4, 1.2), BLANCO_(.16), 1.4, (.14, .4), abre=180), polvo(I[0], (0, 0, 0), 40, 1.0, (1.0, 2.6))]
    elif clip == 'Globo_de_chicle': h = I[0]; p = riv(h); f += [salpica(h, (p[0], 1.1, p[2]), CO('debilitado'), 80, (1.2, 4.4), (0, .5, 0), 140, (.04, .10))]
    elif clip == 'Pogo': h = I[0]; f += [polvo(t, (0, 0, 0), 26, .22) for t in (1.333, 2.0)] + [polvo(h, (0, 0, 0), 60, .4, (1.4, 4.4)), chispas(h, (0, .15, .1), 40, 1.0, (0, .9, 0), 80), luz(nodo='Mundo', pos=[0, 1.0, .6], color=list(tono(LIM)), energia=1.3, alcance=3.0, ventana=[h, h + 1.2], curva_t=[[h, 1], [h + 1.2, 0]])]
    elif clip == 'Obra_maestra':
        h = I[0]; f += [rueda_(.9, 5.0, 160)] + [x for k in range(9) for x in rocio(1.4 + .36*k, 1.76 + .36*k, MI(1.5 + .36*k), (MI(1.5 + .36*k)[0]*1.12, .02, MI(1.5 + .36*k)[2] + .1), CO('quemado'), 44, 12, (1.6, 3.2))] + anillo_fuego(h, h + 2.3, (0, 1.6), 3.6, 420) + anillo_fuego(h + .05, h + 2.2, (0, 1.6), 1.9, 160) + [polvo(h, (0, 0, 1.6), 80, 1.5, (1.8, 5.4), (.25, .8), .40), luz(nodo='Mundo', pos=[0, 1.6, 1.8], color=[1, .55, .2], energia=2.4, alcance=5.4, ventana=[h, h + 2.4], curva_t=[[h, 1], [h + 1.8, .8], [h + 2.4, 0]], parpadeo=.2)]
    # ------------------------------------------------------------------ la vida
    elif clip == 'Te_vio': f += [chispas(I[2], (.20, .08, .62), 40, 1.0, (0, .8, 0), 90)]
    elif clip == 'Firma_el_muro': f += [x for k, (x_, t) in enumerate(zip((-.54, -.08, .32), I[:3])) for x in rocio(t, t + .30, MI(t + .1), (x_, 1.3, -.78), LIM, 70, 10, (2.0, 4.0))] + [x for k in range(3) for x in rocio(I[3] + .2*k, I[3] + .2 + .2*k, MI(I[3] + .1 + .2*k), (-.35 + .25*k, .46, -.78), '#f6f0e6', 26, 6, (1.6, 3.0))]
    elif clip == 'Truco': f += [polvo(I[0], (0, 0, 0), 40, .3), polvo(I[1], (0, 0, 0), 44, .35, (1.0, 3.2))] + confeti(I[1] + .02, (0, 2.3, .2), 50)
    elif clip == 'Globo': f += [salpica(I[0], (0, 2.25, .55), CO('debilitado'), 70, (1.2, 4.0), (0, .4, 0), 160, (.04, .09)), polvo(I[1], (0, 0, 0), 40, .3)]
    elif clip == 'Cresta_de_Pelusa': f += [x for k in range(3) for x in rocio(I[0] + .28*k, I[0] + .28*(k + 1), MI(I[0] + .1 + .28*k), (-.02, .52, .50), LIM, 22, 16, (.4, 1.1))]
    elif clip == 'Risa_triste': f += [emisor(nombre='astillas', nodo='Mundo', pos=[0, 1.20, .46], tex='trazo', add=False, ventana=[I[0], I[0] + .04], una_vez=True, cantidad=22, vida=.8, radio=.04, vel=[.8, 2.6], dir=[0, .7, .4], abre=90, grav=[0, -6, 0], alinear=True, estira=.04, tam=[.018, .035], rampa=[[0, [.98, .95, .86, 1]], [1, [.98, .95, .86, 0]]])]
    elif clip == 'Victoria': f += [polvo(t, (0, 0, 0), 24, .22) for t in I[:3]] + confeti(I[3], (0, 2.7, .2), 110)
    elif clip == 'Golpe_fuerte': f += [polvo(I[1], (0, 0, -.5), 34, .3)]
    elif clip == 'Muerte': f += [polvo(I[1], (.44, 0, .30), 14, .08, (.4, 1.2)), polvo(I[2], (0, 0, -.8), 50, .35, (.8, 2.8))]
    elif clip == 'Saludo': f += [soplo(I[0], I[0] + .9, (-.06, 1.26, .72), (0, .0, 1), 120, (2.6, 5.0), spray_(LIM, .30), .03, (.08, .42), abre=13)]
    elif clip == 'Patina_loop': f += emisor(nombre='pasos', nodo='Mundo', pos=[0, .05, -.35], tex='humo', add=False, ventana=[-1, 9], cantidad=34, vida=.55, radio=.10, dir=[0, .30, -1], abre=22, vel=[1.6, 3.4], amort=1.5, tam=[.08, .26], curva=CRECE, rampa=TIERRA(.26), giro=[-1, 1], suave=.2)
    elif clip == 'Camina_loop': f += raspa(-1, 9, 'Candado', 26, (0, .5, -1), (.6, 1.8))
    if clip in ('Golpe', 'Bloqueo', 'Golpe_fuerte', 'Muerte'):
        for t, x, y, z, s in q['golpes'][:1]: f += chispas(t, (x, y, z), 20, .8, (0, .3, -.4), 80); f += fogonazo(t, (x, y, z), .30, dura=.10)
    return f.dic()

# ------------------------------------------------------------------------------ guion
CP = 4/3          # un compás
def guiones(T):
    I = T['_pega']; h = lambda c, i=0: I[c][i]
    def A_(c, *g, gr=(0,), a=.008, t1=4.0, **k): k.setdefault('suelta', 99.0); return dict(E(TB.DE[c]['nombre'], c, t1, Auto(*g, **k), tiembla=[(h(c, i), a*2.4) for i in gr], lento=[]), tabla=TB.DE[c], campo=180 if c in ('Vaiven', 'Pintura_en_la_cara', 'Raya_caliente', 'Palanca', 'Hoyo_pintado', 'Bombardeo', 'Globo_de_chicle') else 0)
    A = [
        E('Pinta el piso y el piso pelea por ella', 'Idle_loop', 2*CP, C(0, 14, 4, 4.8, -.40, 1.16, 0), C(1.4, 2, 4, 4.2, -.22, 1.06, 0), C(2*CP, -18, 3, 3.5, -.06, 1.08, 0), titulo=True, campo=-14),
        E('Cuando te ve, avisa. Después agita la lata', 'Te_vio', 3*CP, C(0, 12, 4, 3.4, 0, 1.10, 0), C(.95, 8, 3, 2.9, 0, 1.24, .05), C(1.4, 4, 4, 3.8, .05, 1.10, .05), C(2.5, -10, 5, 5.0, .05, 1.28, .1), C(3.3, -16, 5, 4.8, .05, 1.26, .1), C(3*CP, -22, 4, 3.8, 0, 1.14, .1), tiembla=[(h('Te_vio', 2), .020)]),
        A_('Candadazo', (0, -46, 6, 1), (1.4, -60, 6, .98), (4, -48, 6, 1), a=.012),
        A_('Vaiven', (0, -42, 8, 1), (1.4, -54, 10, 1), (2.2, -50, 9, 1.12), (4, -46, 8, 1.15), gr=(0, 1), a=.010),
        A_('Rompehuesos', (0, -58, 5, 1), (1.4, -70, 5, 1), (4, -56, 6, 1), a=.014),
        A_('Pintura_en_la_cara', (0, -44, 5, 1), (1.4, -58, 6, 1), (4, -42, 6, 1), a=.006, tomas=((1.9, 'golpe', ((1.9, -118, 6, 1), (9, -104, 6, 1)), 3.6, 6.0),)),
        A_('Firma_pegajosa', (0, -48, 10, 1), (1.4, -54, 17, 1), (4, -48, 15, 1), (5.33, -42, 10, 1), a=.004, t1=4*CP),
        A_('Raya_caliente', (0, -48, 10, 1), (1.4, -58, 14, 1), (4, -48, 12, 1), a=.012),
        A_('Paseo', (0, -56, 6, 1), (1.4, -66, 7, 1), (3.2, -74, 7, 1), (4, -60, 7, 1), a=.008),
        A_('Candado_al_tobillo', (0, -48, 7, 1), (1.4, -62, 6, 1), (4, -46, 7, 1), tomas=((2.0, 'golpe', ((2.0, -70, 5, 1), (9, -84, 6, 1)), 3.6, 6.4),)),
        A_('Palanca', (0, -58, 5, 1), (1.4, -68, 4, 1), (4, -52, 6, 1), gr=(0, 1), a=.012),
        A_('Patineta_suelta', (0, -50, 6, 1), (1.4, -62, 7, 1), (4, -50, 7, 1), gr=(0, 1), a=.008),
        A_('Derrape', (0, -54, 7, 1), (1.4, -66, 7, 1), (2.2, -60, 8, 1.2), (4, -52, 8, 1.2), a=.014),
        A_('Hoyo_pintado', (0, -46, 12, 1), (1.6, -52, 16, 1), (2.7, -60, 9, 1), (5.33, -46, 7, 1), a=.018, t1=4*CP),
        A_('Carcajada', (0, -30, 6, 1), (1.6, -40, 8, 1), (2.7, -48, 8, 1), (5.33, -40, 8, 1), a=.012, t1=4*CP),
        A_('Bombardeo', (0, -44, 7, 1), (1.4, -56, 8, 1), (4, -46, 7, 1), gr=(0, 1, 2), a=.008),
        A_('Remolino', (0, -30, 12, 1), (1.4, -38, 15, 1), (4, -28, 11, 1), gr=(0, 1, 2), a=.008),
        A_('Globo_de_chicle', (0, -52, 5, 1), (1.6, -62, 6, 1), (2.7, -58, 6, 1), (5.33, -48, 6, 1), a=.008, t1=4*CP),
        A_('Pogo', (0, -18, 5, 1), (1.4, -28, 5, 1), (4, -10, 5, 1), a=.018),
        A_('Obra_maestra', (0, -34, 9, 1), (1.33, -40, 14, 1), (5.33, -48, 19, 1), (9.33, -34, 8, 1), a=.022, t1=7*CP, tomas=((1.33, 'solo', ((1.33, -62, 6, 1), (3.0, -30, 7, 1)), 4.4, 6.4), (3.0, 'dos', ((3.0, -40, 26, 1.3), (5.0, -46, 34, 1.3), (6.9, -50, 32, 1.3)), 12.6, 13.6), (6.9, 'dos', ((6.9, -40, 8, 1), (9.33, -26, 6, 1)), 4.4, 6.6))),
        E('Perdón por el piso. El lunes lo limpio', 'Saludo', 3*CP, C(0, 14, 4, 3.6, 0, 1.10, 0), C(1.2, 16, 3, 3.2, 0, 1.20, .02), C(2.25, 20, 4, 4.2, 0, 1.34, .02), C(2.8, 16, 4, 4.6, 0, 1.42, .02), C(3*CP, 8, 3, 4.2, 0, 1.40, .02), apaga=.5),
    ]
    V_ = [
        E('La más rebelde de la fortaleza. Pide permiso para todo', 'Idle_loop', 2*CP, C(0, 14, 4, 4.8, -.50, 1.14, 0), C(1.4, 6, 4, 4.0, -.20, 1.12, 0), C(2*CP, -8, 3, 3.1, -.02, 1.20, .02), titulo=True),
        E('Firma los muros. Y deja una disculpa', 'Firma_el_muro', 6*CP, C(0, -22, 6, 5.4, .15, 1.0, -.4), C(1.3, -16, 6, 4.8, .10, 1.08, -.4), C(3.0, -8, 5, 5.0, .12, 1.05, -.4), C(4.0, -4, 4, 4.0, .40, 1.15, -.2), C(4.6, -4, 4, 3.6, .40, 1.15, -.2), C(5.2, -12, 6, 3.6, .02, .72, -.5), C(5.9, -8, 7, 4.2, .10, .75, -.3), C(6.6, -4, 6, 4.8, .22, .92, -.2), C(6*CP, 2, 5, 4.4, .30, 1.0, -.1)),
        E('Sus latas vacías van al reciclaje', 'Recicla', 5*CP, C(0, -20, 5, 3.8, 0, 1.08, .1), C(1.9, -14, 4, 3.2, 0, 1.22, .1), C(2.9, -8, 5, 4.2, .15, 1.0, .1), C(3.6, -6, 6, 5.0, .20, 1.12, .1), C(4.8, 2, 5, 4.4, .20, .98, .1), C(5*CP, 6, 5, 4.2, .20, .96, .1)),
        E('Practica el mismo truco hace meses', 'Truco', 6*CP, C(0, 26, 5, 4.6, .10, 1.0, 0), C(1.32, 34, 4, 6.0, .10, 1.42, 0), C(1.95, 36, 6, 4.9, .20, .84, 0), C(3.0, 38, 5, 4.4, .05, 1.0, 0), C(3.9, 41, 3, 5.6, 0, 1.40, 0), C(4.35, 42, 3, 6.4, 0, 1.62, 0), C(5.2, 44, 4, 4.0, 0, 1.16, 0), C(6.0, 26, 4, 3.4, -.10, 1.44, .05), C(6*CP, 16, 4, 3.3, -.10, 1.46, .05), tiembla=[(h('Truco'), .020), (h('Truco', 1), .012)]),
        E('Con el chicle se le pasa la mano', 'Globo', 5*CP, C(0, -40, 4, 3.4, 0, 1.18, .1), C(1.6, -58, 4, 3.6, 0, 1.30, .2), C(2.6, -66, 4, 5.0, 0, 1.45, .15), C(4.0, -62, 4, 5.6, -.05, 1.62, .15), C(4.7, -48, 6, 4.8, 0, 1.0, .1), C(5*CP, -30, 5, 3.4, 0, .84, .15), tiembla=[(h('Globo'), .012), (h('Globo', 1), .020)]),
        E('Frena por una familia de escarabajos', 'Cruce', 5*CP, C(0, -26, 14, 5.4, -.10, .66, .1), C(1.3, -24, 14, 5.0, -.10, .64, .2), C(2.4, -20, 14, 4.9, -.06, .72, .2), C(3.4, -19, 14, 4.8, -.05, .74, .2), C(4.1, -18, 15, 3.8, -.02, .56, .3), C(4.6, -17, 15, 3.8, 0, .58, .3), C(5.2, -15, 12, 4.9, .06, .78, .2), C(5*CP, -12, 11, 4.7, .12, .80, .2)),
        E('Baila con las rodillas', 'Baila_loop', 2*CP, C(0, -24, 4, 4.0, 0, 1.02, .05), C(2*CP, 18, 5, 3.7, 0, 1.04, .05)),
        E('Camina arrastrando el candado', 'Camina_loop', 2*CP, C(0, -64, 5, 4.4, 0, .92, -.15), C(2*CP, -34, 5, 4.0, 0, .98, -.10), vel=.96),
        E('Y si tiene apuro, patina', 'Patina_loop', 2*CP, C(0, -74, 5, 4.7, 0, 1.0, 0), C(2*CP, -46, 5, 4.3, 0, 1.04, 0), vel=3.2),
        E('Pelusa es calvo y siempre quiso una cresta', 'Cresta_de_Pelusa', 7*CP, C(0, -22, 8, 3.9, 0, .68, .2), C(1.6, -18, 8, 3.2, 0, .62, .25), C(2.9, -12, 8, 2.75, 0, .61, .32), C(4.0, -14, 8, 2.65, -.02, .60, .32), C(5.2, -28, 9, 2.6, -.05, .60, .36), C(6.8, -26, 8, 2.7, -.04, .64, .32), C(7.4, -18, 6, 2.9, 0, .72, .20), C(7*CP, -8, 5, 2.7, 0, .80, .15)),
        E('Cuando está triste, también se ríe', 'Risa_triste', 7*CP, C(0, 14, 4, 3.6, 0, 1.10, .1), C(1.5, 8, 3, 3.3, 0, 1.36, .12), C(2.8, 2, 3, 2.6, 0, 1.26, .15), C(4.6, -4, 4, 2.9, 0, 1.22, .12), C(5.9, -10, 4, 2.6, -.05, 1.22, .10), C(7.4, -14, 4, 2.6, -.05, 1.24, .10), C(7*CP, -8, 4, 3.1, 0, 1.14, .1), tiembla=[(h('Risa_triste'), .008)]),
        E('Se cubre con su señal... y revisa si se rayó', 'Bloqueo', 2*CP, C(0, -20, 4, 4.4, 0, 1.20, .1), C(.7, -14, 4, 4.2, 0, 1.18, .1), C(1.2, -8, 4, 3.0, 0, 1.10, .15), C(2*CP, 0, 4, 2.8, 0, 1.14, .15), tiembla=[(h('Bloqueo'), .02)]),
        E('Le pegan fuerte y le da risa', 'Golpe_fuerte', 3*CP, C(0, -44, 5, 5.0, 0, 1.12, -.05), C(.35, -43, 6, 5.0, -.02, 1.10, -.12), C(.9, -40, 7, 4.5, -.05, .84, -.25), C(2.4, -34, 6, 3.7, -.08, .86, -.2), C(3*CP, -26, 5, 4.0, 0, 1.02, 0), tiembla=[(.05, .02), (h('Golpe_fuerte', 1), .014)]),
        E('Mareada', 'Aturdido_loop', CP, C(0, -6, 4, 3.5, 0, 1.22, 0), C(CP, 14, 4, 3.2, 0, 1.24, 0)),
        E('Duerme en su patineta, y Pelusa en ella', 'Duerme_loop', 4*CP, C(0, -52, 16, 4.0, .05, .42, -.50), C(4*CP, -70, 18, 3.6, .05, .44, -.52)),
        E('Gana, y el premio es para Pelusa', 'Victoria', 6*CP, C(0, 12, 4, 4.4, 0, 1.12, 0), C(2.0, 6, 3, 4.9, 0, 1.32, 0), C(2.8, 4, 3, 4.0, 0, 1.24, .05), C(3.4, 2, 1, 4.2, 0, 1.46, .05), C(4.6, -4, 3, 3.6, 0, 1.38, .05), C(5.3, -10, 4, 3.7, 0, 1.0, .05), C(6.6, -6, 4, 3.4, 0, 1.06, .05), C(6*CP, 0, 3, 3.2, 0, 1.20, .05), tiembla=[(h('Victoria', 2), .016)]),
        E('Antes de caer, avisa cuándo vuelve', 'Muerte', 6*CP, C(0, -36, 6, 4.3, .05, 1.02, 0), C(1.6, -30, 6, 4.0, .10, 1.0, .05), C(2.6, -24, 7, 3.6, .15, .86, .1), C(3.6, -34, 10, 4.6, .10, .62, -.1), C(5.4, -30, 10, 3.6, .22, .56, 0), C(6*CP, -22, 9, 2.8, .36, .52, .15), tiembla=[(.05, .014), (h('Muerte', 2), .024)], apaga=.7),
    ]
    for e_, g_ in zip(V_, (212, 8, 340, 25, 0, 200, 330, 0, 0, 20, 345, 0, 10, 25, 196, 180, 0)): e_['campo'] = g_
    return dict(ataques=A, vida=V_)

# ------------------------------------------------------------------------------ rodaje: el del halcón, con el letrero que explica el ataque
FO, ORO = (34, 26, 44), (200, 240, 60)
def etiqueta(i, e):
    """Número y nombre; si es un ataque, su daño, una ficha por estado con su color y cómo se esquiva."""
    k = 3; tb = e.get('tabla'); p, pn = letra(27*k, 650), letra(24*k, 800); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); L = lambda t, f: d0.textlength(t, font=f); num = '' if e.get('_sin') and not tb else f'{i + 1:02d}' if not tb else f"{[q['clip'] for q in TB.ATAQUES].index(tb['clip']) + 1:02d}"
    if not tb:
        w, h = int(L(num, pn) + L(e['texto'], p) + 62*k), 48*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h//2, fill=232); I.putalpha(m); d = ImageDraw.Draw(I); d.text((22*k, h/2), num, font=pn, fill=(*ORO, 255), anchor='lm'); d.text((22*k + L(num, pn) + 16*k, h/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
    pf, pq, pd = letra(21*k, 750), letra(20*k, 600), letra(21*k, 700); da = '' if not tb['danio'] else (f"{tb['golpes']} de " if tb['golpes'] > 1 else '') + TB.num(tb['danio']) + (f" + {TB.num(tb['extra'])}" if tb.get('extra') and tb['golpes'] == 1 else '') + ' × ATQ'; F = [(TB.texto_estado(q), TB.color(q)) for q in tb['estados']] or [('Solo daño', '#cfc8dc')]; esq = ('Córtalo: ' if tb['clip'] == 'Pogo' else 'Esquiva: ') + tb['esquiva']
    w1 = L(num, pn) + 16*k + L(tb['nombre'], p) + (L(da, pd) + 26*k if da else 0); w2 = sum(L(t, pf) + 40*k for t, _ in F) + 9*k*(len(F) - 1); w3 = L(esq, pq); w, h = int(max(w1, w2, w3) + 46*k), 124*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22*k, fill=234); I.putalpha(m); d = ImageDraw.Draw(I); x = 22*k
    d.text((x, 25*k), num, font=pn, fill=(*ORO, 255), anchor='lm'); x += L(num, pn) + 16*k; d.text((x, 25*k), tb['nombre'], font=p, fill=(*CLARO, 255), anchor='lm'); x += L(tb['nombre'], p) + 26*k; da and d.text((x, 25*k), da, font=pd, fill=(255, 176, 214, 255), anchor='lm'); x = 20*k
    for t, c in F: c = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)); a = L(t, pf) + 40*k; d.rounded_rectangle((x, 45*k, x + a, 78*k), 16*k, fill=(*c, 255)); d.ellipse((x + 11*k, 57*k, x + 20*k, 66*k), fill=(*FO, 255)); d.text((x + 28*k, 61.5*k), t, font=pf, fill=(36, 18, 34, 255), anchor='lm'); x += a + 9*k
    d.text((22*k, 101*k), esq, font=pq, fill=(236, 230, 240, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
class Rodaje(PV.Rodaje):
    def __init__(s, video, i, e=None):
        PV._CAMPO = PV._CAMPO or Escenario(); PV._CAMPO.gira((e or guiones(tiempos())[video][i]).get('campo', 0))
        if (e or guiones(tiempos())[video][i]).get('vel'): PV._CAMPO.P = [(f_, M if q in ('terreno', 'vereda') or abs(M[0, 3]) > 2.75 else M + np.array([[0]*4, [0]*4, [0, 0, 0, 1e4], [0]*4]), q) for f_, M, q in PV._CAMPO.P]          # nada atravesado en su camino
        super().__init__(video, i, e); s.R = etiqueta(i, dict(s.e, _sin=video == 'ataques')); T = Image.new('RGBA', (1000, 74), (242, 238, 252, 0)); f = letra(48, 900)
        for dx, dy, col in ((2, 3, (34, 20, 44, 210)), (0, 0, (*CLARO, 255))): ImageDraw.Draw(T).text((2 + dx, 4 + dy), 'HIENA PUNK', font=f, fill=col)
        s.Tt = np.array(T)
for k_, v_ in dict(GLB=GLB, REC=REC, OUT=OUT, TIEMPOS=TIEMPOS, _lee=_lee, efectos=efectos, guiones=guiones, Aerodromo=Escenario, cielo_claro=tarde, Rodaje=Rodaje).items(): setattr(PV, k_, v_)
rodar, mirar, tiempos, lee_eventos = PV.rodar, PV.mirar, PV.tiempos, PV.lee_eventos
if __name__ == '__main__':
    sys.modules['punk_video'] = sys.modules['__main__']; a = sys.argv[1:]
    if a[0] == 'tiempos':
        import punk_clips; os.makedirs(OUT, exist_ok=True); q = lee_eventos(); [v['dichos'].extend([d[0] + .45, d[1], d[2] + .10, *d[3:]] for d in list(v['dichos'])) for v in q.values()]; q['_pega'] = {k: list(v) for k, v in punk_clips.estados().items()}; json.dump(q, open(TIEMPOS, 'w')); print({k: (len(v['golpes']), len(v['suelo'])) for k, v in q.items() if k[0] != '_'})
    elif a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] != '-' else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import punk_sonido; punk_sonido.junta(a[1], a[2])
