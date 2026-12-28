"""mastin_tibetano_ojos.py: los ojos de botón del Mastín tibetano. Negros, redondos y brillantes, sin color ni blanco: un botón cosido a la cara.

Nacieron en el Golden Retriever (golden_retriever_ojos.py, familia BOTON). El usuario dijo «los ojos de botón son los ojos más bonitos que hay» y el 28-dic-2026 los pidió
también para el mastín, que antes los llevaba color miel (siguen en mastin_tibetano.ojo y mastin_tibetano_vivo.ojo_vivo: ESTILO = 'miel').

Todo en grados sobre un globo de radio R apoyado en la cara. hw: medio ancho; U, D: cuánto abre hacia arriba y hacia abajo; luces: los brillos (x, y, radio), el primero es el
grande; abre: a qué altura queda el borde del párpado con parpado = 0; corre: cuántos grados baja para cerrarse.

Sin iris ni pupila, lo que siente lo dicen otras cosas:
  el párpado   se corta derecho y se inclina con el ceño: \\ / enojado, / \\ triste
  el brillo    es lo que antes era la pupila (pieza PupilaG): se agranda cuando se enternece y se achica a un puntito del susto
  el botón     crece un poco cuando abre mucho los ojos (mastin_tibetano_huesos.py)
"""
import math
import numpy as np
import mastin_tibetano as MC
from mastin_tibetano import *

BOTON = {                                                       # las mismas cinco del Golden, a la medida de su cabeza
 'grande': dict(az=25.5, el=11.5, R=.150, sale=.050, hw=30, U=31, D=30, luces=((8.5, 11.0, 8.6), (-9.5, -10.5, 4.2), (-12.5, -1.0, 1.9))),
 'chico': dict(az=27.0, el=9.5, R=.100, sale=.040, hw=30, U=31, D=30, luces=((8.5, 10.5, 9.0),)),
 'ovalado': dict(az=24.5, el=12.0, R=.132, sale=.048, hw=25.5, U=36, D=34, luces=((6.0, 13.0, 7.4), (-7.0, -16.0, 3.4))),
 'sol': dict(az=25.0, el=11.0, R=.138, sale=.048, hw=30, U=31, D=30, luces=((7.5, 9.5, 12.5, 'sol'), (-10.0, -8.0, 2.6))),
 'tranquilo': dict(az=25.5, el=11.0, R=.140, sale=.048, hw=31, U=31, D=30, luces=((8.0, 3.0, 6.6), (-9.0, -11.5, 3.0)), abre=30.0),
}
QUIETA = .62                                                    # la escala con que PupilaG deja el brillo a su tamaño de siempre
def cual(): return dict(dict(abre=37.0, corre=66.0), **BOTON[MC.ESTILO])

