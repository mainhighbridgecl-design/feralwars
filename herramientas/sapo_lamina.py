"""Láminas del Sapo barquero: el diseño (con detalles y expresiones) y sus acciones.

Uso: python3 herramientas/sapo_lamina.py diseno|acciones [salida.jpg] [sapo.glb]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/sapo/Sapo_barquero.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/sapo/modelo.glb')
TITULO = ('Nv 15', 'SAPO BARQUERO')

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import sapo, sapo_clips as A
    H = [('Idle_loop', A.T_IDLE, A.p_idle)]
    P = dict(retrato=('gruñon', dict(cabeza=(2, -14, 6), cuello=(0, -6, 0), parp=(-.05, .04), ceja=(18, 4), buche=1.15, pupila=(1.25, .75), sonrisa=(-.6, .2))))
    for n in EMOCIONES: P[n] = (n, dict(cabeza=(0, -8, 4)))
    P['mareado'] = ('mareado', dict(cabeza=(6, 6, 18), ojos=(20, 10), boca=18)); P['nocaut'] = ('nocaut', dict(cabeza=(-6, -6, -14), buche=.7))
    P['enojado'] = ('enojado', dict(boca=22, buche=1.8)); P['triste'] = ('triste', dict(cabeza=(4, -8, 6), boca=4, buche=.9)); P['feliz'] = ('feliz', dict(boca=10))
    for n, (e, k) in P.items(): H.append((n, .1, lambda t, e=e, k=k: A.con_cara(e, 1.0, .1, **k)))
    m = sapo.construir(False); A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'sapo_lamina.glb'); m.escribir(f); return f
EMOCIONES = ('feliz', 'enojado', 'triste', 'asustado', 'enamorado', 'mareado', 'contento', 'asco', 'sorpresa', 'duda', 'burlon', 'orgulloso', 'nocaut')
NOMBRES = dict(feliz='feliz', enojado='enojado', triste='triste', asustado='asustado', enamorado='enamorado (de la plata)', mareado='mareado', contento='contento', asco='asco',
               sorpresa='sorprendido', duda='no entiende nada', burlon='burlón', orgulloso='orgulloso', nocaut='fuera de combate')

def emociones(salida):
    F = Foto(posar()); L = Lamina(2400, 140 + 3*590 + 20, *TITULO, 'lo que siente: pupilas, comisuras, mejillas, cejas y señales')
    sel = ('feliz', 'enojado', 'triste', 'asustado', 'enamorado', 'mareado', 'contento', 'asco', 'sorpresa', 'duda', 'burlon', 'orgulloso')
    for i, n in enumerate(sel):
        x = 20 + (i % 4)*595; y = 140 + (i//4)*590
        L.panel(x, y, 575, 570, F(575, 570, n, .05, -14, 4, 1.18, (.01, .60, .06)), NOMBRES[n], tam=30)
    L.guardar(salida)

def diseno(salida):
    F = Foto(posar()); V = Foto(ANTES, dict(ganancia=1.0, emision=.22)); L = Lamina(2400, 2052, *TITULO, 'nuevo diseño, hecho desde cero'); c = 'retrato'
    L.panel(20, 140, 1000, 1000, F(1000, 1000, c, 0, -24, 6, 2.15, (.03, .42, 0)))
    L.panel(716, 838, 276, 276, V(276, 276, None, 0, -30, 10, 2.4, (0, .30, 0), clave=30), borde=7); L.pastilla(730, 850, 'antes', 28)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((24, 6, 2.35, (0, .42, 0), 'de frente'), (-90, 4, 2.4, (0, .40, -.02), 'de perfil'), (160, 12, 2.4, (0, .42, -.05), 'por atrás'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    for i, (g, a, d, fo, tx) in enumerate(((-35, 4, .62, (-.15, .40, .12), 'placa de barquero y anzuelo en el labio'), (62, 6, .75, (.15, .48, .14), 'pipa de caña y pañuelo de lunares'), (-30, 32, .70, (.02, .70, -.04), 'nenúfar con flor... y su mosca'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (g, a, d, fo, tx, kl) in enumerate(((16, 4, .72, (.24, .18, .16), 'remo con ojo rojo y marcas', 25), (-70, 6, .85, (-.16, .22, .05), 'red de pesca, boya y anzuelo', 30),
                                               (110, 6, .85, (.16, .14, -.06), 'frasco de moscas y caracol', 34), (170, 12, 1.25, (0, .32, -.10), 'impermeable remendado', -30))): L.panel(x[i], 1160, w, 460, F(w, 460, c, 0, g, a, d, fo, clave=kl), tx)
    w = 376; ca = ('feliz', 'enojado', 'triste', 'asustado', 'enamorado', 'nocaut')
    for i, n in enumerate(ca): L.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, F(w, 392, n, .05, -14, 4, 1.05, (.01, .56, .08)), ('cobró el peaje', 'se infla de rabia', 'perdió una moneda', '¡un gato!', 'ama la plata', 'fuera de combate')[i], tam=28)
    L.guardar(salida)

#          clip            t    giro alt dist  foco                 rótulo
ACCIONES = [('Idle_loop', 1.0, -20, 4, 2.3, (0, .42, 0), 'Cuida el cruce del pantano'), ('Caza_mosca', 1.34, -55, 6, 2.2, (0, .50, .3), 'Lengüetazo a la mosca... falla'), ('Caza_mosca', 2.6, -25, 4, 1.6, (0, .55, .05), '...y se enoja'),
            ('Pierde_moneda', .5, -25, 4, 1.8, (0, .50, .05), 'Juega con una moneda'), ('Pierde_moneda', 2.8, -25, 6, 1.7, (0, .55, .05), 'Se le cae y llora'), ('Pierde_moneda', 5.5, -25, 4, 1.7, (0, .55, .05), '¡La encontró!'),
            ('Se_burla', 1.0, -25, 4, 1.7, (0, .52, .05), 'Se burla de ti'), ('Peaje', 2.9, -30, 4, 1.8, (0, .52, .05), 'Muerde la moneda del peaje'), ('Se_moja', 1.7, 25, 6, 2.2, (0, .52, 0), 'Se moja con el nenúfar'),
            ('Croa', 1.2, -25, 4, 2.0, (0, .50, .05), 'Croa contento'), ('Duerme_loop', 2.0, -25, 8, 2.0, (0, .38, 0), 'Duerme con burbuja'), ('Saltar_loop', .2, -70, 6, 2.4, (0, .45, 0), 'Corre a saltos'),
            ('Combo_de_remo', .55, -70, 6, 2.8, (0, .45, .5), 'Combo: picotazo...'), ('Combo_de_remo', 1.12, -45, 8, 2.8, (0, .45, .4), '...paletazo con agua...'), ('Combo_de_remo', 1.78, -70, 6, 2.8, (0, .35, .5), '...¡y remazo!'),
            ('Ola_del_pantano', 1.0, -60, 8, 3.0, (0, .35, .6), 'Azota el agua...'), ('Ola_del_pantano', 1.6, -55, 10, 3.6, (0, .30, 1.0), '...y sale una ola con renacuajos'), ('Molinete', 1.0, -40, 12, 2.8, (0, .40, 0), 'Molinete de remo'),
            ('Molinete', 2.0, -20, 4, 1.8, (0, .52, 0), '...y queda mareado'), ('Burbuja_trampa', .8, -30, 4, 2.0, (0, .50, .1), 'Infla el buche...'), ('Burbuja_trampa', 2.0, -55, 8, 3.2, (0, .40, .7), '...y lo encierra en una burbuja'),
            ('Bichero', .66, -70, 6, 2.8, (0, .45, .5), 'Bichero: engancha y tira'), ('Lengua_y_remazo', .9, -70, 6, 2.8, (0, .45, .5), 'Lo trae con la lengua'), ('Paletada_de_barro', 1.2, -60, 8, 3.4, (0, .45, .8), 'Lanza barro con la pala'),
            ('Salto_con_pertiga', 1.42, -80, 6, 3.0, (0, .45, .9), 'Salto con pértiga y patada'), ('Panzazo', 1.86, -70, 8, 3.0, (0, .30, 1.1), 'Cae de guata'), ('Croar', 1.6, -60, 6, 3.0, (0, .45, .6), '¡CROOOAC!'),
            ('Escupitajo', 1.0, -70, 6, 3.2, (0, .45, .7), 'Escupitajo venenoso'), ('Golpe_fuerte', .8, -40, 4, 2.4, (0, .38, -.1), 'Ataja la pipa en el aire'), ('Derrotado_loop', 1.0, -60, 14, 2.4, (0, .15, -.4), '...patas arriba, con la mosca')]
def acciones(salida, glb):
    F = Foto(glb, radio=1.7); L = Lamina(2400, 140 + 6*477 + 20, *TITULO, 'así se mueve (33 animaciones, 14 ataques)')
    for i, (c, t, g, a, d, fo, tx) in enumerate(ACCIONES): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, 468 if i % 5 == 4 else 456, 457, F(468 if i % 5 == 4 else 456, 457, c, t, g, a, d, fo, clave=30 if g > 0 else 38), tx, tam=27)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'
    if que == 'emociones': emociones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/sapo_barquero_emociones.jpg'))
    elif que == 'acciones': acciones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/sapo_barquero_acciones.jpg'), a[2] if len(a) > 2 else GLB)
    else: diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/sapo_barquero.jpg'))
