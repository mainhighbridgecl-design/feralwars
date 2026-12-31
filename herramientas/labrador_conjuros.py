"""Cómo se mueven los quince maleficios del Labrador brujo y el tiro del báculo. Las piezas son de labrador_maleficios.py.

Cada uno es una función que en cada cuadro dice dónde va cada pieza, con t desde que empieza el gesto y sale, el segundo en que lo suelta. _carga_*: lo que se junta mientras lo carga.
Está escrito con las pocas palabras de labrador_magia.py para que labrador_a_godot.py lo pase igual al juego (juego3d/habilidades/recetas_labrador_brujo.gd): se cambia acá y se vuelve a pasar.
Conservan los tamaños, los alcances y los tiempos de juego/datos/habilidades.json. En lo que dura en el suelo arde un fuego por segundo, y se van apagando de a uno: así se sabe cuánto queda.
"""
from labrador_magia import *

# ------------------------------------------------------------------------------ ayudas sueltas
def crece(w, T=0.22):
    return 0.0 if w <= 0.0 else suave(w/T)*(1.0 + 0.16*exp(-9.0*w)*cos(16.0*w))
def rebota(u):
    return 1.0 + 0.22*exp(-6.0*u)*sin(11.0*u) if u > 0.0 else 0.0
def sd(g):
    return V(sin(g), 0, cos(g))
def entre(t, t0, t1, ab=0.15, ci=0.3):
    return suave((t - t0)/ab)*(1.0 - suave((t - t1)/ci))

