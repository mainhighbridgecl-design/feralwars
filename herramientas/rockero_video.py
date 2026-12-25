"""Videos del Jabalí Rockero: uno con sus ataques y otro con su personalidad. Todo va a 150 pulsos por minuto: cada escena dura un número entero
de medios compases y el golpe cae siempre en el primer tiempo del segundo compás, así la música pega junto con él sin correr nada.
En el de ataques, cada letrero dice el daño, el estado que pone con su color y cuánto dura, y cómo se esquiva; sale de rockero_tabla.py.
La cámara, el rodaje y las tomas son los del halcón (piloto_video.py).

Uso: python3 herramientas/rockero_video.py tiempos                                   saca del .glb dónde y cuándo pega cada cosa (correrlo primero y cada vez que cambie el modelo)
     python3 herramientas/rockero_video.py mirar <ataques|vida> 6 salida.jpg [escenas] [t0,t1]
     python3 herramientas/rockero_video.py prueba <video> <escena> 0.5,1.2 salida.jpg
     python3 herramientas/rockero_video.py rodar <video> [escenas] | junta <video> salida.mp4
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP
LP.MONT = LP.MONT if os.path.exists(LP.MONT) else os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
import piloto_video as PV
from piloto_video import *
from rockero_campo import Escenario, ocaso
import rockero_tabla as TB
GLB = os.environ.get('ROCKERO', os.path.join(RAIZ, 'arte3d/pruebas/rockero/Jabali_rockero.glb')); REC = os.environ.get('RECLUTA', os.path.join(RAIZ, 'arte3d/pruebas/rockero/Recluta_del_rockero.glb')); OUT = os.environ.get('SALIDA', '/tmp/rockero_video'); TIEMPOS = os.path.join(OUT, 'tiempos.json')
PUNTOS = ('Cabeza', 'Bateria', 'Cadera', 'PieD', 'PieI', 'ManoD', 'ManoI', 'Fusa', 'Cola3', 'Arma'); PUNTOS_R = PV.PUNTOS_R
HUM = lambda c, d, a: [[0, [*c, 0]], [.10, [*c, a]], [.5, [*d, a*.7]], [1, [*d, 0]]]
TIERRA = lambda a=.45: HUM((.50, .42, .40), (.66, .58, .58), a); NEGRO_ = lambda a=.55: HUM((.18, .15, .20), (.38, .34, .42), a); BLANCO_ = lambda a=.5: HUM((.90, .90, .98), (.97, .96, 1), a); ROSA = lambda a=.4: HUM((.98, .40, .62), (1, .62, .78), a); AZUL = lambda a=.35: HUM((.42, .58, .98), (.62, .74, 1), a)
FUEGO_ = [[0, [3.4, 2.6, 1.4, 0]], [.08, [3.2, 2.0, .7, .9]], [.35, [2.6, .9, .15, .8]], [.7, [1.2, .25, .05, .5]], [1, [.3, .06, .03, 0]]]
CHISPA_AZUL = [[0, [2.4, 3.2, 4.2, 1]], [.5, [.8, 1.6, 3.4, .9]], [1, [.2, .5, 1.6, 0]]]; ORO_ = [[0, [4, 3.6, 2.4, 1]], [.5, [3.4, 2.2, .8, .9]], [1, [1.8, .8, .2, 0]]]
COLORES = ([1, .34, .66], [1, .68, .26], [.30, .92, .80], [.70, .95, .32], [.55, .50, 1])

# ------------------------------------------------------------------------------ partículas
def polvo(t, p, n=26, r=.25, v=(.8, 2.8), tam=(.20, .58), a=.42, **k): return emisor(nombre='polvo', nodo='Mundo', pos=[p[0], .05, p[2]], tex='humo', add=False, ventana=[t, t + .05], una_vez=True, cantidad=n, vida=.80, forma='anillo', anillo=[r, .05], vel_radial=list(v), vel=[.1, .5], abre=25, amort=2.8, tam=list(tam), curva=CRECE, rampa=TIERRA(a), giro=[-1, 1], suave=.18, **k)
def estela(nodo, a, b, rampa=None, n=60, tam=(.06, .16)): return emisor(nombre='estela', nodo=nodo, pos=[0, 0, 0], sin_escala=True, tex='humo', add=False, ventana=[a, b], cantidad=n, vida=.45, radio=.02, vel=[0, .12], abre=180, tam=list(tam), curva=CRECE, rampa=rampa or BLANCO_(.34), giro=[-1, 1], suave=.10)
def soplo(t0, t1, p, d, n=60, v=(2, 5), rampa=None, r=.30, tam=(.18, .50), nodo='Mundo'): return emisor(nombre='soplo', nodo=nodo, pos=list(p), tex='humo', add=False, ventana=[t0, t1], cantidad=n, vida=.55, radio=r, vel=list(v), dir=list(d), abre=10, amort=1.8, tam=list(tam), curva=CRECE, rampa=rampa or BLANCO_(.26), giro=[-1, 1], suave=.2)
def llamas(t0, t1, p, caja, n=130, alto=1.0): return [emisor(nombre='llamas', nodo='Mundo', pos=list(p), tex='llama', ventana=[t0, t1], cantidad=n, vida=.60, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=10, vel=[.5*alto, 1.5*alto], tam=[.16, .36], curva=[[0, .5], [.3, 1], [1, .25]], rampa=FUEGO_, giro=[-.4, .4], suave=.12), emisor(nombre='humito', nodo='Mundo', pos=[p[0], p[1] + .5, p[2]], tex='humo', add=False, ventana=[t0 + .1, t1], cantidad=n//4, vida=1.0, forma='caja', caja=list(caja), dir=[0, 1, 0], abre=12, vel=[.5, 1.2], tam=[.2, .5], curva=CRECE, rampa=NEGRO_(.28), giro=[-1, 1], suave=.2), luz(nodo='Mundo', pos=[p[0], .5, p[2]], color=[1, .55, .2], energia=1.5, alcance=2.6, ventana=[t0, t1], curva_t=[[t0, 0], [t0 + .15, 1], [t1 - .3, .9], [t1, 0]], parpadeo=.25)]
def fuente(t, p, d=.9, n=150, alto=4.2):
    """Una fuente de chispas de escenario, de las frías."""
    return [emisor(nombre='fuente', nodo='Mundo', pos=[p[0], .05, p[1]], tex='trazo', ventana=[t, t + d], cantidad=n, vida=.75, radio=.03, vel=[alto*.75, alto], dir=[0, 1, 0], abre=9, grav=[0, -4.6, 0], alinear=True, estira=.06, tam=[.035, .07], rampa=ORO_), luz(nodo='Mundo', pos=[p[0], 1.0, p[1]], color=[1, .82, .5], energia=1.2, alcance=2.2, ventana=[t, t + d + .3], curva_t=[[t, 0], [t + .08, 1], [t + d, .8], [t + d + .3, 0]], parpadeo=.3)]
def luces_(t0, n, paso=.4, e=1.5, z=.6, alto=2.3):
    """Luces de concierto: un color por pulso, saltando de lado a lado."""
    return [luz(nodo='Mundo', pos=[1.3*(-1)**k, alto, z], color=list(COLORES[k % 5]), energia=e, alcance=3.6, ventana=[t0 + paso*k, t0 + paso*k + paso*1.3], curva_t=[[t0 + paso*k, 0], [t0 + paso*k + .04, 1], [t0 + paso*(k + 1), .45], [t0 + paso*(k + 1.3), 0]]) for k in range(n)]
def confeti(t, n=60): return [emisor(nombre=f'confeti{i}', nodo='Mundo', pos=[.5*(-1)**i, 2.6, .3], tex='trazo', add=False, ventana=[t, t + .10], una_vez=True, cantidad=n//5, vida=2.6, radio=.5, vel=[.4, 1.6], dir=[0, .6, .2], abre=120, grav=[0, -1.5, 0], amort=1.6, turb=.8, tam=[.05, .09], giro=[-6, 6], rampa=[[0, [*c, 1]], [.85, [*c, 1]], [1, [*c, 0]]]) for i, c in enumerate(COLORES)]

# ------------------------------------------------------------------------------ dónde y cuándo pega: se lee del modelo ya animado
PAL = ('FxPum', 'FxCrac', 'FxChan', 'FxTon', 'FxSkri', 'FxBom', 'FxTin', 'FxTss', 'FxGroa', 'FxPlaf', 'FxFlop', 'FxZas', 'FxSolo', 'FxAlerta', 'FxEpa', 'FxOtra', 'FxGracias')
def _lee(L):
    a, b = Escena(GLB), Escena(REC); r = {}; ix = {q['name']: k for k, q in enumerate(a.nodos)}; ib = {q['name']: k for k, q in enumerate(b.nodos)}; es = [n for n in ix if n.startswith(('FxEst', 'FxOnda', 'FxPiso', *PAL))]
    for c in L:
        antes = {}; G, S, P = [], [], []; N = int(round(a.duracion(c)*60)) + 1; Q, R = [], []
        for k in range(N):
            t = k/60; M = a.pose(c, t)
            if k % 2 == 0:
                Q.append([[round(float(x), 3) for x in M[ix[n]][:3, 3]] for n in PUNTOS])
                if c in b.anims: Mb = b.pose(c, t); R.append([[round(float(x), 3) for x in Mb[ib[n]][:3, 3]] for n in PUNTOS_R if n in ib] if np.linalg.norm(Mb[ib['Torax']][:3, 0]) > .1 else None)
            for n in es:
                m = M[ix[n]]; s = float(np.linalg.norm(m[:3, 0])); v = s > .06
                if v and not antes.get(n) and k > 0: (S if n.startswith(('FxOnda', 'FxPiso')) else G if n.startswith('FxEst') else P).append([round(t, 3), *(round(float(x), 3) for x in m[:3, 3]), round(s, 2)] + ([n] if n.startswith(PAL) else []))
                antes[n] = v
        r[c] = dict(golpes=G, suelo=S, dichos=P, dura=round(float(a.duracion(c)), 3), va=Q, riv=R)
    return r

def efectos(clip, T):
    """Polvo, humo, chispas y luces en el mismo cuadro de cada cosa. Los efectos con forma están en el modelo; los que se deshacen, aquí."""
    f = Fx(); q = T[clip]; I = T['_pega'].get(clip, []); at = lambda t, n=0: q['va'][min(len(q['va']) - 1, int(t*30))][n]; riv = lambda t: (q['riv'][min(len(q['riv']) - 1, int(t*30))] or [[0, 1, 2]]*3)[1]; at_ = clip in TB.DE
    for t, x, y, z, s in q['suelo']: f += polvo(t, (x, 0, z), 14 + int(8*min(s, 2)), .12 + .1*min(s, 2), (.6, 1.4 + .8*min(s, 2)), (.16, .46), .34)
    if at_:
        for t in dict(Puas_de_regalo=I[1:2], Platillazo=I[1:3], Barro_en_primera_fila=I[1:2], Balada_triste=[], Acople=[], Grito_gutural=[]).get(clip, I[:5]): p = riv(t); f += chispas(t, (p[0], max(.5, p[1]), p[2] - .18), 26, .8, (0, .4, .2), 90)
    if clip in ('Hachazo', 'Riff_de_hachazos', 'Molinete'): f += [polvo(t, (0, 0, .8), 24, .15) for t in I]
    elif clip == 'Acorde_de_poder': h = I[0]; f += [soplo(h, h + .30, (0, .75, .7), (0, 0, 1), 90, (4, 8)), polvo(h + .05, (0, 0, .9), 30, .2, (1.0, 3.2)), emisor(nombre='frena', nodo='Mundo', pos=[0, .05, riv(h)[2] + .9], tex='humo', add=False, ventana=[h + .05, h + .6], cantidad=60, vida=.6, radio=.25, vel=[.3, 1.2], dir=[0, .6, -1], abre=40, tam=[.14, .4], curva=CRECE, rampa=TIERRA(.36), giro=[-1, 1], suave=.15)]
    elif clip == 'Puas_de_regalo': f += [estela(f'FxPua{i}', I[0], I[1] + .05, n=26, tam=(.03, .09)) for i in range(5)]
    elif clip == 'Mosh': h = I[0]; f += [emisor(nombre='trota', nodo='Mundo', pos=[0, .05, .6], tex='humo', add=False, ventana=[h - .7, h], cantidad=70, vida=.6, forma='caja', caja=[.25, .02, .7], dir=[0, .5, -1], abre=30, vel=[.6, 1.8], tam=[.14, .40], curva=CRECE, rampa=TIERRA(.38), giro=[-1, 1], suave=.2), polvo(h, riv(h), 40, .25, (1.0, 3.4))]
    elif clip == 'Colmillazo': p = riv(I[1]); f += [polvo(I[0], (0, 0, .8), 24, .12), soplo(I[0], I[0] + .25, (0, .5, 1.1), (0, 1, .1), 40, (2, 5), r=.2), polvo(I[1], (p[0], 0, p[2]), 46, .30, (1.0, 3.4))]
    elif clip == 'Acople': h = I[0]; f += [soplo(h, h + .8, (0, .85, .5), (0, .05, 1), 90, (3, 6), AZUL(.26)), emisor(nombre='corto', nodo='Ampli', pos=[0, .28, .1], tex='trazo', ventana=[h - .1, h + 1.0], cantidad=80, vida=.35, radio=.10, vel=[1.0, 3.0], dir=[0, .6, .6], abre=80, grav=[0, -5, 0], alinear=True, estira=.05, tam=[.02, .045], rampa=CHISPA_AZUL)]
    elif clip == 'Bombo': f += [polvo(t, (0, 0, .1), 36, .35 + .15*i, (1.4, 3.6)) for i, t in enumerate(I)]
    elif clip == 'Cuerda_suelta': f += [chispas(I[1], (0, 1.0, .7), 30, .8, (0, .4, .4), 90)]
    elif clip == 'Platillazo': f += [estela('FxPlato', I[0] - .3, I[-1], n=90, tam=(.05, .13))]
    elif clip == 'Parlante_plantado': f += [soplo(t, t + .12, (0, .5, 1.0), (0, .05, 1), 34, (2.5, 5.5), tam=(.12, .36)) for t in I] + luces_(I[0], 9, .4, .8)
    elif clip == 'Salto_del_escenario': h = I[0]; f += [polvo(h - .55, (0, 0, .1), 22, .15), polvo(h, (0, 0, riv(h)[2]), 70, .45, (1.4, 4.6), (.25, .75), .46), chispas(h, (0, .2, riv(h)[2]), 50, 1.2, (0, .8, 0), 100)]
    elif clip == 'Grito_gutural': h = I[0]; f += [soplo(h, h + .9, (0, 1.12, .75), (0, -.04, 1), 110, (3, 7), ROSA(.30), r=.12), emisor(nombre='saliva', nodo='Mundo', pos=[0, 1.10, .72], tex='gota', add=False, ventana=[h, h + .7], cantidad=50, vida=.6, radio=.05, vel=[2.0, 4.6], dir=[0, .1, 1], abre=18, grav=[0, -4, 0], tam=[.02, .045], rampa=[[0, [.92, .96, 1, .9]], [1, [.92, .96, 1, 0]]])]
    elif clip == 'Balada_triste': f += [emisor(nombre='bruma', nodo='Mundo', pos=[0, .10, .6], tex='humo', add=False, ventana=[I[0], I[1]], cantidad=60, vida=1.6, forma='anillo', anillo=[1.6, .8], vel_radial=[-.1, .3], vel=[.02, .12], tam=[.5, 1.2], curva=CRECE, rampa=AZUL(.20), giro=[-.5, .5], suave=.35), luz(nodo='Mundo', pos=[0, 2.2, .5], color=[.45, .6, 1], energia=1.1, alcance=3.6, ventana=[I[0] - .4, I[1] + .3], curva_t=[[I[0] - .4, 0], [I[0] + .2, 1], [I[1], .9], [I[1] + .3, 0]])] + [luz(nodo='Mundo', pos=[0, 2.2, .5], color=[1, .8, .4], energia=1.2, alcance=3.4, ventana=[I[1], 6.4], curva_t=[[I[1], 0], [I[1] + .2, 1], [6.0, .5], [6.4, 0]])]
    elif clip == 'Barro_en_primera_fila': a, h = I; p = riv(h); f += [emisor(nombre='barro', nodo='Mundo', pos=[0, .10, .55], tex='gota', add=False, ventana=[a, a + .10], una_vez=True, cantidad=70, vida=.8, radio=.12, vel=[2.6, 5.6], dir=[0, .7, 1], abre=20, grav=[0, -9, 0], tam=[.04, .11], giro=[-4, 4], rampa=[[0, [.36, .25, .18, 1]], [.85, [.32, .22, .16, 1]], [1, [.3, .2, .15, 0]]]), emisor(nombre='plaf', nodo='Mundo', pos=[p[0], 1.0, p[2]], tex='gota', add=False, ventana=[h, h + .05], una_vez=True, cantidad=60, vida=.7, radio=.10, vel=[1.0, 3.2], dir=[0, .5, 0], abre=140, grav=[0, -8, 0], tam=[.04, .10], rampa=[[0, [.36, .25, .18, 1]], [.85, [.32, .22, .16, 1]], [1, [.3, .2, .15, 0]]])]
    elif clip == 'Derrape_de_rodillas':
        f += [emisor(nombre='raspa', nodo=n, pos=[0, -.10, 0], sin_escala=True, tex='trazo', ventana=[1.44, 2.5], cantidad=130, vida=.4, radio=.04, vel=[1.6, 4.2], dir=[0, .5, -1], abre=26, grav=[0, -5, 0], alinear=True, estira=.05, tam=[.025, .055], rampa=ORO_) for n in ('PiernaD', 'PiernaI')] + llamas(1.7, 4.2, (0, .06, 2.7), (.16, .02, 1.7), 170, .8) + [emisor(nombre='humo_pant', nodo='Mundo', pos=[0, .15, 4.7], tex='humo', add=False, ventana=[2.4, 4.0], cantidad=40, vida=1.0, radio=.18, vel=[.3, .8], dir=[0, 1, 0], abre=20, tam=[.12, .38], curva=CRECE, rampa=NEGRO_(.34), giro=[-1, 1], suave=.2)]
    elif clip == 'Solo_final':
        h, r = I; f += luces_(1.6, 8, .4, 1.5) + luces_(4.8, 3, .4, 2.0) + [x for p in ((-1.45, -.5), (1.45, -.5)) for x in fuente(h, p, 1.0)] + [polvo(h, (0, 0, .1), 80, .5, (1.8, 5.4), (.25, .8), .44), soplo(h, h + .3, (0, .8, .6), (0, 0, 1), 60, (4, 8)), luz(nodo='Mundo', pos=[0, 1.4, .8], color=[1, .85, .45], energia=2.4, alcance=4.6, ventana=[h, h + .5], curva_t=[[h, 1], [h + .5, 0]])]
    # ------------------------------------------------------------------ la vida
    elif clip == 'Te_vio': f += luces_(I[2], 2, .4, 1.0)
    elif clip == 'Prueba_de_sonido': c = I[2]; f += [emisor(nombre='corto', nodo='Ampli', pos=[0, .28, .1], tex='trazo', ventana=[c, c + .9], cantidad=70, vida=.35, radio=.10, vel=[1.0, 3.0], dir=[0, .6, .6], abre=80, grav=[0, -5, 0], alinear=True, estira=.05, tam=[.02, .045], rampa=CHISPA_AZUL)]
    elif clip == 'Miedo_escenico': r = I[1]; f += [polvo(I[0], (.1, 0, .4), 1, .05, (.1, .2), (.05, .1), .01), polvo(r, (0, 0, .1), 40, .3)] + luces_(r, 6, .4, 1.3) + [x for p in ((-1.35, -.4), (1.35, -.4)) for x in fuente(r, p, .8, 120, 3.6)]
    elif clip == 'Headbang_loop': f += luces_(-1.6, 14, .4, 1.3)
    elif clip == 'Se_peina': f += [emisor(nombre='pst', nodo='Cabeza', pos=[0, .40, .02], tex='humo', add=False, ventana=[I[2] + .1, I[2] + .2], una_vez=True, cantidad=14, vida=.7, radio=.08, vel=[.2, .6], dir=[0, 1, 0], abre=70, tam=[.05, .16], curva=CRECE, rampa=BLANCO_(.30), giro=[-1, 1], suave=.1)]
    elif clip == 'Victoria': f += luces_(0, 6, .4, 1.4) + luces_(9.6, 4, .4, 1.4) + [x for p in ((-1.45, -.4), (1.45, -.4)) for x in fuente(I[0], p, .8, 120, 3.8)] + confeti(9.62) + [x for p in ((-1.45, -.4), (1.45, -.4)) for x in fuente(9.6, p, 1.0, 130, 3.8)]
    elif clip == 'Golpe_fuerte': f += [polvo(I[1], (0, 0, -.5), 34, .3)]
    elif clip == 'Muerte': f += [polvo(2.05, (0, 0, 0), 18, .15, (.4, 1.4)), polvo(I[2] + .34, (0, 0, -.7), 50, .35, (.8, 2.8))]
    elif clip == 'Correr_loop': f += emisor(nombre='pasos', nodo='Mundo', pos=[0, .05, -.15], tex='humo', add=False, ventana=[-1, 9], cantidad=40, vida=.55, radio=.10, dir=[0, .35, -1], abre=26, vel=[1.6, 3.4], amort=1.5, tam=[.12, .34], curva=CRECE, rampa=TIERRA(.34), giro=[-1, 1], suave=.2)
    if clip in ('Golpe', 'Bloqueo', 'Golpe_fuerte', 'Muerte'):
        for t, x, y, z, s in q['golpes'][:1]: f += chispas(t, (x, y, z), 20, .8, (0, .3, -.4), 80); f += fogonazo(t, (x, y, z), .30, dura=.10)
    return f.dic()

# ------------------------------------------------------------------------------ guion
def guiones(T):
    I = T['_pega']; h = lambda c, i=0: I[c][i]
    def A_(c, *g, gr=(0,), a=.008, t1=4.0, **k): k.setdefault('suelta', 99.0); return dict(E(TB.DE[c]['nombre'], c, t1, Auto(*g, **k), tiembla=[(h(c, i), a*2.4) for i in gr], lento=[]), tabla=TB.DE[c])
    A = [
        E('Su guitarra es un hacha y siempre pega a ritmo', 'Idle_loop', 3.2, C(0, 14, 4, 4.8, -.40, 1.20, 0), C(1.6, 4, 4, 4.4, -.25, 1.10, 0), C(3.2, -16, 3, 3.6, -.06, 1.04, 0), titulo=True, campo=-14),
        E('Fusa marca el ritmo: cuando cuenta, prepárate', 'Te_vio', 3.2, C(0, 14, 4, 3.4, 0, 1.0, 0), C(.75, 12, 3, 2.8, 0, 1.14, .05), C(1.2, 8, 4, 3.6, 0, .98, .05), C(2.3, -10, 4, 3.8, 0, .96, .1), C(3.2, -22, 4, 3.5, 0, 1.0, .1), tiembla=[(2.4, .016)]),
        A_('Hachazo', (0, -46, 6, 1), (1.6, -58, 6, .98), (3.2, -46, 6, 1), t1=3.2, a=.012),
        A_('Riff_de_hachazos', (0, -50, 6, 1), (1.6, -62, 6, 1), (2.6, -54, 7, 1), (4.0, -44, 7, 1), gr=(0, 1, 2)),
        A_('Acorde_de_poder', (0, -40, 6, 1), (1.5, -54, 6, 1), (4.0, -46, 7, 1), a=.012, tomas=((2.2, 'golpe', ((2.2, -96, 6, 1), (9, -84, 6, 1)), 3.6, 6.0),)),
        A_('Puas_de_regalo', (0, -44, 6, 1), (1.6, -58, 6, 1), (4.0, -46, 6, 1), gr=(1,)),
        A_('Mosh', (0, -58, 6, 1), (1.3, -66, 6, 1), (4.0, -52, 7, 1), a=.014),
        A_('Colmillazo', (0, -52, 5, 1), (1.6, -64, 4, 1), (4.0, -50, 6, 1), gr=(0, 1), a=.012, t1=4.8),
        A_('Acople', (0, -38, 6, 1), (1.4, -50, 7, 1), (4.0, -42, 7, 1)),
        A_('Bombo', (0, -36, 10, 1), (1.6, -46, 12, 1), (4.0, -36, 10, 1), gr=(0, 1, 2), a=.012),
        A_('Cuerda_suelta', (0, -46, 6, 1), (1.6, -58, 6, 1), (4.0, -48, 6, 1), gr=(0, 1)),
        A_('Platillazo', (0, -40, 7, 1), (1.6, -52, 8, 1), (4.0, -44, 7, 1), gr=(0, 2)),
        A_('Parlante_plantado', (0, -36, 7, 1), (1.6, -48, 8, 1), (4.0, -56, 7, 1), (5.6, -44, 7, 1), gr=(0, 1, 2, 3, 4), a=.006, t1=5.6),
        A_('Salto_del_escenario', (0, -56, 6, 1), (1.2, -62, 5, 1), (1.7, -60, 6, 1.12), (2.5, -56, 7, 1.12), (4.0, -48, 8, 1), a=.018),
        A_('Molinete', (0, -32, 12, 1), (1.6, -40, 14, 1), (4.0, -30, 11, 1), gr=(0, 1)),
        A_('Grito_gutural', (0, -38, 5, 1), (1.5, -52, 6, 1), (4.0, -46, 7, 1), a=.012, tomas=((2.4, 'golpe', ((2.4, -84, 6, 1), (9, -70, 6, 1)), 4.4, 7.0),)),
        A_('Balada_triste', (0, -30, 6, 1), (1.6, -40, 7, 1), (4.6, -34, 6, 1), (6.4, -24, 5, 1), gr=(), t1=6.4, tomas=((3.2, 'solo', ((3.2, -52, 4, 1), (4.8, -46, 3, 1)), 2.7, 3.6), (4.8, 'dos', ((4.8, -48, 6, 1), (6.4, -40, 6, 1)), 3.4, 9))),
        A_('Barro_en_primera_fila', (0, -46, 6, 1), (1.6, -58, 7, 1), (4.0, -48, 6, 1), gr=(0, 1), tomas=((2.2, 'golpe', ((2.2, -100, 6, 1.12), (9, -88, 6, 1.12)), 4.4, 6.4),)),
        A_('Derrape_de_rodillas', (0, -52, 7, 1), (1.6, -64, 7, 1), (2.8, -58, 7, 1), (4.8, -50, 7, 1), a=.014, t1=4.8, tomas=((2.8, 'solo', ((2.8, -38, 5, 1), (4.8, -26, 5, 1)), 3.0, 4.8),)),
        A_('Solo_final', (0, -30, 8, 1), (1.6, -36, 9, 1), (4.8, -44, 11, 1), (6.0, -36, 9, 1), (9.6, -30, 7, 1), a=.020, t1=9.6, tomas=((1.6, 'solo', ((1.6, -62, 3, 1), (3.2, -46, 3, 1)), 2.7, 3.6), (3.2, 'dos', ((3.2, -34, 9, 1), (5.9, -46, 10, 1)), 3.4, 11), (5.9, 'solo', ((5.9, -52, 4, 1), (7.4, -46, 4, 1)), 2.7, 3.6), (7.4, 'dos', ((7.4, -58, 6, 1), (9.6, -48, 5, 1)), 3.0, 7))),
        E('Gracias, los quiero. Digo... ¡rock!', 'Saludo', 4.0, C(0, 14, 4, 3.6, 0, 1.0, 0), C(1.2, 10, 3, 2.9, 0, 1.12, .02), C(4.0, 6, 3, 2.7, 0, 1.14, .02), apaga=.5),
    ]
    B = [
        E('El rockero más duro del pantano. O eso dice', 'Idle_loop', 3.2, C(0, 14, 4, 4.8, -.50, 1.18, 0), C(1.6, 6, 4, 4.0, -.20, 1.12, 0), C(3.2, -8, 3, 3.0, -.02, 1.12, .02), titulo=True),
        E('Uno, dos... probando', 'Prueba_de_sonido', 6.4, C(0, 30, 4, 3.6, 0, .98, .1), C(1.6, 34, 3, 2.8, 0, 1.08, .2), C(2.7, 26, 3, 3.0, 0, 1.08, .2), C(2.8, 14, 5, 4.6, 0, 1.16, 0, 'd'), C(3.9, 16, 5, 4.4, 0, 1.12, 0), C(4.3, 18, 3, 3.1, 0, 1.04, .05), C(6.4, 12, 3, 3.1, 0, 1.06, .1), tiembla=[(2.8, .012)]),
        E('Le da pánico salir al escenario. Fusa lo arregla', 'Miedo_escenico', 8.0, C(0, 8, 4, 4.0, .10, .98, .2), C(1.8, 12, 4, 3.4, .10, 1.02, .2), C(3.4, 6, 3, 2.7, .10, 1.10, .2), C(4.0, 4, 3, 2.6, .10, 1.10, .2, 'd'), C(4.8, 4, 4, 3.0, .05, 1.06, .1), C(5.5, 34, 4, 4.7, 0, 1.18, .1), C(6.4, 32, 4, 4.4, 0, 1.10, .1), C(8.0, 16, 4, 3.8, 0, 1.02, .1), tiembla=[(4.0, .02), (5.6, .022)]),
        E('Afina de oído. A veces la cuerda gana', 'Afina', 6.4, C(0, -20, 5, 3.3, .05, .98, .1), C(2.8, -30, 5, 2.8, .05, 1.02, .15), C(3.2, -16, 4, 2.9, 0, 1.12, .1, 'd'), C(4.8, -4, 4, 2.8, 0, 1.12, .08), C(6.4, 10, 4, 3.4, 0, 1.0, .05)),
        E('Su cresta dice cómo se siente', 'Se_peina', 8.0, C(0, 16, 5, 3.8, .05, .92, .1), C(1.8, 12, 4, 3.2, 0, 1.12, .05), C(4.4, 6, 3, 2.7, 0, 1.24, .02), C(5.5, 4, 3, 3.3, .08, 1.24, .02), C(6.3, 2, 3, 3.1, .04, 1.24, .02), C(8.0, -4, 3, 2.9, 0, 1.16, .02)),
        E('Firma autógrafos aunque nadie se los pida', 'Firma_autografos', 6.4, C(0, -14, 5, 3.6, -.05, .92, .1), C(1.8, -20, 5, 2.8, -.02, .96, .2), C(3.4, -10, 4, 3.0, 0, .98, .2), C(4.0, -10, 5, 3.6, -.10, .84, .25), C(4.5, -12, 6, 4.5, -.24, .60, .3), C(6.4, -18, 7, 4.2, -.30, .54, .4)),
        E('Tiene un solo admirador, y le escribió una carta', 'La_carta', 8.0, C(0, 14, 4, 3.6, 0, .98, .1), C(1.6, 12, 5, 2.8, 0, 1.06, .15), C(3.6, 4, 4, 2.4, 0, 1.12, .2), C(5.0, -2, 4, 2.5, 0, 1.10, .15), C(6.6, 4, 4, 2.7, 0, 1.08, .1), C(8.0, 10, 4, 3.3, 0, 1.0, .1)),
        E('¡A sacudir la cresta!', 'Headbang_loop', 3.2, C(0, -26, 4, 3.9, 0, .98, .05), C(3.2, 20, 5, 3.4, 0, 1.02, .05)),
        E('Camina tocando', 'Caminar_loop', 1.6, C(0, -58, 5, 4.2, 0, .90, 0), C(1.6, -36, 5, 3.8, 0, .92, 0), vel=.50),
        E('Corre con el hacha al hombro', 'Correr_loop', 1.6, C(0, -74, 5, 4.6, 0, .94, 0), C(1.6, -48, 5, 4.2, 0, .94, 0), vel=2.4),
        E('Se cubre con la guitarra... y revisa si se rayó', 'Bloqueo', 2.4, C(0, -20, 4, 3.4, 0, .96, .1), C(.8, -14, 4, 2.9, 0, 1.02, .15), C(2.4, -6, 4, 2.7, 0, 1.04, .15), tiembla=[(.2, .02)]),
        E('Le pegan fuerte y vuelve al compás', 'Golpe_fuerte', 3.2, C(0, -44, 5, 4.0, 0, .84, 0), C(.6, -40, 7, 4.0, 0, .62, -.25), C(3.2, -26, 5, 3.7, 0, .92, 0), tiembla=[(.04, .02), (.60, .014)]),
        E('Mareado', 'Aturdido_loop', 1.6, C(0, -6, 4, 3.3, 0, 1.12, 0), C(1.6, 14, 4, 3.0, 0, 1.14, 0)),
        E('Cuando nadie mira, toca canciones de cuna', 'Cancion_de_cuna', 9.6, C(0, 14, 4, 3.8, 0, .98, .05), C(1.6, 10, 4, 3.0, 0, 1.08, .08), C(4.6, 0, 4, 2.6, 0, 1.18, .08), C(6.6, -4, 3, 2.5, 0, 1.18, .08), C(6.8, -4, 3, 2.7, 0, 1.12, .08, 'd'), C(8.0, 2, 3, 2.9, 0, 1.10, .08), C(9.6, 6, 3, 2.7, 0, 1.16, .08)),
        E('Duerme con antifaz y sin soltarla', 'Duerme_loop', 4.8, C(0, 46, 16, 3.8, .10, .34, -.30), C(4.8, 66, 18, 3.4, .10, .36, -.36)),
        E('Gana y espera los aplausos', 'Victoria', 11.2, C(0, 10, 3, 4.2, 0, 1.06, 0), C(2.2, 6, 3, 3.9, 0, 1.04, 0), C(4.4, 8, 3, 3.4, 0, 1.0, 0), C(6.2, 4, 3, 2.9, 0, 1.08, .02), C(6.8, -6, 4, 3.4, -.10, .92, .10), C(7.8, -16, 5, 4.5, -.30, .62, .25), C(9.5, -12, 5, 4.6, -.26, .66, .15), C(11.2, -4, 4, 4.7, -.16, .76, .1), tiembla=[(1.6, .02), (9.6, .02)]),
        E('Al final, Fusa le toca su último redoble', 'Muerte', 8.0, C(0, -34, 5, 3.8, 0, .94, 0), C(1.6, -28, 4, 3.4, 0, .96, 0), C(2.4, -40, 6, 4.0, 0, .66, -.1), C(3.4, 50, 14, 3.9, 0, .46, -.35, 'd'), C(5.0, 58, 16, 3.0, 0, .60, -.42), C(8.0, 66, 17, 2.7, 0, .66, -.42), tiembla=[(.05, .014), (2.74, .024)], apaga=.7),
    ]
    for e_, g_ in zip(B, (212, 30, 0, 330, 20, 0, 345, 0, 0, 0, 25, 10, 0, 340, 300, 0, 0)): e_['campo'] = g_
    return dict(ataques=A, vida=B)

# ------------------------------------------------------------------------------ rodaje: el del halcón, con el letrero que explica el ataque
FO, ORO = (44, 22, 40), (255, 196, 84)
def etiqueta(i, e):
    """Número y nombre; si es un ataque, su daño, una ficha por estado con su color y cómo se esquiva."""
    k = 3; tb = e.get('tabla'); p, pn = letra(27*k, 650), letra(24*k, 800); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); L = lambda t, f: d0.textlength(t, font=f); num = f'{i + 1:02d}' if not tb else f"{[q['clip'] for q in TB.ATAQUES].index(tb['clip']) + 1:02d}"
    if not tb:
        w, h = int(L(num, pn) + L(e['texto'], p) + 62*k), 48*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h//2, fill=232); I.putalpha(m); d = ImageDraw.Draw(I); d.text((22*k, h/2), num, font=pn, fill=(*ORO, 255), anchor='lm'); d.text((22*k + L(num, pn) + 16*k, h/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
    pf, pq, pd = letra(21*k, 750), letra(20*k, 600), letra(21*k, 700); da = 'se cura 6 %' if tb['clip'] == 'Balada_triste' else '' if not tb['danio'] else (f"{tb['golpes']} de " if tb['golpes'] > 1 else '') + TB.num(tb['danio']) + (f" + {TB.num(tb['extra'])}" if tb.get('extra') and tb['golpes'] == 1 else '') + ' × ATQ'; F = [(TB.texto_estado(q), TB.color(q)) for q in tb['estados']] or [('Solo daño', '#cfc8dc')]; esq = 'Esquiva: ' + tb['esquiva']
    w1 = L(num, pn) + 16*k + L(tb['nombre'], p) + (L(da, pd) + 26*k if da else 0); w2 = sum(L(t, pf) + 40*k for t, _ in F) + 9*k*(len(F) - 1); w3 = L(esq, pq); w, h = int(max(w1, w2, w3) + 46*k), 124*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22*k, fill=234); I.putalpha(m); d = ImageDraw.Draw(I); x = 22*k
    d.text((x, 25*k), num, font=pn, fill=(*ORO, 255), anchor='lm'); x += L(num, pn) + 16*k; d.text((x, 25*k), tb['nombre'], font=p, fill=(*CLARO, 255), anchor='lm'); x += L(tb['nombre'], p) + 26*k; da and d.text((x, 25*k), da, font=pd, fill=(255, 210, 160, 255), anchor='lm'); x = 20*k
    for t, c in F: c = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)); a = L(t, pf) + 40*k; d.rounded_rectangle((x, 45*k, x + a, 78*k), 16*k, fill=(*c, 255)); d.ellipse((x + 11*k, 57*k, x + 20*k, 66*k), fill=(*FO, 255)); d.text((x + 28*k, 61.5*k), t, font=pf, fill=(36, 18, 34, 255), anchor='lm'); x += a + 9*k
    d.text((22*k, 101*k), esq, font=pq, fill=(240, 222, 232, 255), anchor='lm'); return np.array(I.resize((w//k, h//k), Image.LANCZOS))
class Rodaje(PV.Rodaje):
    def __init__(s, video, i, e=None):
        PV._CAMPO = PV._CAMPO or Escenario(); PV._CAMPO.gira((e or guiones(tiempos())[video][i]).get('campo', 0))
        if (e or guiones(tiempos())[video][i]).get('vel'): PV._CAMPO.P = [(f_, M if q not in ('mangle', 'telon') or abs(M[0, 3]) > 6 else M + np.array([[0]*4, [0]*4, [0, 0, 0, 1e4], [0]*4]), q) for f_, M, q in PV._CAMPO.P]          # nada de árboles arriba de la tarima
        super().__init__(video, i, e); s.R = etiqueta(i, s.e); T = Image.new('RGBA', (1000, 74), (242, 238, 252, 0)); f = letra(48, 900)
        for dx, dy, col in ((2, 3, (50, 16, 40, 210)), (0, 0, (*CLARO, 255))): ImageDraw.Draw(T).text((2 + dx, 4 + dy), 'JABALÍ ROCKERO', font=f, fill=col)
        s.Tt = np.array(T)
for k_, v_ in dict(GLB=GLB, REC=REC, OUT=OUT, TIEMPOS=TIEMPOS, _lee=_lee, efectos=efectos, guiones=guiones, Aerodromo=Escenario, cielo_claro=ocaso, Rodaje=Rodaje).items(): setattr(PV, k_, v_)
rodar, mirar, tiempos, lee_eventos = PV.rodar, PV.mirar, PV.tiempos, PV.lee_eventos
if __name__ == '__main__':
    sys.modules['rockero_video'] = sys.modules['__main__']; a = sys.argv[1:]
    if a[0] == 'tiempos':
        import rockero_clips; os.makedirs(OUT, exist_ok=True); q = lee_eventos(); [v['dichos'].extend([d[0] + .45, d[1], d[2] + .10, *d[3:]] for d in list(v['dichos'])) for v in q.values()]; q['_pega'] = {k: list(v) for k, v in rockero_clips.estados().items()}; json.dump(q, open(TIEMPOS, 'w')); print({k: (len(v['golpes']), len(v['suelo'])) for k, v in q.items() if k[0] != '_'})
    elif a[0] == 'mirar': mirar(a[1], int(a[2]), a[3], [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] != '-' else None, tramos=tuple(float(x) for x in a[5].split(',')) if len(a) > 5 else None)
    elif a[0] == 'prueba': r = Rodaje(a[1], int(a[2])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[3].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[4], quality=88)
    elif a[0] == 'rodar': rodar(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import rockero_sonido; rockero_sonido.junta(a[1], a[2])