def ojo(m, sg, vivo=False):
    """vivo: con las piezas que se mueven (brillo aparte, párpado de abajo y ojos cerrados de contento). Si no, quieto en lo que diga GESTO."""
    q = cual(); l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el'], ('Cabeza',)); n = uni(V(sg*.32, .03, 1)); R = q['R']; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); hw, U_, D_ = q['hw'], q['U'], q['D']; rd = math.radians
    di = lambda x, y: s*math.sin(rd(x))*math.cos(rd(y)) + n*math.cos(rd(x))*math.cos(rd(y)) + u*math.sin(rd(y)); arco = lambda x: math.sqrt(max(0, 1 - (x/hw)**2)); up, dn = (lambda x: U_*arco(x)), (lambda x: -D_*arco(x))
    mi = (0, 0) if vivo else GESTO.get('mirada', (0, 0)); mi = (mi[0]*.6, mi[1]*.6); kp = QUIETA if vivo else GESTO.get('pupila', 13.0)/13.0
    def abanico(P, r, col, mat, cen=None, aros=(1, .66, .30), hondo=None):
        P = np.array(P, float); cen = P.mean(0) if cen is None else np.asarray(cen, float); L = [np.array([c + di(*(cen + (x - cen)*f))*r for x in P]) for f in aros]; m.loft(([np.array([c + di(*x)*hondo for x in P])] if hondo else []) + L, col, mat, (False, True), 0.0, .0)
    aro = lambda x0, y0, r, n_=11, ex=1.0, ey=1.0: [(x0 + r*ex*math.cos(a), y0 + r*ey*math.sin(a)) for a in np.linspace(0, 2*math.pi, n_ + 1)[:-1]]
    # ---- el botón: una cúpula negra con canto (de lado no se le ve hueco) y un reflejo tibio abajo, apenas más claro
    m.pieza('Ojo' + l, c, 'Cabeza'); a = np.linspace(0, 2*math.pi, 25)[:-1] + math.pi/24; abanico([(hw*math.cos(t), (U_ if math.sin(t) > 0 else D_)*math.sin(t)) for t in a], R + .0140, lambda w, k, cc, nn: U2, 'Pelo', (0, 0), (1, .80, .42), hondo=R - .045)
    def dentro(P, k=.90): return [(x, max(dn(x)*k, min(up(x)*k, y))) for x, y in ((max(-hw*k, min(hw*k, x)), y) for x, y in P)]
    abanico(dentro(aro(0, -13, 14, 16, 1.25, .66)), R + .0155, mz(U1, U0, .35), 'Pelo', aros=(1, .5))
    # ---- los brillos: van pintados en el botón y se corren un poco hacia donde mira
    m.pieza('Pupila' + l, c, 'Cabeza')
    for i, (x, y, r, *mas) in enumerate(q['luces']):
        x, y = x + mi[0], y + mi[1]
        if i == 0:
            r = r*(1/QUIETA if vivo else kp)
            if vivo: m.pieza('PupilaG' + l, c + di(x, y)*(R + .0205), 'Pupila' + l)
        elif i == 1 and vivo: m.en('Pupila' + l)
        P = [(x + math.cos(t)*r*f, y + math.sin(t)*r*f) for j, t in enumerate(np.linspace(0, 2*math.pi, 17)[:-1]) for f in ((.62 if j % 4 else 1) if j % 2 == 0 else .40,)] if mas else aro(x, y, r, 13 if i == 0 else 9); abanico(P, R + .0205, C0, 'Brillo', (x, y), (1, .5))
    # ---- el párpado de arriba: corta derecho, con una línea oscura fina y el borde canela, para que lo negro se despegue del chocolate
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .0270; filas = []
    for de, k0 in ((0, 1.010), (3.4, 1.018), (8, 1.013), (17, 1.008), (30, 1.000), (45, .984), (56, .962), (67, .925), (80, .80), (96, .54)):          # ancho hasta los 67: si se angosta antes, al cerrarse lo negro asoma por arriba
        f = []; W_ = (hw + 13)*(1 - .34*min(1, max(0, de - 6)/62)**1.4)                                                  # cada vez más angosto: cerrado se ve redondo y no como una visera
        for t in (-1, -.92, -.80, -.62, -.42, -.21, 0, .21, .42, .62, .80, .92, 1): x = t*W_; y = q['abre'] + de - .0078*x*x*max(0, 1 - de/60) - .0022*x*x*min(1, de/40) - x*sg*.06*max(0, 1 - de/40); xx, yy = rd(x), rd(y); d = s*math.sin(xx) + (n*math.cos(yy) + u*math.sin(yy))*math.cos(xx); f.append((c + d*rr*k0*(1 - .13*max(0, (abs(t) - .72)/.28)**2), d))
        filas.append(f)
    tela(m, filas, .0085, lambda uu, v, cc, nor: U1 if uu < .10 else (F3 if uu < .20 else P1 if uu < .30 else P2 if uu < .42 else mz(P3, P2, .35)), jit=.04)
    # ---- por abajo: una bolsita color fuego que le cuelga apenas
    m.en('Cabeza'); q2 = [c + di(x*1.06, dn(x) - 3.0)*(R + .004) for x in np.linspace(-hw*1.02, hw*1.02, 13)]; m.tubo(q2, [.006 + .0165*math.sin(math.pi*(i + .6)/13.2) for i in range(13)], lambda uu, k, cc, nn: mz(F3, F1, .45 + .4*nn[1]), 'Pelo', n=6)
    if not vivo: return
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .0255; filas = []                                                   # el de abajo: escondido hasta que sonríe con los ojos
    for e_, k0 in ((-38, 1.004), (-43, 1.002), (-55, .975), (-69, .92), (-85, .82)):
        f = []
        for x in (-46, -36, -24, -12, 0, 12, 24, 36, 46): xx = rd(x); y = rd(e_ + .0062*x*x); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*(1 - .10*max(0, (abs(x) - 30)/16)), d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .16 else mz(F3, F2, .5), jit=.05)
    k = hw/37*1.12; m.pieza('Feliz' + l, c, 'Cabeza', .002); cerrado(m, di, c, R + .0395, k, True); m.pieza('Sueno' + l, c, 'Cabeza', .002); cerrado(m, di, c, R + .0395, k, False)

def cerrado(m, di, c, R2_, k, contento):
    """El ojo cerrado: de contento (^) o de sueño (u). La línea va gorda: es lo único que queda del ojo."""
    tela(m, [[(c + di(x*k*(1 - .16*(y/46)**2), y*k)*R2_*(1 - .10*(abs(x)/46)**4), di(x*k, y*k)) for x in np.linspace(-46, 46, 11)] for y in np.linspace(46, -42, 9)], .005, lambda uu, v, cc, nn: mz(P3, F2, min(1, max(0, uu*1.5 - .50))), jit=.04)
    L = ((-36, -13), (-28, -2), (-15, 7.5), (0, 12), (15, 7.5), (28, -2), (36, -13)) if contento else ((-37, -1), (-28, -11), (-15, -18), (0, -21), (15, -18), (28, -11), (37, -1)); m.tubo([c + di(x*k, (y + 1.5)*k)*(R2_ + .0095) for x, y in L], [.0085, .0145, .0190, .0205, .0190, .0145, .0085], U2, 'Pelo', n=6, jit=0)

def cerrados(m, sg, contento=True):
    """Los del boceto, quietos: de contento (^ ^) o de sueño (u u)."""
    q = cual(); l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza'); rd = math.radians; di = lambda x, y: s*math.sin(rd(x))*math.cos(rd(y)) + n*math.cos(rd(x))*math.cos(rd(y)) + u*math.sin(rd(y)); k = q['hw']/37*1.12
    for z in ('Ojo', 'Pupila', 'Parpado'): m.piezas[z + l]['caras'] = []
    cerrado(m, di, c, R + .012, k, contento)
