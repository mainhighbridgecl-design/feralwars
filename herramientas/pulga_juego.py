"""Pulga Luchadora para el juego: escribe arte3d/monstruos/pulga_luchadora/modelo.glb, juego/datos/ataques_pulga_luchadora.json y sus sonidos.

    python3 herramientas/pulga_juego.py [modelo] [tabla] [sonido]          (sin nada: los tres)

Ocupa el lugar de la «pulga_gigante» de cajas (Ciénaga, Nv 17): conserva su id, sus lugares, lo que suelta y su carta. La Pulga de la selva sigue con la malla de antes, por eso el modelo
nuevo va en otra carpeta. Daño, estados y esperas son los de pulga_tabla.py; los segundos y los tamaños, los de pulga_ataques.py. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import simplifica; simplifica.usar()
import diseno_al_juego as D
from diseno_al_juego import de_tabla, estados, en
from ataques_monstruos import g
import pulga_tabla as TB
QUIEN = 'pulga_luchadora'; E = 1.15; Q = TB.DE
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte'); FUERA = ('Duerme_loop',)
MUDAS = ('FxMarca*', 'FxLleno*', 'FxFranja', 'FxCuna*', 'FxCruz', 'FxVa*', 'FxPaf', 'FxPum', 'FxHuella', 'FxCiego*', 'FxDebil', 'FxLento', 'FxZeta*')          # los avisos los dibuja el juego; lo que le pasaba al rival, también
GESTOS = dict(Posa=2.5, Relevo_sola=1.5, Se_rasca=2.5, Peine=2, Lava_la_mascara=1.5, Entrena=2, Firma=2)

def rival(clip, t):
    """La cadera del rival mientras lo lleva en el Avión: del suelo a los hombros, dos vueltas y afuera (pulga_ataques.RIVAL)."""
    c, s = 1.10, 2.42; sube = min(1.0, max(0.0, (t - c)/.40)); u = sube*sube*(3 - 2*sube); vuelta = 720*max(0.0, min(1.0, (t - 1.46)/(s - 1.46)))**1.15; a = math.radians(vuelta)
    p = np.array([0, .80, 1.20])*(1 - u) + np.array([.10*math.sin(a), 1.62, .42*math.cos(a)])*u; y = math.radians(180 - 90*u) + a*u; x = math.radians(-90*u); cy, sy, cx, sx = math.cos(y/2), math.sin(y/2), math.cos(x/2), math.sin(x/2)
    return p, (sx*cy, cx*sy, -sx*sy, cx*cy)

def ataques():
    A = {}; s = lambda c: estados(Q[c]); d = lambda c: Q[c]['danio']
    A['manazo'] = de_tabla(Q['Manazo'], [g(.87, d('Manazo'), r=.75)], z=1.45, de=0, hasta=2.3, peso=6, corta=1.4, grupo='basico', entra=.8)
    A['patadas'] = de_tabla(Q['Patadas'], [g(1.15, 1.1, *s('Patadas'), r=.75)], z=1.85, de=.8, hasta=3.0, peso=3, corta=2.4, entra=1.0)
    A['resortera'] = de_tabla(Q['Resortera'], [g(1.52, 1.3, *s('Resortera'), forma='franja', largo=3.6*E, ancho=.55)], z=3.1, de=2.4, hasta=4.6, peso=3, corta=2.9, entra=1.1)
    A['plancha'] = de_tabla(Q['Plancha'], [g(2.05, 1.2, *s('Plancha'), r=1.3*E)], z=2.30, de=2.0, hasta=6.0, peso=2.5, corta=3.8, entra=3.4, viaja=(.6, 1.7))
    A['avion'] = de_tabla(Q['Avion'], [g(2.42, 1.2, r=.9)], z=1.38, de=0, hasta=2.2, peso=2, corta=3.7, entra=.7, aviso=1.1, agarre=dict(t=1.10, hasta=2.42, estado='elevado', r=.9))
    A['cuenta'] = de_tabla(Q['Cuenta_de_tres'], [g(1.12, .4, r=.65), g(1.58, .4, r=.65), g(2.10, .4, *s('Cuenta_de_tres'), r=.65)], z=2.10, de=1.0, hasta=3.4, peso=2, corta=3.5, entra=1.0)
    A['capazo'] = de_tabla(Q['Capazo'], [g(1.26, .35, forma='propio', r=1.6*E), g(1.62, .35, *s('Capazo'), forma='propio', r=1.6*E)], z=1.2, de=0, hasta=1.7, peso=2, corta=2.5, entra=.1)
    A['cinturonazo'] = de_tabla(Q['Cinturonazo'], [g(1.16, 1.0, *s('Cinturonazo'), forma='propio', r=1.95*E, cono=92)], z=1.5, de=0, hasta=2.1, peso=2.5, corta=2.2, entra=.1)
    A['pica_pica'] = de_tabla(Q['Pica_pica'], [g(1.48, .3, *s('Pica_pica'), forma='propio', r=3.0*E, cono=60)], z=2.0, de=.8, hasta=3.2, peso=2, corta=3.0, entra=.1)
    R_ = ((1.84, -.62, 1.45, .46), (2.02, .58, 2.0, .46), (2.2, -.5, 2.6, .46), (2.38, .62, 3.15, .46), (2.64, 0, 2.66, .62))
    A['ronchas'] = de_tabla(Q['Ronchas'], [g(t, .3, r=r*E, en=en(x, z, 2.66, E)) for t, x, z, r in R_], z=2.66, de=1.6, hasta=5.0, peso=2, corta=3.3, entra=1.9)
    A['roncha_mayor'] = de_tabla(Q['Roncha_mayor'], [g(1.42, .2, r=.6), g(3.42, 1.1, si=0)], z=2.75, de=1.8, hasta=5.0, peso=2, corta=4.1, entra=1.8)
    A['destello'] = de_tabla(Q['Destello'], [g(1.24, .2, *s('Destello'), forma='propio', r=4.2, mira=70)], z=2.0, de=.8, hasta=4.0, peso=1.5, corta=2.9, entra=.1)
    A['ola'] = de_tabla(Q['Ola_de_picazon'], [g(1.86, .6, *s('Ola_de_picazon'), forma='propio', r=3.4, salta=1)], z=2.0, de=0, hasta=3.2, peso=1.5, corta=2.8, entra=.1)
    A['esquinas'] = de_tabla(Q['Cuatro_esquinas'], [g(1.92, 1.2, r=.85, equis=1, largo=1.75*E, ancho=.5)], z=2.45, de=1.4, hasta=4.8, peso=1.5, corta=3.3, entra=1.9)
    A['invasion'] = de_tabla(Q['Invasion'], [g(1.76, .5, *s('Invasion'), r=1.2*E)], z=2.55, de=1.4, hasta=4.8, peso=1.5, corta=3.9, entra=1.8)
    A['siglo'] = de_tabla(Q['Caida_del_siglo'], [g(3.75, 2.0, *s('Caida_del_siglo'), forma='propio', r=3.4)], z=1.2, de=0, hasta=3.2, peso=3, corta=7.2, entra=.1, abierto=[4.0, 6.6])
    A['relevo'] = de_tabla(Q['Relevo'], [g(2.54, .9, *s('Relevo'), forma='franja', largo=4.4*E, ancho=.75)], z=3.0, de=1.6, hasta=4.6, peso=2, corta=5.6, entra=1.1)
    for a in A.values():
        for q in a['golpes']:
            for k in ('largo', 'ancho'):
                if k in q: q[k] = round(q[k], 2)
    return A

PULGA = dict(id=QUIEN, nombre='Pulga Luchadora', modelo='pulga/Pulga_luchadora.glb', rival=rival, escala=E, raiz='Pulga_luchadora', camina=.92, corre=2.75, corre_desde=1.9, ficha=dict(nivel=17, rango='normal', velocidad=3.0, alto=1.6, radio=.45, alcance=1.75),
    respiro=(.6, 1.2), gestos=GESTOS, sorpresa=('Te_vio', 1.15, 2.6), gana=('Victoria', 1.0, 4.6), quieto=('Guardia', 1.0), aparte={})

def tabla(): D.tabla(dict(PULGA, ataques=ataques()), NOMBRES, FUERA)

def modelo():
    d = D.Diseno('pulga/Pulga_luchadora.glb'); P = {'Cabeza': 1.5, 'Mandibula': 1.4, 'Ojo*': 2.2, 'Parpado*': 1.6, 'Pupila*': 2.2, 'Ceja*': 1.5, 'RoCara': 1.6, 'Ro*': 1.2, 'Capa*': .8, 'Cinturon': 1.3, 'Mano*': 1.3, 'Antena*': 1.3}
    print(d.escribir(f'arte3d/monstruos/{QUIEN}/modelo.glb', clips=NOMBRES, quita=FUERA, fuera=MUDAS, entera=(34000, P, 26), niveles=[('PielMedia', 12000, P, 45, .015), ('PielBaja', 4200, P, 70, .07)], efectos=(14000, {}, 40), flojos={'Capa*': .014, 'Antena*': .012, 'Lazo*': .012, 'Cresta*': .008, 'RoCapa': .012, 'RoGancho*': .008}))

def sonido():
    import pulga_sonido as S, pulga_clips as K
    from ardilla_sonido import SR
    nada = np.zeros(int(.05*SR))
    for n in ('miau', 'maulla', 'aire_gato', 'tos', 'caida', 'maullido', 'pasos_g'):          # lo que hacía el rival no va
        if hasattr(S, n): setattr(S, n, (lambda *a, **k: []) if n == 'pasos_g' else (lambda *a, **k: nada))
    T = {q[0]: q[1] for q in K.LISTA}; mix, pico = S.mix, S.pico
    D.sonidos(QUIEN, S.efectos, {c: d for c, d in T.items()}, GESTOS, dict(alerta=(S.arriba()*.8, -11), herido1=(S.ay_()*.8, -11), herido2=(S.gr(.3, 260, 330)*.8, -11), pega=(S.palmada()*.85, -9), golpazo=(pico(mix(S.porrazo(1.1), S.lona(.9)*.8))*.85, -6)),
        corta=dict(Manazo=.87, Patadas=1.13, Resortera=1.50, Cinturonazo=1.15), otros=dict(te_vio=('Te_vio', 2.6, -11), victoria=('Victoria', 4.6, -11), muere=('Muerte', 3.4, -9)))

if __name__ == '__main__':
    for q in (sys.argv[1:] or ['modelo', 'tabla', 'sonido']): dict(modelo=modelo, tabla=tabla, sonido=sonido)[q]()