class Conjuros(Magia):
    # -------------------------------------------------------------------------- piezas que se repiten
    def _fatuo(s, p, g, e, k):
        """El fuego fatuo de él; en ella, una polilla de luz que aletea."""
        if s.ella:
            al = 0.25 + 0.75*abs(cos(15.0*s.t + 2.1*k))
            s._q('Polilla', p + Y*0.3*e, ry(g) @ rx(-0.75), V(0.62*e*al, 0.62*e, 0.62*e))
        else:
            s._q('Fuego', p, ry(g + 0.4*sin(5.0*s.t + k)) @ rz(0.18*sin(4.0*s.t + 1.7*k)), V(e, e*(1.0 + 0.14*sin(17.0*s.t + 2.0*k)), e))
    def _polvo(s, t0, t1, n, k0, e, pieza, p, r, y0, y1):
        """Chispas que nacen, van de y0 a y1 y se apagan, una y otra vez, entre t0 y t1."""
        if s.t <= t0 or s.t >= t1 + 0.3:
            return
        k = suave((s.t - t0)/0.2)*suave((t1 + 0.3 - s.t)/0.3)
        for i in range(s._n(n)):
            q = s._az(11, k0, i)
            T = q.randf_range(0.7, 1.3)
            u = frac((s.t - t0)/T + q.randf())
            x = p + dir_(TAU*q.randf() + 0.8*u)*r*sqrt(q.randf()) + Y*lerpf(y0, y1, u)
            s._p(pieza, x, ry(3.0*u + i), e*q.randf_range(0.6, 1.35)*nace(u, 0.25, 0.4)*k)
    def _estallido(s, t0, p, r, k0, l, n, onda=True, vy0=2.0, vy1=4.0, brilla=True):
        """Reventón: el destello, la onda y chispas con peso."""
        w = s.t - t0
        if w <= 0.0 or w > 0.9:
            return
        u = w/0.30
        if brilla and u < 1.0:
            s._p('Dest' + l, p, ry(k0 + 2.0*u) @ rx(u), r*nace(u, 0.15, 0.70))
        u = w/0.50
        if onda and u < 0.9:
            s._q('Onda' + l, plano(p) + Y*(s._piso(p) + 0.02), ry(k0), V(1, 0.6 + 0.6*(1.0 - u), 1)*r*(0.25 + rapido(u)))
        for i in range(s._n(n)):
            q = s._az(14, k0, i)
            T = q.randf_range(0.45, 0.80)
            g = q.randf_range(0.0, TAU)
            v = q.randf_range(1.2, 2.6)*sqrt(r)
            vy = q.randf_range(vy0, vy1)
            if w < T:
                s._p('Brillo' + l, p + dir_(g)*v*w + Y*maxf(0.05 - p.y, vy*w - 4.9*w*w), ry(9.0*w + i) @ rx(5.0*w), 0.12*(1.0 - w*w/(T*T)))
    def _volados(s, t0, p, n, k0, pieza, e, v0, v1, vy0, vy1, dura):
        """Cosas con peso que salen volando, rebotan una vez y se achican: piedras, cubos, huesos, vidrios."""
        w = s.t - t0
        if w <= 0.0 or w > dura*1.2:
            return
        for i in range(s._n(n)):
            q = s._az(15, k0, i)
            g = TAU*(i + 0.7*q.randf())/n
            v = q.randf_range(v0, v1)
            vy = q.randf_range(vy0, vy1)
            T = dura*q.randf_range(0.8, 1.2)
            z = q.randf_range(-1.0, 1.0)
            es = e*q.randf_range(0.65, 1.3)
            if w > T:
                continue
            h = maxf(0.0, p.y - s._piso(p))
            t1 = (vy + sqrt(vy*vy + 19.6*h))/9.8
            y = p.y + vy*w - 4.9*w*w
            if w > t1:
                y = s._piso(p) + maxf(0.0, 0.38*vy*(w - t1) - 4.9*(w - t1)*(w - t1))
            s._p(pieza, V(p.x + cos(g)*v*w, y + 0.4*es, p.z + sin(g)*v*w), ry(g) @ rx(9.0*w*(1.0 + z)) @ rz(7.0*w*z + i), es*suave(w/0.05)*(1.0 - (w/T)**3))
    def _corona(s, t0, p, r, n, k0, dura, alto=1.0):
        """Una corona de llamas de sombra que se abre."""
        u = (s.t - t0)/dura
        if u <= 0.0 or u >= 1.0:
            return
        for i in range(n):
            q = s._az(16, k0, i)
            g = TAU*i/n + q.randf_range(-0.2, 0.2)
            d = dir_(g)
            s._p('FuegoS' if i % 3 != 0 else 'Fuego', p + d*r*q.randf_range(0.7, 1.05)*(0.25 + 0.75*rapido(u*1.3)), lleva(Y, Y + d*(0.9 - 0.5*u)) @ ry(g), r*alto*q.randf_range(0.55, 0.95)*nace(u, 0.16, 0.62))
    def _velas(s, t0, p, n, r, dura, e):
        """Los fuegos que cuentan el tiempo: uno por segundo. Brotan uno detrás de otro y se van apagando de a uno."""
        for i in range(n):
            g = TAU*i/n
            x = p + sd(g)*r
            x.y = s._piso(x)
            w = s.t - t0 - 0.05*i
            ap = t0 + dura*(i + 1)/n
            k = crece(w, 0.18)*(1.0 - suave((s.t - ap + 0.10)/0.14))
            if k > 0.01:
                s._p('HuesoN', x + Y*0.10*e, ry(g) @ rz(0.9), 0.34*e*k)
                s._p('HuesoN', x + Y*0.10*e, ry(g + PI*0.5) @ rz(-0.9), 0.34*e*k)
                s._fatuo(x + Y*0.16*e, g, 0.62*e*k, i)
            u = (s.t - ap)/0.6
            if u > 0.0 and u < 1.0:
                s._p('BrilloA', x + Y*(0.35*e + 0.7*u), ry(3.0*u), 0.22*e*nace(u, 0.2, 0.5))
    def _petrifica(s, t0, p, h, dura, k0):
        """Al que toca se le cierra una cáscara de piedra encima, y le crecen puntas de roca desde el suelo hasta que se quiebran."""
        w = s.t - t0
        if w <= 0.0 or w > dura + 0.9:
            return
        u = w/0.20
        r = clampf(0.30 + 0.26*h, 0.45, 1.6)
        if u < 1.25:
            k = 1.0 + 0.75*(1.0 - rapido(u))
            s._q('Costra', p + Y*h*0.52, ry(1.4*(1.0 - rapido(u)) + k0), V(r*0.95, h*0.60, r*0.95)*k*suave(w/0.05)*(1.0 - suave((u - 0.95)/0.3)))
        for i in range(8):
            q = s._az(17, k0, i)
            g = TAU*(i + 0.5*q.randf())/8.0
            a = h*q.randf_range(0.30, 0.62)
            e = crece(w - 0.012*i, 0.12)*(1.0 - suave((w - dura)/0.10))
            s._q('Pico%d' % (i % 3), p + dir_(g)*r*q.randf_range(0.80, 1.10), lleva(Y, Y - dir_(g)*0.28) @ ry(g*3.0), V(0.9*a + 0.12, a*1.15, 0.9*a + 0.12)*e)
        s._estallido(t0 + 0.04, p + Y*h*0.5, 0.75*h, k0 + 40, 'P', 7, False)
        s._volados(t0 + dura, p + Y*h*0.45, 12, k0 + 50, 'Roca%d' % (k0 % 2), 0.17*maxf(1.0, 0.7*h), 0.9, 2.2, 1.6, 3.4, 0.75)
        s._estallido(t0 + dura, p + Y*h*0.45, 0.8*h, k0 + 60, 'P', 5, True)
    def _lobo(s, p, g, e, f, corre, boca, cab, alza, som, perro):
        """Un lobo entero. f: en qué parte del galope va (en vueltas); corre: de 0 parado a 1; boca y cab: cuánto abre la boca y hacia dónde sube la cabeza (negativo, arriba); alza: el cuerpo."""
        pre = 'Som' if som else 'Lobo'
        M = ry(g)
        L = M @ rx(alza + corre*0.20*sin(TAU*f))
        q = p + Y*(0.79 + corre*0.13*abs(sin(TAU*f)) + 0.012*sin(5.0*s.t + f))*e
        s._p(pre + 'T', q, L, e)
        n = q + L @ V(0, 0.17, 0.52)*e
        C = M @ rx(cab + corre*0.10*sin(TAU*f + 1.0))
        s._p('PerroC' if perro else pre + 'C', n, C, e)
        s._p(pre + 'M', n + C @ V(0, -0.075, 0.12)*e, C @ rx(boca), e)
        s._p(pre + 'K', q + L @ V(0, 0.03, -0.52)*e, L @ ry(0.40*sin(9.0*s.t + 5.0*f)) @ rx(0.35 - 0.45*corre + 0.12*sin(TAU*f)), e)
        for i in range(4):
            x = 0.13 if i % 2 == 0 else -0.13
            at = 1.0 if i > 1 else 0.0
            ph = TAU*(f + [0.0, 0.14, 0.46, 0.60][i])
            a1 = 0.95*corre*sin(ph) - 0.34*at - alza*0.6
            a2 = 0.42*at + corre*(0.60 + 0.60*cos(ph))
            h = q + L @ V(x, -0.09, 0.36 - 0.80*at)*e
            U = M @ rx(a1)
            s._p(pre + 'A', h, U, e)
            s._p(pre + 'B', h + U @ V(0, -0.34, 0)*e, U @ rx(a2), e)
    def _cabeza(s, p, M, e, boca, som, perro):
        """Solo la cabeza, que muerde o que aúlla."""
        pre = 'Som' if som else 'Lobo'
        s._p('PerroC' if perro else pre + 'C', p, M, e)
        s._p(pre + 'M', p + M @ V(0, -0.075, 0.12)*e, M @ rx(boca), e)

    # -------------------------------------------------------------------------- el tiro del báculo
    def _tiro_de_piedra(s):
        """El golpe después de un maleficio de piedra: una piedra de tumba que gira, con sus medialunas verdes, y se parte al llegar."""
        u = s.t/s.vuela
        d = uno(s.b - s.a)
        if u < 1.0:
            x = lv(s.a, s.b, u)
            e = 0.55 + 0.45*minf(1.0, u*5.0)
            M = lleva(Z, d)
            s._p('Roca0', x, M @ rz(5.0*s.t) @ rx(11.0*s.t), 0.44*e)
            for j in range(2):
                g = PI*j + 13.0*s.t
                s._p('MediaA', x + M @ V(cos(g), sin(g), 0)*0.31*e, M @ rz(g), 0.115*e)
            s._alumbra(x, 'A', 1.0)
            for i in range(s._n(7)):
                r = 0.26 + 0.17*i
                if r < u*largo(s.b - s.a):
                    s._p('Roca1' if i % 2 == 0 else 'BrilloA', x - d*r + V(0.07*sin(9.0*i + 16.0*s.t), 0.07*cos(7.0*i + 13.0*s.t), 0), ry(i + 6.0*s.t) @ rx(2.0*i), (0.17 if i % 2 == 0 else 0.11)*(1.0 - i/7.5))
        w = s.t/0.18
        if w < 1.0:
            s._p('DestA', s.a, rz(w), 0.34*nace(w, 0.2, 0.6))
        s._estallido(s.vuela, s.b, 0.66, 44, 'A', 5, False)
        s._volados(s.vuela, s.b, 7, 45, 'Roca1', 0.24, 0.8, 1.9, 1.2, 2.8, 0.6)
    def _tiro(s):
        """Un orbe de sombra con el corazón verde y dos medialunas que le dan vueltas."""
        if s.elemento == 'naturaleza':
            s._tiro_de_piedra()
            return
        u = s.t/s.vuela
        d = uno(s.b - s.a)
        if u < 1.0:
            x = lv(s.a, s.b, u)
            e = 0.55 + 0.45*minf(1.0, u*5.0)
            M = lleva(Z, d)
            s._p('Orbe', x, M @ rz(9.0*s.t), 0.155*e)
            s._p('Cola', x - d*0.02, lleva(Y, -d) @ ry(7.0*s.t), 0.24*e)
            for j in range(2):
                g = PI*j + 15.0*s.t
                s._p('Media', x + M @ V(cos(g), sin(g), 0)*0.29*e, M @ rz(g), 0.115*e)
            s._alumbra(x, 'S', 1.3)
            for i in range(s._n(8)):
                r = 0.30 + 0.15*i
                if r < u*largo(s.b - s.a):
                    s._p('BrilloS' if i % 3 != 0 else 'BrilloA', x - d*r + V(0.06*sin(9.0*i + 20.0*s.t), 0.06*cos(7.0*i + 17.0*s.t), 0), ry(i), 0.12*(1.0 - i/8.0))
        w = s.t/0.18
        if w < 1.0:
            s._p('DestS', s.a, rz(w), 0.36*nace(w, 0.2, 0.6))
        w = s.t - s.vuela
        s._estallido(s.vuela, s.b, 0.72, 40, 'S', 6, False)
        s._volados(s.vuela, s.b, 5, 41, 'CuboN', 0.10, 0.8, 1.8, 1.0, 2.4, 0.5)
        if w > 0.0 and w < 0.36:
            v = w/0.36
            s._p('AroS', s.b, lleva(Z, d) @ rz(3.0*v), 0.55*rapido(v)*suave((1.0 - v)/0.5))
            s._fatuo(s.b + Y*(0.05 + 0.5*v), 3.0*v, 0.36*nace(v, 0.2, 0.5), 3)

    # -------------------------------------------------------------------------- sombras
    def _junta_orbe(s, x, k, e):
        """Un orbe que se arma: la cáscara gira, tres medialunas le dan vueltas y le llegan cubos y fuegos."""
        s._p('Orbe', x, ry(3.0*s.t) @ rx(2.0*s.t), e*k*(1.0 + 0.05*sin(TAU*7.0*s.t)))
        for j in range(3):
            g = TAU*j/3.0 + 7.0*s.t
            M = ry(0.5*s.t) @ rx(0.5 + 0.4*j)
            s._p('Media' if j != 1 else 'MediaA', x + M @ dir_(g)*e*1.55*k, M @ rx(-PI*0.5) @ rz(-g), e*0.46*k)
        for i in range(s._n(9)):
            q = s._az(3, i)
            u = frac(s.t*1.5 + q.randf())
            g = TAU*q.randf() + 3.5*u
            r = e*1.4 + 1.0*(1.0 - u)
            s._p(['CuboN', 'CuboS', 'BrilloA'][i % 3], x + V(cos(g)*r, (q.randf() - 0.4)*1.4*(1.0 - u), sin(g)*r), ry(5.0*u + i) @ rx(4.0*u), 0.085*nace(u, 0.3, 0.25)*k)
        s._alumbra(x, 'S', 1.6*k)
    def _carga_orbe_sombrio(s):
        s._son('junta', 'lab_junta', s._mano(), -3.0)
        s._junta_orbe(s._mano() + Y*0.10 + Z*0.10, suave((s.t - 0.10)/0.40), 0.24)
    def _orbe_sombrio(s):
        """Una luna negra que viaja: revienta en una calavera de humo morado."""
        tp = s.sale + s.vuela
        if s.t < tp:
            u = (s.t - s.sale)/s.vuela
            d = uno(s.b - s.a)
            x = lv(s.a, s.b, u)
            e = 0.24 + 0.16*suave(u*3.0)
            M = lleva(Z, d)
            s._son('vuela', 'lab_orbe', x)
            s._p('Orbe', x, M @ rz(8.0*s.t), e)
            s._p('BordeS', x, I, e*1.45)
            s._p('Cola', x, lleva(Y, -d) @ ry(6.0*s.t), e*1.5)
            for j in range(3):
                g = TAU*j/3.0 + 13.0*s.t
                s._p('Media' if j != 1 else 'MediaA', x + M @ V(cos(g), sin(g), 0)*e*1.7, M @ rz(g), e*0.55)
            for j in range(2):
                g = PI*j + 9.0*s.t
                s._fatuo(x - d*0.75 + M @ V(cos(g), sin(g), 0)*0.42, g, 0.30, j)
            for i in range(s._n(12)):
                r = 0.6 + 0.24*i
                if r < u*largo(s.b - s.a):
                    s._p(['BrilloS', 'CuboN', 'BrilloA'][i % 3], x - d*r + V(sin(5.0*i), cos(4.0*i), sin(3.0*i))*0.16, ry(i + 5.0*s.t), 0.15*(1.0 - i/12.0))
            s._alumbra(x, 'S', 3.0)
        w = s.t - tp
        if w <= 0.0:
            return
        s._son('revienta', 'lab_revienta', s.b, 1.0)
        p = plano(s.b) + Y*s._piso(s.b)
        s._estallido(tp, s.b, 1.7, 0, 'S', 14, True, 2.0, 5.0)
        s._corona(tp, p, 1.25, 11, 1, 0.62, 0.9)
        s._volados(tp, s.b, 12, 2, 'CuboS', 0.15, 1.2, 3.2, 1.6, 4.4, 0.75)
        u = w/0.34
        if u < 1.0:
            s._p('BordeS', s.b, ry(u), s.R*(0.30 + 0.85*rapido(u))*suave((1.0 - u)/0.4))
        u = (w - 0.03)/0.95
        if u > 0.0 and u < 1.0:
            s._p('CalaveraS', s.b + Y*(0.15 + 1.1*rapido(u)), ry(s._cam(s.b)) @ rx(-0.20 + 0.2*sin(9.0*u)), 1.25*(0.35 + 0.65*rapido(u*2.2))*suave(u/0.08)*suave((1.0 - u)/0.35))
        k = suave(w/0.10)*(1.0 - suave((w - 0.75)/0.4))
        if k > 0.01:
            s._q('Sello', p + Y*0.01, ry(1.6*w), V(1, 1, 1)*s.R*k)
            s._q('HazS', p, I, V(s.R*0.9, 1.5, s.R*0.9)*k)
        s._alumbra(s.b, 'S', 6.0*(1.0 - minf(1.0, w/0.6)))
    def _carga_garras_del_abismo(s):
        """Se abre un hoyo negro adelante de él, y por el borde asoman las uñas."""
        k = suave((s.t - 0.12)/0.40)
        p = V(0, 0.01, 1.05)
        s._son('hoyo', 'lab_grunido', p, -4.0)
        s._q('Hoyo', p, ry(0.7*s.t), V(0.72*k, 1, 0.60*k))
        for i in range(5):
            g = TAU*i/5.0 + 0.5
            s._p('Garra%d' % (i % 2), p + dir_(g)*0.44*k, ry(-g - PI*0.5), 0.34*k*(0.7 + 0.3*sin(11.0*s.t + 2.0*i)))
        s._polvo(0.15, 9.0, 10, 1, 0.10, 'BrilloS', p, 0.6, 0.05, 1.1)
        s._alumbra(p + Y*0.4, 'S', 1.2*k)
    def _garras_del_abismo(s):
        """Una fila de zarpas gigantes de sombra sale del suelo, agarra y se hunde. A los que tocó los deja de piedra."""
        tp = s.sale + s.vuela
        n = 6
        s._son('salen', 'lab_garras', V(0, 0.5, 2.5), 1.0)
        for i in range(n):
            z = 0.85 + 0.84*i
            p = V(0.20 if i % 2 == 0 else -0.20, 0, z)
            p.y = s._piso(p)
            w = s.t - s.sale - 0.050*i
            k = crece(w, 0.13)
            ci = suave((s.t - tp + 0.06)/0.12)
            hu = suave((s.t - tp - 0.42 - 0.03*i)/0.30)
            a = suave(w/0.10)*(1.0 - suave((s.t - tp - 0.72 - 0.03*i)/0.25))
            if a > 0.01:
                s._q('Hoyo', p + Y*(0.004*i), ry(1.3*i + 0.6*w), V(0.86*a, 1, 0.74*a))
            if k > 0.01 and hu < 1.0:
                e = 1.32 if i % 2 == 0 else 1.18
                gi = ry(0.45 if i % 2 == 0 else -0.45)
                s._q('Zarpa', p - Y*1.5*hu + Y*0.05*sin(9.0*w), gi @ rx(-0.45 + 0.35*rapido(w/0.2) + 0.62*ci*(1.0 - 0.5*hu)), V(e, e*(0.25 + 0.75*k), e))
                for j in range(3):
                    x = -1.0 + j
                    s._p('Garra%d' % (j % 2), p + V(x*0.52, -1.2*hu, 0.28 - 0.18*abs(x)), ry(x*0.9) @ rx(0.30*ci), (0.62 + 0.10*sin(5.0*i + j))*crece(w - 0.04 - 0.02*j, 0.10)*(1.0 - hu))
            s._volados(s.sale + 0.050*i, p + Y*0.05, 5, 10 + i, 'CuboN', 0.12, 0.6, 1.8, 2.0, 3.8, 0.6)
            s._estallido(s.sale + 0.050*i, p + Y*0.1, 0.65, 20 + i, 'S', 4, True)
            s._corona(s.sale + 0.050*i, p, 0.48, 5, 30 + i, 0.55, 1.1)
        s._alumbra(V(0, 0.8, 2.6), 'S', 4.0*entre(s.t, s.sale, tp + 0.3, 0.1, 0.4))
        i = 0
        for g in s.golpes:
            s._petrifica(g[0], g[1], g[2], float(s.mec.get('estado', {}).get('s', 1.0)), i)
            i += 1
    def _carga_rayo_oscuro(s):
        """La luna del báculo se traga la luz de alrededor."""
        x = s._luna()
        k = suave((s.t - 0.08)/0.45)
        s._son('junta', 'lab_junta', x, -3.0, 0.8)
        s._p('Nada', x, I, 0.17*k)
        s._p('BordeS', x, I, 0.30*k*(1.0 + 0.08*sin(50.0*s.t)))
        for j in range(2):
            u = frac(2.4*s.t + 0.5*j)
            s._p('AroS', x, ry(0.4*s.t + j) @ rx(0.5 + j), (0.85 - 0.62*u)*nace(u, 0.25, 0.2)*k)
        for i in range(s._n(8)):
            q = s._az(4, i)
            u = frac(2.0*s.t + q.randf())
            d = uno(V(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5))
            s._q('Chispazo%d' % (i % 3), x + d*(0.95 - 0.70*u), lleva(Z, -d), V(0.7, 0.7, 0.34*(1.0 - u) + 0.05)*nace(u, 0.2, 0.3)*k)
        s._alumbra(x, 'S', 2.0*k)
    def _rayo_oscuro(s):
        """Un rayo morado con cabeza de lobo: corre con la boca abierta hasta el fondo y muerde."""
        w = s.t - s.sale
        if w < 0.03:
            s.a = s._luna()
        A = float(s.mec.get('alcance', 8.0))
        fin = V(0, 1.05, A)
        d = uno(fin - s.a)
        D = largo(fin - s.a)
        v = 60.0
        l = minf(D, v*w)
        e = suave((0.52 - w)/0.24)*(1.0 + 0.12*sin(TAU*23.0*s.t))
        M = lleva(Z, d)
        s._son('rayo', 'lab_rayo', s.a, 1.0)
        if e > 0.01:
            s._q('BarraS', s.a, M, V(0.060*e, 0.060*e, l))
            s._q('FulgorS', s.a, M, V(0.17*e, 0.17*e, l))
            s._q('FulgorS', s.a, M, V(0.29*e, 0.29*e, l))
            for j in range(2):
                r = 0.20 + 0.12*j
                s._q('EspiralS' if j == 0 else 'EspiralA', s.a, lleva(Y, d) @ ry((-15.0 if j == 0 else 17.0)*s.t), V(r*e, l, r*e))
            for j in range(4):
                z = frac(0.27*j + 2.2*w)*l
                s._p('AroS', s.a + d*z, M @ rz(6.0*s.t + j), (0.32 + 0.10*sin(8.0*z))*e*suave(z/1.0))
            for i in range(s._n(18)):
                q = s._az(5, i, int(floor(s.t*22.0)))
                z = q.randf()*l
                g = TAU*q.randf()
                r = M @ V(cos(g), sin(g), q.randf_range(-0.8, 0.8))
                s._q('Chispazo%d' % (i % 3), s.a + d*z + r*0.05, lleva(Z, r), V(1.7, 1.7, q.randf_range(0.45, 1.05))*e)
            s._p('DestS', s.a, rz(5.0*s.t), 0.62*nace(minf(0.999, w/0.34), 0.12, 0.6))
            s._alumbra(s.a + d*l, 'S', 4.0*e)
        u = w - D/v
        k = suave(w/0.04)*(1.0 - suave((u - 0.10)/0.26))
        if k > 0.01:
            mu = suave((u + 0.02)/0.06)
            s._cabeza(s.a + d*(l - 0.35 + 0.25*mu), M @ rx(0.10*sin(40.0*w)), 1.55*k, lerpf(0.95, 0.10, mu), True, False)
            s._p('Cola', s.a + d*(l - 0.40), lleva(Y, -d) @ ry(9.0*s.t), 0.62*k)
        s._estallido(s.sale + D/v, fin, 1.15, 0, 'S', 12, False, 1.0, 3.5)
        s._volados(s.sale + D/v, fin, 9, 1, 'CuboN', 0.13, 0.8, 2.4, 1.4, 3.4, 0.7)
        i = 0
        for g in s.golpes:
            x = g[1] + Y*g[2]*0.55
            s._estallido(g[0], x, 1.0, 3 + i, 'S', 8, False)
            s._volados(g[0], x, 6, 13 + i, 'CuboS', 0.11, 0.8, 2.2, 1.2, 3.0, 0.6)
            i += 1
        for i in range(s._n(18)):
            q = s._az(6, i)
            z = (i + 0.5)/18.0
            u = (w - z*D/v - 0.10)/q.randf_range(0.5, 0.9)
            if u > 0.0 and u < 1.0:
                s._p('CuboN' if i % 2 == 0 else 'BrilloS', s.a + d*D*z + V(q.randf_range(-0.2, 0.2), q.randf_range(-0.1, 0.2) + 0.45*u, q.randf_range(-0.2, 0.2)), ry(4.0*u + i) @ rx(3.0*u), 0.11*nace(u, 0.1, 0.6))
    def _carga_vacio(s):
        """Hace girar un agujero negro chiquito sobre la palma."""
        x = s._mano() + Y*0.16
        k = suave((s.t - 0.15)/0.6)
        s._son('junta', 'lab_vacio_carga', x, -2.0)
        s._p('Nada', x, I, 0.15*k)
        s._p('BordeS', x, I, 0.25*k)
        s._p('Remolino', x - Y*0.02, rx(0.35) @ ry(-9.0*s.t), 0.52*k)
        for i in range(s._n(12)):
            q = s._az(7, i)
            u = frac(1.3*s.t + q.randf())
            g = TAU*q.randf() + 7.0*u
            r = 0.20 + 1.15*(1.0 - u)
            s._p(['CuboN', 'CuboS', 'CuboA'][i % 3], x + V(cos(g)*r, (q.randf() - 0.6)*1.1*(1.0 - u), sin(g)*r), ry(7.0*u) @ rx(5.0*u + i), 0.12*(1.0 - 0.6*u)*nace(u, 0.25, 0.1)*k)
        s._alumbra(x, 'S', 1.6*k)
    def _vacio(s):
        """Un agujero negro: el piso se vuelve remolino y se traga cubos, piedras y huesos. Al final se cierra de golpe y los escupe."""
        w = s.t - s.sale
        c = s.c
        R = s.R
        D = s.D
        u = w/0.20
        if u < 1.0:
            x = lv(s.a, c + Y*1.1, u) + Y*0.8*sin(PI*u)
            s._p('Nada', x, I, 0.15 + 0.10*u)
            s._p('BordeS', x, I, 0.27 + 0.20*u)
            s._alumbra(x, 'S', 2.0)
        w = w - 0.12
        k = crece(w, 0.35)*(1.0 - suave((w - D + 0.05)/0.22))
        s._son('abre', 'lab_vacio', c + Y, 1.0)
        if k > 0.01:
            la = 1.0 + 0.10*exp(-5.0*frac(w))
            s._q('Hoyo', c + Y*0.006, ry(-0.8*s.t), V(R*k, 1, R*k))
            s._q('Remolino', c + Y*0.02, ry(-4.2*s.t), V(R*0.98*k, 1.6, R*0.98*k))
            s._q('Remolino', c + Y*0.05, ry(-7.0*s.t + 1.0), V(R*0.62*k, 2.6, R*0.62*k))
            s._q('HazS', c, I, V(R*0.97*k, 0.55, R*0.97*k))
            x = c + Y*(1.25 + 0.05*sin(3.0*s.t))
            s._p('Nada', x, I, 0.44*k*la)
            s._p('BordeS', x, I, 0.74*k*la)
            s._q('Remolino', x - Y*0.02, rz(0.32) @ rx(0.22) @ ry(-9.0*s.t), V(1.28, 0.6, 1.28)*k)
            s._p('AroS', x, rz(0.32) @ rx(0.22 + PI*0.5) @ rz(3.0*s.t), 1.02*k)
            s._q('EspiralS', c, ry(6.0*s.t), V(0.50*k, 1.2, 0.50*k))
            s._alumbra(x, 'S', 3.4*k)
            for i in range(s._n(34)):
                q = s._az(8, i)
                T = q.randf_range(1.0, 1.7)
                v = frac(w/T + q.randf())
                g = TAU*q.randf() - 1.6*v - 7.5*v*v*v
                r = (R*q.randf_range(0.75, 1.08) - 0.2)*(1.0 - v*v) + 0.12
                y = 0.10 + 1.15*v*v*v + 0.25*sin(PI*v)*q.randf()
                e = q.randf_range(0.11, 0.21)*suave(v/0.12)*(1.0 - 0.75*v*v)*suave((1.0 - v)/0.06)*k
                gi = ry(g + 4.0*v) @ rx(6.0*v + i)
                if i % 6 == 5:
                    s._p('HuesoN', c + dir_(g)*r + Y*y, gi, 2.1*e)
                elif i % 6 == 4:
                    s._p('Roca0', c + dir_(g)*r + Y*y, gi, 1.5*e)
                else:
                    s._p(['CuboN', 'CuboS', 'CuboN', 'CuboA'][i % 6], c + dir_(g)*r + Y*y, gi, e)
            for j in range(3):
                v = frac(w*0.8 + j/3.0)
                s._q('OndaS', c + Y*0.03, ry(-3.0*v + j), V(1, 0.5, 1)*R*(1.04 - 0.90*v)*nace(v, 0.15, 0.2)*k)
        s._velas(s.sale + 0.15, c, int(D), R*0.97, D - 0.15, 0.8)
        t1 = s.sale + 0.12 + D + 0.14
        if s.t > t1:
            s._son('cierra', 'lab_revienta', c + Y, -1.0, 1.2)
        s._estallido(t1, c + Y*1.2, 1.7, 2, 'S', 14, False, 1.0, 4.0)
        s._volados(t1, c + Y*1.2, 14, 3, 'CuboS', 0.15, 1.2, 3.4, 1.0, 3.6, 0.8)
        s._volados(t1, c + Y*1.2, 5, 4, 'HuesoN', 0.34, 1.0, 2.4, 1.6, 3.6, 0.85)
    def _carga_eclipse(s):
        """La luna del báculo sube, se le despega y se empieza a tapar."""
        x = s._luna()
        u = suave((s.t - 0.45)/0.95)
        k = suave((s.t - 0.35)/0.4)
        p = lv(x, V(0, 3.5, 0.3), u)
        s._son('sube', 'lab_eclipse_carga', p, -1.0)
        s._p('Luna', p, ry(0.6*s.t), (0.13 + 0.42*u)*k)
        s._p('Corona', p, ry(s._cam(p)) @ rx(-0.35) @ rz(0.8*s.t), (0.14 + 0.44*u)*k)
        s._p('BordeA', p, I, (0.24 + 0.52*u)*k)
        s._q('EspiralS', O, ry(-5.0*s.t), V(0.85*k, 3.2*u + 0.1, 0.85*k))
        s._q('HazS', O, I, V(1.05*k, 1.6 + 1.2*u, 1.05*k))
        s._polvo(0.3, 9.0, 16, 1, 0.11, 'BrilloA', O, 1.0, 0.1, 3.0)
        s._alumbra(p, 'A', 2.2*k)
    def _eclipse(s):
        """Una luna negra con aro de fuego verde tapa el cielo. Abajo todo queda en sombra, y seis fuegos cuentan los segundos."""
        ts = s.sale
        w = s.t - ts
        c = s.c
        R = s.R
        D = s.D + s.vuela
        s._son('tapa', 'lab_eclipse', c + Y*2.0, 1.0)
        su = suave(w/0.42)
        fin = suave((w - D - 0.05)/0.45)
        x = lv(V(0, 3.5, 0.3), c + V(0, 5.3, -0.9), su) + Y*(0.06*sin(1.7*s.t) + 1.2*sin(PI*su))
        k = 1.0 - fin
        e = lerpf(0.55, 1.18, su)*k*(1.0 + 0.04*exp(-5.0*frac(w - s.vuela)))
        s._p('Luna', x, ry(0.35*s.t), e)
        s._p('Corona', x, ry(s._cam(x)) @ rx(-0.45) @ rz(0.55*s.t), e*1.02)
        s._p('Corona', x, ry(s._cam(x)) @ rx(-0.45) @ rz(-0.35*s.t + 1.0), e*1.10)
        s._p('BordeA', x, I, e*1.38)
        s._alumbra(x - Y*1.3, 'A', 3.0*k)
        a = crece(w - 0.10, 0.40)*k
        if a > 0.01:
            s._q('Sombra', c + Y*0.008, ry(0.10*s.t), V(R*a, 1, R*a))
            s._q('Sello', c + Y*0.03, ry(0.16*s.t), V(R*0.98*a, 1, R*0.98*a))
            s._q('Sello2', c + Y*0.035, ry(-0.26*s.t), V(R*0.98*a, 1, R*0.98*a))
            s._q('HazS', c, I, V(R*0.975*a, 1.0, R*0.975*a))
            for j in range(4):
                g = TAU*j/4.0 + 0.5*s.t
                s._q('FuegoS', c + dir_(g)*R*0.52*a, ry(-g), V(0.55, 0.85 + 0.12*sin(13.0*s.t + j), 0.55)*a)
        for j in range(int(s.D)):
            u = (w - s.vuela - j)/0.42
            if u > 0.0 and u < 1.0:
                for i in range(3):
                    q = s._az(9, j, i)
                    g = TAU*(i/3.0 + 0.3*q.randf())
                    p = c + dir_(g)*R*q.randf_range(0.25, 0.85)
                    d = p - x
                    s._q('BarraS', x, lleva(Z, d), V(0.045, 0.045, largo(d))*V(1, 1, 1)*nace(u, 0.10, 0.75))
                    s._q('FulgorS', x, lleva(Z, d), V(0.22*nace(u, 0.1, 0.75), 0.22*nace(u, 0.1, 0.75), largo(d)))
                    s._p('DestS', p + Y*0.1, ry(i + u), 0.75*nace(u, 0.15, 0.6))
                    s._q('OndaS', p + Y*0.03, ry(j), V(1, 0.6, 1)*0.85*rapido(u))
        s._velas(ts + 0.25, c, int(s.D), R*0.97, D - 0.25, 1.0)
        s._polvo(ts + 0.2, ts + D, 26, 2, 0.10, 'BrilloS', c, R*0.92, 0.05, 2.0)
        s._polvo(ts + 0.2, ts + D, 12, 3, 0.09, 'CuboN', c, R*0.90, 0.05, 1.6)

    # -------------------------------------------------------------------------- maldiciones
    def _pulga(s, p, g, a, e):
        s._p('Pulga', p, ry(g) @ rx(-a), e)
    def _maldicion_de_pulgas(s):
        """Le tira un puñado de pulgas: le saltan encima, le corren por el cuerpo y no lo dejan en paz."""
        ts = s.sale
        w = s.t - ts
        p = s._el()
        h = s.alto
        D = float(s.mec.get('estado', {}).get('s', 6.0))
        n = 10
        s._son('salta', 'lab_pulgas', s.a, 0.0)
        r = clampf(0.22 + 0.17*h, 0.34, 1.3)
        for i in range(n):
            q = s._az(18, i)
            T = q.randf_range(0.22, 0.34)
            t0 = 0.012*i
            u = (w - t0)/T
            g = TAU*q.randf()
            y0 = h*q.randf_range(0.30, 0.95)
            meta = p + dir_(g)*r + Y*y0
            e = q.randf_range(0.17, 0.24)
            if u > 0.0 and u < 1.0:
                x = lv(s.a, meta, u) + Y*(0.7 + 0.5*q.randf())*4.0*u*(1.0 - u)
                d = meta - s.a
                s._pulga(x, atan2(d.x, d.z), 0.9*(1.0 - 2.0*u), e*suave(u/0.15))
                s._p('BrilloA', x - uno(d)*0.18, ry(i), 0.09)
            elif u >= 1.0 and w < D:
                T2 = q.randf_range(0.45, 0.80)
                j = floor((w - t0 - T)/T2)
                v = frac((w - t0 - T)/T2)
                g1 = g + 2.4*j
                g2 = g + 2.4*(j + 1.0)
                h1 = h*(0.22 + 0.80*frac(0.37*j + q.randf()*0.0 + 0.618*i))
                h2 = h*(0.22 + 0.80*frac(0.37*(j + 1.0) + 0.618*i))
                a = p + dir_(g1)*r*(1.12 - 0.5*(h1/h)*(h1/h)) + Y*h1
                b = p + dir_(g2)*r*(1.12 - 0.5*(h2/h)*(h2/h)) + Y*h2
                k = clampf((v - 0.45)/0.55, 0.0, 1.0)
                o = lv(dir_(g1), dir_(g2), k)
                x = lv(a, b, k) + (o*0.55*r + Y*0.45)*4.0*k*(1.0 - k)
                d = b - a if k > 0.0 else plano(a - p)
                ti = 0.05*sin(60.0*s.t)*(1.0 if v > 0.25 and v < 0.45 else 0.0)
                s._pulga(x + Y*ti, atan2(d.x, d.z), 0.8*(1.0 - 2.0*k)*(1.0 if k > 0.0 else 0.0), e*(1.0 - suave((w - D + 0.3)/0.3)))
                if v < 0.16 and w > 0.5:
                    s._p('BrilloA', a + dir_(g1)*0.08, ry(i + 9.0*v), 0.16*nace(v/0.16, 0.3, 0.5))
        k = entre(w, 0.25, D - 0.3, 0.2, 0.3)
        if k > 0.01:
            s._q('Sello2', p + Y*0.012, ry(1.4*s.t), V(1, 1, 1)*(r + 0.45)*k)
            for i in range(s._n(12)):
                q = s._az(19, i)
                g = TAU*q.randf() + (3.0 + 3.0*q.randf())*s.t*(1.0 if i % 2 == 0 else -1.0)
                s._p('CuboA', p + dir_(g)*(r + 0.18 + 0.12*sin(7.0*s.t + i)) + Y*h*(0.2 + 0.8*q.randf() + 0.08*sin(11.0*s.t + 2.0*i)), ry(g), 0.038*k)
        s._estallido(ts + 0.24, p + Y*h*0.6, 0.85, 0, 'A', 8, False)
        s._alumbra(p + Y*h*0.6, 'A', 1.6*exp(-2.0*maxf(0.0, w - 0.24))*suave(w/0.2))
    def _carga_mirada_de_piedra(s):
        """Se le encienden los ojos y delante se le arma un anillo de runas."""
        x = s._cara()
        k = suave((s.t - 0.20)/0.6)
        s._son('mira', 'lab_mirada_carga', x, -3.0)
        for l in range(2):
            o = x + X*(0.13 if l == 0 else -0.13)
            s._p('BrilloA', o + Z*0.06, rz(1.5*s.t), (0.20 + 0.05*sin(30.0*s.t))*k)
            s._p('BordeA', o, I, 0.13*k)
        for i in range(4):
            g = TAU*i/4.0 + 1.9*s.t
            s._p('Runa%d' % i, x + V(cos(g)*0.72, sin(g)*0.62, 0.42), rz(0.12*sin(3.0*s.t + i)), 0.27*crece(s.t - 0.25 - 0.10*i, 0.2))
        s._p('AroA', x + Z*0.44, rz(-1.5*s.t), 0.72*k)
        s._alumbra(x + Z*0.3, 'A', 1.6*k)
    def _mirada_de_piedra(s):
        """De los ojos le salen dos rayos verdes que se juntan en el otro y lo dejan hecho estatua."""
        ts = s.sale
        tp = ts + s.vuela
        w = s.t - ts
        x = s._cara()
        b = s._el() + Y*s.alto*0.62
        s._son('rayo', 'lab_mirada', x, 0.0)
        e = suave(w/0.05)*(1.0 - suave((w - 0.42)/0.18))
        if e > 0.01:
            for l in range(2):
                o = x + X*(0.13 if l == 0 else -0.13)
                d = b - o
                L = largo(d)*rapido(w/0.16)
                M = lleva(Z, d)
                s._q('BarraA', o, M, V(0.036*e, 0.036*e, L))
                s._q('FulgorA', o, M, V(0.13*e, 0.13*e, L))
                s._p('BrilloA', o, rz(9.0*s.t), 0.36*e)
            d = b - x
            L = largo(d)*rapido(w/0.16)
            M = lleva(Z, d)
            s._q('FulgorP', x, M, V(0.24*e, 0.24*e, L))
            for j in range(6):
                u = frac(j/6.0 + 1.9*w)
                s._p('AroP', x + uno(d)*L*u, M @ rz(4.0*s.t + j), (0.20 + 0.42*u)*e*nace(u, 0.15, 0.12))
            for i in range(s._n(10)):
                q = s._az(20, i)
                u = frac(q.randf() + 2.3*w)
                g = TAU*q.randf() + 5.0*u
                s._p('Roca%d' % (i % 2), x + uno(d)*L*u + M @ V(cos(g), sin(g), 0)*(0.16 + 0.22*u), ry(9.0*u + i) @ rx(5.0*u), 0.085*e*nace(u, 0.2, 0.2))
            s._alumbra(lv(x, b, 0.6), 'A', 3.0*e)
        i = 0
        for g in s.golpes:
            if i == 0:
                s._son('piedra', 'lab_piedra', g[1] + Y, 0.0)
                s._petrifica(g[0], s._el(), g[2], float(s.mec.get('estado', {}).get('s', 2.0)), 0)
                u = (s.t - g[0])/0.5
                if u > 0.0 and u < 1.0:
                    s._q('GrietaA', s._el() + Y*0.01, ry(0.7), V(1, 1, 1)*(0.5 + 0.9*rapido(u*2.0))*suave((1.0 - u)/0.4))
            i += 1
        s._estallido(tp, b, 1.0, 9, 'A', 8, False)
    def _carga_mal_de_ojo(s):
        x = s._mano() + Z*0.16 + Y*0.05
        k = suave((s.t - 0.10)/0.35)
        s._son('junta', 'lab_junta', x, -4.0, 1.25)
        s._ojo(x, ry(0.0), 0.17*k, 0.25 + 0.5*suave((s.t - 0.28)/0.15)*(1.0 - 0.9*nace((s.t - 0.46)/0.12, 0.4, 0.4)))
        s._alumbra(x, 'S', 1.2*k)
    def _ojo(s, x, M, e, ab):
        """El ojo malo. ab: cuánto se abre, de 0 a 1."""
        s._p('Ojo', x, M, e*0.96)
        s._p('ParpadoA', x, M @ rx(-1.05*ab), e)
        s._p('ParpadoB', x, M @ rx(0.62*ab), e)
    def _mal_de_ojo(s):
        """Arriba del otro se abre un ojo enorme, lo mira feo, pestañea una vez y se cierra. Le queda una runa encima."""
        ts = s.sale
        w = s.t - ts
        p = s._el()
        h = s.alto
        y = h + 1.35
        g = s._cam(p)
        D = float(s.mec.get('estado', {}).get('s', 4.0))
        s._son('abre', 'lab_ojo', p + Y*y, 0.0)
        k = crece(w + 0.06, 0.16)*(1.0 - suave((w - 1.55)/0.22))
        if k > 0.01:
            pe = nace((w - 0.72)/0.20, 0.4, 0.45)
            ab = suave((w - 0.02)/0.12)*(1.0 - pe)*(1.0 - suave((w - 1.38)/0.16))
            M = ry(g + 0.30*sin(2.6*w)) @ rx(0.34)
            x = p + Y*(y + 0.07*sin(4.0*w))
            s._ojo(x, M, 0.70*k, ab)
            for j in range(3):
                q = frac(0.9*w + j/3.0)
                s._p('AroS', x, M @ rz(2.0*w), (0.85 + 0.55*q)*nace(q, 0.2, 0.5)*k)
            s._q('HazS', p, I, V(0.70*ab, y*1.25, 0.70*ab)*k)
            s._q('Sello', p + Y*0.012, ry(-1.8*s.t), V(1, 1, 1)*1.10*k)
            for i in range(4):
                a = TAU*i/4.0 - 2.2*s.t
                s._p('Runa%d' % ((i + 2) % 4), p + dir_(a)*1.02 + Y*h*0.55, ry(PI*0.5 - a), 0.36*crece(w - 0.05*i, 0.2)*k)
            s._alumbra(x - Y*0.8, 'S', 3.2*k*ab)
        s._estallido(ts, p + Y*h*0.6, 1.1, 1, 'S', 9, False)
        s._estallido(ts + 1.60, p + Y*y, 0.9, 2, 'S', 8, False)
        e = crece(w - 1.62, 0.25)*(1.0 - suave((w - D + 0.3)/0.3))
        s._p('Runa2', p + Y*(h + 0.42 + 0.04*sin(3.0*s.t)), ry(g + 0.5*sin(1.6*s.t)), 0.42*e)
    def _carga_plaga(s):
        """El frasco: lo agita, hierve y se le escapan burbujas."""
        x = s._mano() + Y*0.12
        k = crece(s.t - 0.12, 0.25)
        s._son('hierve', 'lab_burbujas', x, -3.0)
        s._p('Frasco', x, rz(0.35*sin(19.0*s.t)*suave((s.t - 0.4)/0.2)) @ rx(0.2*sin(13.0*s.t)), 0.34*k)
        for i in range(s._n(8)):
            q = s._az(21, i)
            u = frac(1.2*s.t + q.randf())
            s._p('Burbuja', x + Y*(0.24 + 0.75*u) + dir_(TAU*q.randf())*(0.04 + 0.16*u) + X*0.05*sin(9.0*u + i), I, 0.075*q.randf_range(0.6, 1.4)*nace(u, 0.2, 0.12)*k)
        s._alumbra(x, 'A', 1.5*k)
    def _plaga(s):
        """El frasco vuela, se rompe y suelta una nube verde llena de burbujas. De la nube asoman calaveras."""
        ts = s.sale
        w = s.t - ts
        c = s.c
        R = s.R
        D = s.D
        tv = 0.20
        u = w/tv
        if u < 1.0:
            x = lv(s.a, c + Y*0.2, u) + Y*1.5*4.0*u*(1.0 - u)*0.6
            s._p('Frasco', x, rx(16.0*w) @ rz(5.0*w), 0.40)
            for i in range(5):
                v = u - 0.09*(i + 1)
                if v > 0.0:
                    s._p('Burbuja', lv(s.a, c + Y*0.2, v) + Y*3.6*v*(1.0 - v), I, 0.10*(1.0 - 0.15*i))
            s._alumbra(x, 'A', 1.8)
            return
        w = w - tv
        s._son('rompe', 'lab_frasco', c, 0.0)
        s._son('nube', 'lab_plaga', c + Y*0.5, 0.0)
        s._estallido(ts + tv, c + Y*0.25, 1.7, 0, 'A', 14, True, 2.0, 5.0)
        s._volados(ts + tv, c + Y*0.2, 12, 1, 'Trozo', 0.20, 1.0, 3.0, 1.6, 4.2, 0.8)
        fin = suave((w - D + tv)/0.55)
        k = crece(w, 0.45)*(1.0 - fin)
        if k > 0.01:
            s._q('Sello2', c + Y*0.012, ry(0.4*s.t), V(R*k, 1, R*k)*1.16)
            s._q('HazA', c, I, V(R*0.98*k, 1.5 + 0.2*sin(4.0*s.t), R*0.98*k))
            s._q('OndaA', c + Y*0.02, ry(-0.3*s.t), V(R*k, 0.8, R*k))
            for i in range(13):
                q = s._az(22, i)
                g = TAU*0.618*i + (0.35 if i % 2 == 0 else -0.28)*s.t
                r = R*0.80*sqrt((i + 0.3)/13.0)
                e = R*q.randf_range(0.27, 0.40)*(1.0 + 0.10*sin(2.3*s.t + 1.9*i))*crece(w - 0.03*i, 0.4)*(1.0 - fin)
                y = 0.04 + 0.10*q.randf() + 0.05*sin(1.7*s.t + i)
                s._q('Nube%d' % (i % 2), c + dir_(g)*r + Y*y, ry(g + 0.4*s.t), V(1, 1.15, 1)*e)
                if i % 2 == 0:
                    s._q('Nube%d' % ((i + 1) % 2), c + dir_(g + 0.5)*r*0.72 + Y*(y + 0.42*e + 0.10*sin(1.3*s.t + 2.0*i)), ry(-g - 0.5*s.t), V(1, 1.2, 1)*e*0.66)
            for i in range(s._n(20)):
                q = s._az(23, i)
                T = q.randf_range(0.9, 1.6)
                v = frac(w/T + q.randf())
                g = TAU*q.randf()
                r = R*0.86*sqrt(q.randf())
                e = q.randf_range(0.07, 0.19)
                x = c + dir_(g)*r + Y*(0.30 + 1.25*v) + X*0.09*sin(8.0*v + i)
                s._p('Burbuja', x, I, e*suave(v/0.25)*(1.0 if v < 0.90 else 0.0)*k)
                if v >= 0.90:
                    s._p('BrilloA', x, ry(9.0*v), 1.1*e*nace((v - 0.90)/0.10, 0.3, 0.6)*k)
            for i in range(3):
                v = frac(w/1.9 + i/3.0)
                g = TAU*(i/3.0 + 0.21*floor(w/1.9 + i/3.0)) + 0.4
                x = c + dir_(g)*R*0.45 + Y*(0.35 + 1.55*v)
                s._p('Calavera', x, ry(s._cam(x) + 0.5*sin(3.0*v)) @ rx(-0.25), 0.88*nace(v, 0.30, 0.40)*k)
            s._alumbra(c + Y*0.9, 'A', 2.4*k)
        s._velas(ts + tv, c, int(D), R*0.99, D - tv, 0.85)
    def _carga_maldicion_ancestral(s):
        """Las runas le dan la vuelta y arriba se va armando la calavera del primer perro."""
        k = suave((s.t - 0.20)/0.6)
        s._son('reza', 'lab_ancestral_carga', Y, -1.0)
        for i in range(6):
            g = TAU*i/6.0 + 1.5*s.t
            s._p('Runa%d' % (i % 4), dir_(g)*1.18 + Y*(0.95 + 0.14*sin(3.0*s.t + i)), ry(PI*0.5 - g), 0.44*crece(s.t - 0.20 - 0.12*i, 0.25))
        e = suave((s.t - 0.55)/0.7)
        x = V(0, 3.00 + 0.06*sin(4.0*s.t), 0.1)
        s._p('Calavera', x, ry(s._cam(x)) @ rx(0.05), 0.86*e)
        s._q('EspiralA', O, ry(-4.0*s.t), V(0.95*k, 2.6*e + 0.1, 0.95*k))
        s._q('HazS', O, I, V(1.25*k, 1.3, 1.25*k))
        s._polvo(0.3, 9.0, 14, 1, 0.10, 'BrilloA', O, 1.1, 0.1, 2.6)
        s._alumbra(V(0, 2.6, 0.5), 'A', 2.2*e)
    def _maldicion_ancestral(s):
        """Un círculo de runas. Del medio sale la calavera gigante del primer perro, abre la boca y maldice a todos: a cada uno le queda una calaverita verde encima."""
        ts = s.sale
        tp = ts + s.vuela
        w = s.t - ts
        c = s.c
        R = s.R
        s._son('sale', 'lab_ancestral', c + Y, 1.0)
        fin = suave((w - 2.10)/0.45)
        k = crece(w, 0.30)*(1.0 - fin)
        if k > 0.01:
            s._q('Sombra', c + Y*0.008, ry(-0.2*s.t), V(R*0.92*k, 1, R*0.92*k))
            s._q('Sello', c + Y*0.02, ry(0.9*s.t), V(R*k, 1, R*k))
            s._q('Sello2', c + Y*0.03, ry(-1.4*s.t), V(R*k, 1, R*k))
            s._q('HazS', c, I, V(R*0.985*k, 1.5, R*0.985*k))
            for i in range(8):
                g = TAU*i/8.0 + 1.1*s.t
                s._p('Runa%d' % (i % 4), c + dir_(g)*R*0.84 + Y*(0.62 + 0.12*sin(3.0*s.t + i)), ry(PI*0.5 - g), 0.62*crece(w - 0.03*i, 0.2)*(1.0 - fin))
        g = s._cam(c)
        su = rapido((w - 0.05)/0.42)
        gr = suave((s.t - tp + 0.05)/0.10)*(1.0 - suave((s.t - tp - 0.70)/0.3))
        e = 2.35*suave((w - 0.02)/0.10)*(1.0 - fin)
        x = c + Y*(-0.7 + 2.5*su + 0.08*sin(3.0*s.t) + 0.9*fin)
        s._p('Calavera', x, ry(g + 0.05*sin(31.0*s.t)*gr) @ rx(-0.12 - 0.34*gr), e)
        u = (s.t - tp)/0.40
        if u > 0.0 and u < 1.0:
            s._p('BordeA', x, I, R*(0.4 + 0.8*rapido(u))*suave((1.0 - u)/0.5))
        s._q('EspiralA', c, ry(-5.0*s.t), V(1.1*k, 2.4*su + 0.05, 1.1*k))
        for i in range(8):
            a = TAU*i/8.0 + 0.7*s.t
            s._p('FuegoS' if i % 2 == 0 else 'Fuego', c + dir_(a)*0.85*k, lleva(Y, Y + dir_(a)*0.35) @ ry(a), (0.95 + 0.12*sin(12.0*s.t + i))*k)
        for j in range(4):
            u = (s.t - tp - 0.13*j)/0.62
            if u > 0.0 and u < 1.0:
                s._q('OndaA' if j % 2 == 0 else 'OndaS', c + Y*(0.03 + 0.01*j), ry(j), V(1, 1.4*(1.0 - u) + 0.3, 1)*R*rapido(u))
                s._p('AroA', x + sd(g)*(0.9 + 1.8*u), ry(g) @ rx(-0.2) @ rz(2.0*u), (0.35 + 1.1*u)*suave((1.0 - u)/0.4))
        s._estallido(tp, c + Y*0.2, 2.2, 1, 'A', 14, False, 2.0, 5.0)
        s._alumbra(c + Y*1.8, 'A', 5.0*k*(0.5 + 0.5*gr))
        i = 0
        for q in s.golpes:
            v = s.t - q[0]
            p = q[1]
            if v > 0.0:
                a = s._cam(p)
                y = q[2] + 0.60
                e = crece(v - 0.10, 0.30)*(1.0 - suave((v - 3.0)/0.4))
                s._p('Calavera', p + Y*(y - 0.9*(1.0 - rapido((v - 0.10)/0.4)) + 0.05*sin(3.5*s.t + i)), ry(a + 0.6*sin(1.7*s.t + i)), 0.58*e)
                s._corona(q[0], p, 0.55, 7, 20 + i, 0.6, 1.1)
                s._q('EspiralS', p, ry(-6.0*s.t), V(0.55, q[2]*1.1, 0.55)*entre(v, 0.0, 0.8, 0.12, 0.3))
            i += 1

    # -------------------------------------------------------------------------- espíritus
    def _hueso_fantasma(s):
        """El hueso salta de uno en otro. Detrás corre un perro fantasma que lo quiere de vuelta, y al final lo agarra."""
        ts = s.sale
        P = [s.a]
        T = [ts]
        for g in s.puntos:
            P.append(g[1])
            T.append(maxf(g[0], T[tam(T) - 1] + 0.05))
        n = tam(P)
        if n == 1:
            P.append(V(0, 1.0, 4.0))
            T.append(ts + 0.25)
            n = 2
        s._son('tira', 'lab_hueso', s.a, 0.0)
        ul = T[n - 1]
        x = P[n - 1]
        for i in range(1, n):
            if s.t < T[i]:
                u = clampf((s.t - T[i - 1])/(T[i] - T[i - 1]), 0.0, 1.0)
                x = lv(P[i - 1], P[i], u) + Y*(0.30 if i == 1 else 0.70)*4.0*u*(1.0 - u)
                break
        w = s.t - ul
        if w > 0.0:
            x = P[n - 1] + Y*(0.3 + 2.4*w - 3.2*w*w)
        if w < 0.42:
            s._p('HuesoE', x, ry(s._cam(x)) @ rz(19.0*s.t), 0.74*suave((0.42 - w)/0.08))
            s._alumbra(x, 'E', 2.0)
        for i in range(s._n(10)):
            r = s.t - 0.014*(i + 1)
            if r > ts and w < 0.4:
                y = P[n - 1]
                for j in range(1, n):
                    if r < T[j]:
                        u = clampf((r - T[j - 1])/(T[j] - T[j - 1]), 0.0, 1.0)
                        y = lv(P[j - 1], P[j], u) + Y*(0.30 if j == 1 else 0.70)*4.0*u*(1.0 - u)
                        break
                if r < ul:
                    s._p('BrilloE' if i % 2 == 0 else 'BrilloA', y + V(0.05*sin(9.0*i), 0.05*cos(7.0*i), 0), ry(i + 9.0*s.t), 0.18*(1.0 - i/10.0))
        r = s.t - 0.20
        k = suave((s.t - ts)/0.10)*(1.0 - suave((w - 0.62)/0.30))
        if k > 0.01:
            a = plano(s.a) + V(0, 0, -0.2)
            b = plano(P[1])
            u = 1.0
            for i in range(1, n):
                if r < T[i]:
                    a = plano(P[i - 1]) if i > 1 else a
                    b = plano(P[i])
                    u = clampf((r - T[i - 1])/(T[i] - T[i - 1]), 0.0, 1.0)
                    break
                a = plano(P[i - 1])
                b = plano(P[i])
            sa = suave((w - 0.10)/0.30)
            y = 1.05*sin(PI*clampf((w - 0.12)/0.62, 0.0, 1.0))
            p = lv(a, b, u)
            p.y = s._piso(p) + y
            d = b - a
            s._lobo(p, atan2(d.x, d.z), 0.86*k, 3.4*(s.t - ts), 1.0 - 0.7*sa, 0.65 - 0.5*suave((w - 0.36)/0.08), -0.55*sa, -0.55*sa, False, True)
        i = 0
        for g in s.puntos:
            s._estallido(g[0], g[1], 1.05, i, 'E', 8, False)
            u = (s.t - g[0])/0.42
            if u > 0.0 and u < 1.0:
                s._p('AroE', g[1], lleva(Z, Z + Y*0.3) @ rz(3.0*u), 0.75*rapido(u)*suave((1.0 - u)/0.5))
                s._p('Tajo', g[1] + Y*0.05, ry(atan2(-g[1].x, -g[1].z)), 0.72*nace(u, 0.12, 0.6))
                s._son('toc%d' % i, 'lab_hueso_da', g[1], 0.0, 1.0 + 0.14*i)
            i += 1
    def _sello_de_piedra(s):
        """Golpea el suelo con el báculo: se dibuja el círculo y se levantan ocho piedras con runas. Todos los de adentro quedan hechos estatua."""
        ts = s.sale
        w = s.t - ts
        R = s.R
        T = float(s.mec.get('estado', {}).get('s', 1.5))
        s._son('golpe', 'lab_sello', O, 1.0)
        fin = suave((w - T)/0.35)
        k = rapido(w/0.14)*(1.0 - fin)
        if k > 0.01:
            s._q('SelloP', Y*0.014, ry(0.25*w), V(R*k, 1, R*k))
            s._q('GrietaA', Y*0.022, ry(0.6), V(R*0.98*k, 1, R*0.98*k))
            s._q('HazA', O, I, V(R*0.98*k, 0.55 + 1.6*exp(-5.0*w), R*0.98*k))
            s._alumbra(Y*0.8, 'A', 1.5*k + 4.0*exp(-7.0*w))
        for i in range(8):
            g = TAU*(i + 0.5)/8.0
            p = sd(g)*R*0.93
            p.y = s._piso(p)
            e = crece(w - 0.05 - 0.018*i, 0.15)
            hu = suave((w - T - 0.02*i)/0.35)
            s._q('Lapida%d' % (i % 4), p - Y*1.25*hu, ry(g + PI) @ rx(-0.10 + 0.05*sin(3.0*i)), V(1.0, 0.15 + 0.85*e, 1.0)*0.86*suave(e*4.0))
            s._volados(ts + 0.05 + 0.018*i, p + Y*0.05, 3, 10 + i, 'Roca%d' % (i % 2), 0.13, 0.3, 1.2, 1.6, 3.2, 0.55)
            u = (w - 0.02 - 0.012*i)/0.45
            if u > 0.0 and u < 1.0:
                for j in range(3):
                    r = R*(0.28 + 0.22*j)
                    a = g + 0.26*(j % 2)
                    v = (w - 0.03 - 0.05*j)/0.40
                    s._q('Pico%d' % ((i + j) % 3), sd(a)*r, lleva(Y, Y + sd(a)*0.45) @ ry(3.0*i), V(0.62, 0.72 + 0.12*j, 0.62)*nace(v, 0.22, 0.45))
        s._estallido(ts, Y*0.12, 2.0, 0, 'P', 16, True, 2.0, 4.6)
        u = w/0.45
        if u > 0.0 and u < 1.0:
            s._q('OndaA', Y*0.03, ry(0.4), V(1, 1.2*(1.0 - u) + 0.3, 1)*R*1.10*rapido(u))
        i = 0
        for g in s.golpes:
            s._petrifica(g[0], g[1], g[2], T, i)
            i += 1
    def _espiritu_guardian(s):
        """Un labrador fantasma corre alrededor de él y no deja que nada lo toque. Cuando se le acaba el tiempo, se despide con un aullido."""
        ts = s.sale
        w = s.t - ts
        D = s.D
        c = s._yo()
        s._son('llega', 'lab_guardian', c + Y, 0.0)
        k = crece(w, 0.30)*(1.0 - suave((w - D + 0.05)/0.35))
        ad = suave((w - D + 0.90)/0.35)
        r = 1.42
        vu = 3.6
        g = -vu*w + 0.5*vu*maxf(0.0, w - D + 0.9)*ad
        if k > 0.01:
            p = c + dir_(g)*r*(0.5 + 0.5*suave(w/0.35))
            p.y = s._piso(p) + 0.10 + 0.03*sin(6.0*s.t)
            s._lobo(p, -g + PI, 0.80*k, 2.1*w, 1.0 - ad, 0.10 + 0.55*ad, -0.10 - 0.80*ad, -0.10*ad, False, True)
            for j in range(s._n(9)):
                a = g + 0.24*(j + 1.6)
                s._p('BrilloE' if j % 3 != 0 else 'BrilloA', c + dir_(a)*r + Y*(0.55 + 0.20*sin(7.0*a + j)), ry(3.0*s.t + j), 0.17*(1.0 - j/9.0)*k*(1.0 - ad))
            la = 1.0 + 0.03*sin(5.0*s.t)
            s._p('BordeE', c + Y*1.02, ry(0.3*s.t), 1.28*k*la)
            s._q('SelloE', c + Y*0.014, ry(0.5*s.t), V(1, 1, 1)*1.62*k)
            s._q('HazE', c, I, V(1.55*k, 0.75, 1.55*k))
            for j in range(2):
                s._q('EspiralE', c, ry((4.0 if j == 0 else -3.0)*s.t), V(1.20 + 0.10*j, 1.9, 1.20 + 0.10*j)*k*(0.35 + 0.65*exp(-1.5*w)))
            s._alumbra(p + Y*0.6, 'E', 1.8*k)
        s._estallido(ts, c + Y*0.9, 1.35, 0, 'E', 12, True)
        s._estallido(ts + D, c + Y*1.0, 1.3, 1, 'E', 14, False)
    def _aullido_fantasma(s):
        """Aúlla, y detrás se levanta la cabeza enorme del lobo que lo acompaña, que aúlla con él. Las ondas dejan a todos sin ver."""
        ts = s.sale
        w = s.t - ts
        R = s.R
        s._son('aulla', 'lab_aullido', Y*1.6, 2.0)
        k = crece(w, 0.22)*(1.0 - suave((w - 0.95)/0.30))
        if k > 0.01:
            s._cabeza(V(0, 2.20 + 0.40*rapido(w/0.3), -1.05), rx(-0.62 + 0.04*sin(37.0*w)), 3.7*k, 0.62 + 0.05*sin(41.0*w), False, False)
            for i in range(2):
                s._p('LoboT', V(0, 1.75 - 0.75*i + 0.35*rapido(w/0.3), -1.35 - 0.10*i), rx(-1.25) @ rz(0.05*sin(33.0*w)), (3.0 - 0.7*i)*k)
            s._q('HazE', V(0, 0, -0.6), I, V(1.15*k, 3.2, 1.15*k))
            s._alumbra(V(0, 2.4, 0.2), 'E', 3.5*k)
        for j in range(5):
            u = (w - 0.02 - 0.15*j)/0.60
            if u > 0.0 and u < 1.0:
                r = R*rapido(u)
                s._q('OndaE', Y*(0.02 + 0.006*j), ry(j), V(1, 1.8*(1.0 - u) + 0.4, 1)*r)
                s._p('AroE', V(0, 2.75 + 2.1*u, 0.30 + 1.25*u), rx(-0.95) @ rz(2.0*u + j), (0.25 + 1.35*u)*suave((1.0 - u)/0.4))
                if j % 2 == 0:
                    s._q('DomoE', O, I, V(r, r*0.62, r)*suave((1.0 - u)/0.35))
        for i in range(s._n(18)):
            q = s._az(24, i)
            u = (w - 0.4*q.randf())/q.randf_range(0.5, 0.9)
            g = TAU*q.randf()
            if u > 0.0 and u < 1.0:
                s._p('BrilloE', dir_(g + 0.4*u)*R*rapido(u)*q.randf_range(0.5, 1.0) + Y*(0.4 + 1.5*q.randf()), ry(5.0*u + i), 0.20*nace(u, 0.2, 0.6))
        i = 0
        for g in s.golpes:
            v = (s.t - g[0])/1.5
            if v > 0.0 and v < 1.0:
                for j in range(4):
                    a = TAU*(j/4.0 + 0.9*v*1.5) + i
                    s._p('Media' if j % 2 == 0 else 'MediaA', g[1] + V(cos(a)*0.38, g[2] + 0.24 + 0.05*sin(9.0*v + j), sin(a)*0.38), ry(-a), 0.12*nace(v, 0.10, 0.2))
            s._estallido(g[0], g[1] + Y*g[2]*0.6, 0.9, 5 + i, 'E', 5, False)
            i += 1
    def _carga_manada_espectral(s):
        """Se abre un remolino verde detrás de él y se asoman las orejas."""
        p = V(0, 0, -1.5)
        k = suave((s.t - 0.20)/0.8)
        s._son('abre', 'lab_manada_carga', p, -1.0)
        s._q('Hoyo', p + Y*0.004, ry(-0.6*s.t), V(1.45*k, 1, 1.45*k))
        s._q('SelloE', p + Y*0.03, ry(0.8*s.t), V(1.55*k, 1, 1.55*k))
        s._q('EspiralA', p, ry(-6.0*s.t), V(1.10*k, 1.9*k + 0.05, 1.10*k))
        s._q('EspiralE', p, ry(5.0*s.t), V(1.40*k, 1.2*k + 0.05, 1.40*k))
        s._q('HazE', p, I, V(1.42*k, 1.4, 1.42*k))
        so = suave((s.t - 0.85)/0.5)
        for i in range(4):
            g = TAU*(i + 0.5)/4.0
            s._cabeza(p + dir_(g)*0.62 + Y*(-0.42 + 0.72*so + 0.04*sin(6.0*s.t + 2.0*i)), ry(0.35*cos(g)) @ rx(0.12*sin(3.0*s.t + i)), 0.92*so, 0.06, False, False)
        s._polvo(0.3, 9.0, 16, 1, 0.12, 'BrilloE', p, 1.3, 0.1, 2.0)
        s._alumbra(p + Y*0.8, 'E', 2.0*k)
    def _manada_espectral(s):
        """Salen cuatro lobos del remolino, aúllan y se van encima de los enemigos. Cada lobo es [dónde, hacia dónde mira, cuánto corre, cuándo mordió, lo que lleva andado]."""
        ts = s.sale
        w = s.t - ts
        p = V(0, 0, -1.5)
        s._son('sale', 'lab_manada', p + Y, 2.0)
        k = 1.0 - suave((w - 0.55)/0.6)
        if k > 0.01:
            s._q('Hoyo', p + Y*0.004, ry(-0.6*s.t), V(1.45*k, 1, 1.45*k))
            s._q('SelloE', p + Y*0.03, ry(0.8*s.t), V(1.55*k, 1, 1.55*k))
            s._q('EspiralA', p, ry(-6.0*s.t), V(1.10*k, 1.9*k, 1.10*k)*suave((0.35 - w)/0.35))
            s._q('HazE', p, I, V(1.42*k, 2.2, 1.42*k)*(0.2 + 0.8*suave((0.6 - w)/0.6)))
            s._alumbra(p + Y*0.8, 'E', 4.0*k)
        s._estallido(ts, p + Y*0.5, 2.2, 0, 'E', 18, True, 2.5, 5.0)
        s._polvo(ts, ts + 0.9, 14, 1, 0.13, 'BrilloA', p, 1.3, 0.1, 2.4)
        i = 0
        for l in s.lobos:
            v = w - 0.04*i
            au = nace((v - 0.30)/0.60, 0.25, 0.3)*(1.0 - minf(1.0, 2.0*l[2]))
            mo = s.t - l[3]
            mu = nace(mo/0.38, 0.25, 0.4)
            e = 0.92*crece(v, 0.25)*(1.0 - suave((w - s.D + 0.10)/0.4))
            y = 1.1*sin(PI*clampf(v/0.42, 0.0, 1.0)) + 0.30*mu
            q = l[0] + Y*y + sd(l[1])*0.30*mu
            s._lobo(q, l[1], e, l[4], maxf(l[2], 0.8*(1.0 - suave(v/0.42))), 0.10 + 0.70*au + 0.75*mu, -0.05 - 0.80*au - 0.25*mu, -0.28*mu, False, False)
            if mo > 0.0 and mo < 0.30:
                s._p('Tajo', l[0] + sd(l[1])*0.95 + Y*0.80, ry(l[1] + PI), 0.80*nace(mo/0.30, 0.15, 0.6))
                s._p('DestE', l[0] + sd(l[1])*0.95 + Y*0.80, ry(9.0*mo), 0.62*nace(mo/0.24, 0.15, 0.6))
            i += 1
        s._alumbra(p + Y, 'E', 0.2)
