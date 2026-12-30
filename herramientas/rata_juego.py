"""Rata de granero para el juego: escribe arte3d/monstruos/rata_granjera/modelo.glb, juego/datos/ataques_rata_granjera.json y sus sonidos.

    python3 herramientas/rata_juego.py [modelo] [tabla] [sonido]          (sin nada: los tres)

Ocupa el lugar de la «rata_granero» de cajas (Pueblo Tejado, Nv 8): conserva su id, sus lugares, lo que suelta y su carta. La Rata de las ruinas y la del desierto siguen con la
malla de antes, por eso el modelo nuevo va en otra carpeta. La mueve juego3d/combate/criatura_disenada.gd. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.
Es de los primeros que se encuentran: pega poco, avisa largo y ningún ataque deja sin mando más de medio segundo.
"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import simplifica; simplifica.usar()
import diseno_al_juego as D
from ataques_monstruos import g, ataque
QUIEN = 'rata_granjera'
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Festeja='Victoria'); FUERA = ('Duerme_loop', 'Derrotado_loop'); MUDAS = ('FxAviso', 'FxMarca')          # el aviso del piso lo dibuja el juego
GESTOS = dict(Olfatea=2, Rasca=2, Mazorca=2.5, Cascabel=2, Ratonera=1.5, Roe_horca=2, Pulga=1.5)
RATA = dict(id=QUIEN, nombre='Rata de granero', modelo='rata/Rata_granero.glb', rival=None, escala=1.4, raiz='Rata', camina=.61, corre=2.3, corre_desde=1.7, ficha=dict(nivel=8, rango='normal', velocidad=2.6, alto=1.4, radio=.45, alcance=1.35),
    respiro=(.7, 1.4), gestos=GESTOS, sorpresa=('Te_vio', 1.0, 1.55), gana=('Victoria', 1.0, 2.6), quieto=('Idle', 1.5), aparte={},
    ataques=dict(
        horcazo=ataque('Horcazo', 'Horcazo', [g(.70, .8, r=.6)], z=.98, de=0, hasta=2.1, peso=4, espera=1.6, aviso=.70, corta=1.2, grupo='basico', entra=.7, esquiva='Retrocede cuando echa la horca atrás.'),
        mordisco=ataque('Mordisco', 'Mordisco', [g(.56, .7, r=.55)], z=.62, de=0, hasta=1.5, peso=3, espera=1.6, aviso=.66, corta=1.0, grupo='basico', entra=.6, esquiva='Retrocede cuando abre la boca.'),
        barrido=ataque('Barrido', 'Barrido', [g(.86, .6, ('empujado', .3, 1.2), forma='propio', r=1.65)], z=1.0, de=0, hasta=1.7, peso=2, espera=8, aviso=.95, corta=1.55, entra=.1, esquiva='Aléjate: la horca da la vuelta entera.'),
        ratonerazo=ataque('Ratonerazo', 'Ratonerazo', [g(.88, .5, ('frenado', 2, 30), r=.85)], z=.75, de=0, hasta=1.8, peso=2, espera=10, aviso=.90, corta=1.45, entra=.8, esquiva='Retrocede cuando la ratonera de la cola se abre.'),
        peste=ataque('Peste', 'Estornudo', [g(1.25, .15, ('veneno', 2.5, .3), forma='propio', r=2.3)], z=1.2, de=0, hasta=2.1, peso=1.5, espera=16, aviso=1.25, corta=2.2, entra=.1, cono=100, esquiva='Ponte a su espalda mientras toma aire.'),
        llamada=ataque('Llamada', 'Llamada del granero', [g(1.72, .5, ('frenado', 1.5, 35), forma='franja', largo=2.8, ancho=.62)], z=1.5, de=1.0, hasta=2.7, peso=1.5, espera=15, aviso=1.55, corta=2.5, entra=.1, vida=.8, esquiva='Hazte a un lado: las ratitas corren derecho.'),
        granos=ataque('Granos', 'Metralla de maíz', [g(1.18, .2, forma='franja', largo=3.0, ancho=.5), g(1.33, .2, forma='franja', largo=3.0, ancho=.5), g(1.48, .2, forma='franja', largo=3.0, ancho=.5)], z=1.6, de=1.5, hasta=2.9, peso=2.5, espera=9, aviso=1.0, corta=1.8, entra=.1,
            esquiva='Hazte a un lado cuando infla los cachetes.'),
        tres=ataque('Tres_estocadas', 'Tres estocadas', [g(.58, .3, r=.7), g(1.08, .3, r=.7, en=[0, .1]), g(1.62, .5, r=.7, en=[0, .3])], z=1.08, de=0, hasta=2.2, peso=2, espera=8, aviso=.80, corta=2.0, entra=.8, vida=.85, esquiva='Un paso al lado: las tres van derecho.'),
        embestida=ataque('Embestida', 'Embestida', [g(1.32, .9, ('empujado', .35, 1.8), forma='franja', largo=3.6, ancho=.6)], z=2.37, de=2.2, hasta=4.0, peso=2.5, espera=11, aviso=1.15, corta=2.2, entra=.9, esquiva='Hazte a un lado cuando rasca el piso.'),
        caida=ataque('Caida_del_cielo', 'Caída del cielo', [g(1.95, 1.0, r=1.1)], z=1.30, de=1.4, hasta=4.0, peso=1.5, espera=14, aviso=1.75, corta=2.7, entra=2.4, viaja=(.62, 1.6), vida=.7, esquiva='Corre cuando la marca deja de seguirte.'),
        remolino=ataque('Remolino', 'Remolino', [g(1.62, .9, ('derribado', .5), r=1.0)], z=1.0, de=0, hasta=2.2, peso=1.5, espera=14, aviso=1.35, corta=2.15, entra=.8, vida=.6, esquiva='Aléjate mientras hace girar la horca.'),
        lanzamiento=ataque('Lanzamiento', 'La horca con soga', [g(1.22, .5, forma='franja', largo=2.7, ancho=.45), g(1.75, .2, ('atraido', .35), si=0)], z=1.45, de=1.6, hasta=2.7, peso=2, espera=12, aviso=1.05, corta=2.6, entra=.8, trae=1.2, esquiva='Hazte a un lado: vuela derecho y te trae de vuelta.')))

def tabla(): D.tabla(RATA, NOMBRES, FUERA, cadera='Cuerpo')

def modelo():
    d = D.Diseno('rata/Rata_granero.glb'); P = {'Sombrero': 1.3, 'Cabeza': 1.5, 'Mandibula': 1.4, 'Ojo*': 2.0, 'Parpado*': 1.5, 'Ceja*': 1.4, 'Horca': 1.6, 'Mano*': 1.4, 'Bigotes': 3.0, 'Jiron*': 1.3}
    print(d.escribir(f'arte3d/monstruos/{QUIEN}/modelo.glb', clips=NOMBRES, quita=FUERA, fuera=MUDAS, entera=(22000, P, 26), niveles=[('PielMedia', 9000, P, 45, .01), ('PielBaja', 2900, P, 70, .05)], efectos=(6000, {}, 40)))

def sonido():
    import rata_sonido as S, rata_video as V, rata_clips as K
    T = {n: t for n, t, _ in K.CLIPS}; ESC = {e['clip']: i for i, e in reversed(list(enumerate(V.ESCENAS)))}; mix, pico = S.mix, S.pico
    MAS = {'Olfatea': [(S.husmea(4), .4, .3), (S.husmea(3), 1.8, .3)], 'Rasca': [(S.ras(.05, 2200), .4 + .11*k, .28) for k in range(9)], 'Mazorca': [(S.roe(1.2), .9, .35), (S.eructo(), 2.9, .3)], 'Cascabel': [(S.cascabel(5), .6, .3), (S.risa(3), 1.6, .25)],
           'Ratonera': [(S.trampa(), 1.95, .5), (S.chilla(2400, .3), 2.0, .4)], 'Roe_horca': [(S.roe(1.6), .5, .35)], 'Pulga': [(S.ras(.06, 2600), .6 + .14*k, .25) for k in range(5)], 'Mordisco': [(S.fuu(.18, 500, 2000), .36, .4), (S.chilla(1500, .14), .3, .35), (S.madera(1500, .05), .56, .5)],
           'Peste': [(S.husmea(4, .10), .2, .4), (S.estornudo(), 1.2, .8), (S.soplido(.8, 200, 900, .9, .4), 1.3, .3)], 'Llamada': [(S.piso(), .6, .7), (S.chilla(2000, .5), .85, .5)] + [(S.chilla(2600 + 200*k, .08), 1.2 + .15*k, .3) for k in range(6)],
           'Granos': [(S.roe(.5), .4, .5)] + [(S.fuu(.06, 900, 3800), 1.0 + .045*k, .4) for k in range(10)], 'Te_vio': [(S.chilla(1400, .12), .08, .35), (S.husmea(2), .25, .2), (S.pico(S.mix(S.chilla(1900, .6), S.soplido(.7, 1500, 4200, .8, .3)*.8)), .5, .6), (S.cascabel(3), .55, .2)]}
    def llama(p, c):
        if c in MAS: [p(*q) for q in MAS[c]]
        elif c in ESC: S.efectos(type('Z', (), dict(poner=staticmethod(lambda x, t, v=.5, pan=0.0, rev=.16: p(x, t, v)))), ESC[c], 0.0, T[c])
        else: raise SystemExit('sin sonido: ' + c)
    D.sonidos(QUIEN, llama, T, GESTOS, dict(alerta=(S.chilla(2100, .2)*.8, -11), herido1=(S.chilla(2300, .14)*.8, -11), herido2=(S.chilla(1900, .18)*.8, -11), victoria=(S.risa(6)*.8, -12),
        pega=(pico(mix(S.golpe_seco(230, 95, .16, .6, 2600), S.tin(1800, .2)*.25))*.85, -9), golpazo=(pico(mix(S.golpe_seco(170, 60, .28, .8, 2400), S.pum(150, 45, .4)*.8))*.85, -6)),
        corta=dict(Horcazo=.70, Mordisco=.6, Barrido=1.1, Tres_estocadas=99), otros=dict(te_vio=('Te_vio', 1.55, -11), muere=('Muerte', 3.4, -9)))

if __name__ == '__main__':
    for q in (sys.argv[1:] or ['modelo', 'tabla', 'sonido']): dict(modelo=modelo, tabla=tabla, sonido=sonido)[q]()
