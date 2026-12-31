"""Caracol Ermitaño para el juego: escribe arte3d/monstruos/caracol_ermitano/modelo.glb, juego/datos/ataques_caracol_ermitano.json y sus sonidos.

    python3 herramientas/caracol_juego.py [modelo] [tabla] [sonido]          (sin nada: los tres)

Ocupa el lugar del «caracol_barro» de cajas (Ciénaga, Nv 18): conserva su id, sus lugares, lo que suelta y su carta. Daño, estados y esperas son los de caracol_tabla.py; los segundos y los
tamaños, los de caracol_ataques.py. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr. Para perseguir se desliza sobre su baba.
"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import simplifica; simplifica.usar()
import diseno_al_juego as D
from diseno_al_juego import de_tabla, estados, en
from ataques_monstruos import g
import caracol_tabla as TB
QUIEN = 'caracol_ermitano'; E = 1.15; Q = TB.DE
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Deslizar_loop='Correr_loop', Baila='Victoria'); FUERA = ('Duerme_loop', 'Se_esconde', 'Escondido_loop', 'Espia', 'Sale')
MUDAS = ('FxMarca*', 'FxLleno*', 'FxFranja', 'FxCuna*', 'FxDebil', 'FxLento', 'FxCiego*', 'FxMira')          # los avisos los dibuja el juego; lo que le pasaba al rival, también
GESTOS = dict(Contador=2.5, Toma_te=2.5, Buenas_noches=1.5)

def ataques():
    A = {}; s = lambda c: estados(Q[c]); solo = lambda c, n: [q for q in s(c) if q[0] == n]
    A['farolazo'] = de_tabla(Q['Farolazo'], [g(.87, .8, r=.75)], z=1.40, de=0, hasta=2.3, peso=6, corta=1.6, grupo='basico', entra=.7)
    A['bigotazo'] = de_tabla(Q['Bigotazo'], [g(.92, .45, forma='propio', r=1.95*E, cono=92), g(1.36, .45, *s('Bigotazo'), forma='propio', r=1.95*E, cono=92)], z=1.4, de=0, hasta=2.0, peso=3, corta=2.1, entra=.1)
    A['portazo'] = de_tabla(Q['Portazo'], [g(1.55, 1.1, *s('Portazo'), forma='propio', r=1.7*E, cono=92)], z=1.2, de=0, hasta=1.7, peso=2.5, corta=3.0, entra=.1)
    A['cuello'] = de_tabla(Q['Cuello_de_resorte'], [g(1.36, 1.3, *s('Cuello_de_resorte'), forma='franja', largo=3.1*E, ancho=.42)], z=2.5, de=1.6, hasta=3.5, peso=3, corta=2.7, entra=.8)
    A['concha'] = de_tabla(Q['Concha_rodante'], [g(1.56, .6, *solo('Concha_rodante', 'derribado'), forma='franja', largo=4.4*E, ancho=.6), g(2.36, .4, *solo('Concha_rodante', 'frenado'), forma='franja', largo=4.4*E, ancho=.6)], z=2.6, de=1.6, hasta=4.2, peso=2.5, corta=4.6, entra=1.2,
        charco=dict(golpe=0, z=2.4, r=1.1, s=3, color='#7a5a34', estados=[dict(tipo='frenado', s=.8, valor=35)]))
    A['templazo'] = de_tabla(Q['Templazo'], [g(1.46, 1.2, *s('Templazo'), forma='propio', r=2.2*E)], z=1.3, de=0, hasta=2.2, peso=2, corta=3.0, entra=.1)
    A['campanazo'] = de_tabla(Q['Campanazo'], [g(1.98, 1.4, *s('Campanazo'), r=1.0*E)], z=2.0, de=.8, hasta=3.4, peso=2, corta=3.5, entra=1.1)
    A['coletazo'] = de_tabla(Q['Coletazo'], [g(1.12, .6, *s('Coletazo'), forma='propio', r=1.9*E, salta=1)], z=1.3, de=0, hasta=2.0, peso=2, corta=2.5, entra=.1)
    A['baba'] = de_tabla(Q['Rastro_de_baba'], [g(2.95, .2, *s('Rastro_de_baba'), r=1.75*E)], z=1.75, de=.6, hasta=3.4, peso=1.5, corta=3.7, entra=1.4, aviso=2.2, charco=dict(golpe=0, r=round(1.75*E, 2), s=4, color='#8fc46a', estados=[dict(tipo='frenado', s=.8, valor=45)]))
    A['shhh'] = de_tabla(Q['Shhh'], [g(1.42, .3, *s('Shhh'), forma='propio', r=3.4, cono=70)], z=2.0, de=.6, hasta=3.2, peso=1.5, corta=2.4, entra=.1)
    A['fatuos'] = de_tabla(Q['Fuegos_fatuos'], [g(t, .35, *(s('Fuegos_fatuos') if t > 2.3 else []), r=.8*E) for t in (1.62, 1.86, 2.10, 2.34)], z=2.75, de=1.8, hasta=5.0, peso=2, corta=3.4, entra=1.8)
    A['burbujas'] = de_tabla(Q['Burbujas_de_pantano'], [g(t, .25, *(s('Burbujas_de_pantano') if t > 2.1 else []), r=1.35*E) for t in (1.46, 1.62, 1.78, 1.94, 2.14)], z=2.42, de=1.4, hasta=4.6, peso=2, corta=3.3, entra=1.8)
    L = ((-.95, 1.75), (.9, 2.95), (.1, 1.65), (-.8, 3.1), (1.05, 1.95), (.15, 3.45), (-1.15, 2.45), (.35, 2.45), (-.3, 2.55)); A['gotas'] = de_tabla(Q['Lluvia_de_un_siglo'], [g(round(1.62 + .2*i, 2), .3, r=.46*E, en=en(x, z, 2.5, E)) for i, (x, z) in enumerate(L)], z=2.5, de=1.6, hasta=4.8, peso=2, corta=4.2, entra=1.9)
    A['espiral'] = de_tabla(Q['Espiral_de_barro'], [g(1.40, .3, *solo('Espiral_de_barro', 'atraido'), r=1.95*E), g(2.45, .6, *solo('Espiral_de_barro', 'enredado'), r=1.2*E)], z=2.55, de=1.4, hasta=4.6, peso=1.5, corta=3.7, entra=1.7, trae=round(2.55*E, 2))
    A['meditacion'] = de_tabla(Q['Meditacion'], [g(2.40, 0, forma='propio', r=.3)], z=1.0, de=0, hasta=6.0, peso=2.5, corta=2.5, entra=.1, aviso=1.8, despues=[(.8, .55)], cura=dict(de=.7, a=2.38, parte=.10, corta_con=3), abierto=[0, 0])
    A['hora'] = de_tabla(Q['La_hora_del_silencio'], [g(3.72, 2.0, *s('La_hora_del_silencio'), forma='propio', r=3.4)], z=1.2, de=0, hasta=3.2, peso=3, corta=6.9, entra=.1, abierto=[4.0, 6.5])
    A['silencio'] = de_tabla(Q['Silencio'], [g(1.62, .5, *s('Silencio'), forma='propio', r=4.2, cono=92)], z=2.0, de=0, hasta=3.8, peso=2, corta=5.8, entra=.1)
    for a in A.values():
        for q in a['golpes']:
            for k in ('largo', 'ancho'):
                if k in q: q[k] = round(q[k], 2)
    del A['meditacion']['abierto']; return A

CARACOL = dict(id=QUIEN, nombre='Caracol Ermitaño', modelo='caracol/Caracol_ermitano.glb', rival=None, escala=E, raiz='Caracol_ermitano', camina=.35, corre=2.6, corre_desde=1.0, ficha=dict(nivel=18, rango='normal', velocidad=1.6, alto=1.85, radio=.6, alcance=1.75),
    respiro=(.8, 1.5), gestos=GESTOS, sorpresa=('Te_vio', 1.1, 2.6), gana=('Victoria', 1.0, 6.6), quieto=('Idle', 1.3), aparte={})

def tabla(): D.tabla(dict(CARACOL, ataques=ataques()), NOMBRES, FUERA, cadera='Cuello')

def modelo():
    d = D.Diseno('caracol/Caracol_ermitano.glb'); P = {'Cabeza': 1.4, 'Mandibula': 1.4, 'Ojo*': 2.0, 'Parpado*': 1.5, 'Pupila*': 2.0, 'Ceja*': 1.4, 'Cachete*': 1.4, 'RtCabeza': 1.4, 'Templo': 1.0, 'Letrero': 1.3, 'Farol': 1.3}
    print(d.escribir(f'arte3d/monstruos/{QUIEN}/modelo.glb', clips=NOMBRES, quita=FUERA, fuera=MUDAS, entera=(40000, P, 26), niveles=[('PielMedia', 14000, P, 45, .02), ('PielBaja', 5000, P, 70, .09)], efectos=(14000, {}, 40), flojos={'Bigote*': .010, 'Barba*': .010, 'Fleco*': .010, 'Luz*': .012, 'Ropa*': .012, 'Pie[0-9]*': .008, 'Rt*': .006}))

def sonido():
    import caracol_sonido as S, caracol_clips as K
    from ardilla_sonido import SR
    nada = np.zeros(int(.05*SR))
    for n in ('miau', 'maulla', 'aire_gato', 'tos', 'caida', 'pasos_g'):          # lo que hacía el rival no va
        setattr(S, n, (lambda *a, **k: []) if n == 'pasos_g' else (lambda *a, **k: nada))
    d = D.Diseno('caracol/Caracol_ermitano.glb'); T = {c: d.dura(c) for c in d.clips}
    D.sonidos(QUIEN, S.efectos, T, GESTOS, dict(alerta=(S.hm()*.8, -10), herido1=(S.ay()*.8, -10), herido2=(S.ough()*.8, -10), pega=(S.pico(S.mix(S.porrazo(1.1), S.madera(420, .1)*.5))*.85, -9), golpazo=(S.portazo(.9)*.85, -6)),
        corta=dict(Farolazo=.86, Cuello_de_resorte=1.35, Concha_rodante=99), otros=dict(te_vio=('Te_vio', 2.6, -11), victoria=('Baila', 6.6, -12), muere=('Muerte', 4.0, -9)))

if __name__ == '__main__':
    for q in (sys.argv[1:] or ['modelo', 'tabla', 'sonido']): dict(modelo=modelo, tabla=tabla, sonido=sonido)[q]()
