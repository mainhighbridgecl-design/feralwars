"""Cómo se mueven los quince tiros del Beagle rastreador y el ataque básico de sus tres armas. Las piezas son de beagle_disparos.py.

Cada uno es una función que en cada cuadro dice dónde va cada pieza, con t desde que empieza el gesto y sale, el segundo en que lo suelta. Los segundos de cada bala son los de beagle_pelea.py (TIROS).
Está escrito con las pocas palabras de beagle_magia.py para que beagle_a_godot.py lo pase igual al juego (juego3d/habilidades/tiros_beagle.gd): se cambia acá y se vuelve a pasar.
Conservan los tamaños, los alcances y los tiempos de juego/datos/habilidades.json.
"""
from beagle_magia import *

# ------------------------------------------------------------------------------ ayudas sueltas
def crece(w, T=0.22):
    return 0.0 if w <= 0.0 else suave(w/T)*(1.0 + 0.16*exp(-9.0*w)*cos(16.0*w))
def sd(g):
    return V(sin(g), 0, cos(g))
def entre(t, t0, t1, ab=0.15, ci=0.3):
    return suave((t - t0)/ab)*(1.0 - suave((t - t1)/ci))

class Tiros(Magia):
    # -------------------------------------------------------------------------- piezas que se repiten
    def _hojas(s, t0, p, n, k0, e, v, sube, dura):
        """Hojas de otoño en él, pétalos en ella: salen de golpe, el aire las frena, caen meciéndose y se quedan un rato en el suelo."""
        w = s.t - t0
        if w <= 0.0 or w > dura + 0.35:
            return
        y0 = s._piso(p) + 0.03
        for i in range(s._n(n)):
            q = s._az(21, k0, i)
            g = q.randf_range(0.0, TAU)
            f = q.randf()
            r = v*q.randf_range(0.30, 1.0)*(1.0 - exp(-3.6*w))
            y = p.y + sube*q.randf_range(0.35, 1.0)*(1.0 - exp(-4.5*w)) - 0.95*maxf(0.0, w - 0.10) - 0.35*w*w
            x = p + dir_(g)*r
            h = e*q.randf_range(0.70, 1.30)*suave(w/0.05)*suave((dura + 0.35 - w)/0.35)
            if y > y0:
                m = 0.20*sin(4.2*w + TAU*f)*suave(w/0.4)
                s._p('Hoja%d' % (i % 6), V(x.x - sin(g)*m, y, x.z + cos(g)*m), ry(g + 2.5*w*(f - 0.5)) @ rx(1.2*sin(5.0*w + i)) @ rz(0.9*cos(4.1*w + 2.0*i)), h)
            else:
                s._p('Hoja%d' % (i % 6), V(x.x, y0, x.z), ry(g + 3.0*f), h)
    def _humito(s, t0, p, d, n, k0, e, lejos, dura):
        """Copos de humo que salen hacia d, se frenan, suben y se achican."""
        w = s.t - t0
        if w <= 0.0 or w > dura:
            return
        for i in range(s._n(n)):
            q = s._az(22, k0, i)
            T = dura*q.randf_range(0.55, 1.0)
            u = w/T
            if u < 1.0:
                r = V(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5)
                x = p + (d*q.randf_range(0.2, 1.0) + r*0.55)*lejos*rapido(u) + Y*0.45*u*u*e*3.0
                s._p('Humo%d' % (i % 3), x, ry(TAU*q.randf() + 1.2*w) @ rx(0.9*w), e*q.randf_range(0.65, 1.25)*(0.45 + 0.75*rapido(u))*suave((1.0 - u)/0.55))
    def _anillo(s, t0, p, d, r0, r1, e, lejos, dura, n):
        """Un anillo de humo: avanza, se abre y se adelgaza."""
        u = (s.t - t0)/dura
        if u <= 0.0 or u >= 1.0:
            return
        M = lleva(Z, d)
        k = rapido(u)
        for i in range(s._n(n)):
            g = TAU*i/n + 0.5*u
            o = M @ V(cos(g), sin(g), 0)
            s._p('Humo%d' % (1 + i % 2), p + d*lejos*k + o*lerpf(r0, r1, k), M @ rz(g) @ rx(-5.0*k), e*(0.55 + 0.55*k)*suave((1.0 - u)/0.65)*(1.0 + 0.16*sin(2.4*i)))
    def _fogon(s, t0, p, d, e, k0):
        """El fogonazo en la boca del arma: dura un parpadeo, y deja humo."""
        w = s.t - t0
        if w < 0.0 or w > 0.8:
            return
        if w < 0.13:
            k = e*(0.75 + 0.55*suave(w/0.03))*(1.0 - 0.75*suave((w - 0.04)/0.09))
            s._p('Fogon', p - d*0.05*e, lleva(Z, d) @ rz(2.39*k0), k)
            s._alumbra(p + d*0.4, 'F', 4.5*e*(1.0 - w/0.13))
        for i in range(s._n(7)):
            q = s._az(23, k0, i)
            T = q.randf_range(0.14, 0.30)
            if w < T:
                r = uno(d*1.5 + V(q.randf() - 0.5, q.randf() - 0.35, q.randf() - 0.5)*1.9)
                s._q('BrilloF', p + r*(0.2 + 6.0*w*(1.0 - 0.5*w/T))*e, lleva(Y, r), V(0.05, 0.16, 0.05)*e*(1.0 - w/T))
        s._humito(t0 + 0.02, p, d, 5, k0, 0.20*e, 0.80*e, 0.62)
    def _bala(s, t0, p, q, v, e, l, pieza):
        """Una bala: la estela corre de p a q. Lo que se ve es un trazo que se alcanza a seguir."""
        w = s.t - t0
        D = largo(q - p)
        if w < 0.0 or D < 0.05 or w > D/v + 0.04:
            return
        z = minf(D, v*w + 0.25)
        s._q(pieza, p + uno(q - p)*z, lleva(Z, q - p), V(e, e, minf(l, maxf(0.15, z))))
    def _hilo(s, t0, p, q, e, dura, l):
        """El hilo de luz que queda donde pasó la bala: se adelgaza y se va."""
        u = (s.t - t0)/dura
        if u <= 0.0 or u >= 1.0:
            return
        M = lleva(Z, q - p)
        z = largo(q - p)
        s._q('Barra' + l, p, M, V(0.5*e*(1.0 - u), 0.5*e*(1.0 - u), z))
        s._q('Fulgor' + l, p, M, V(2.4*e*(1.0 - u), 2.4*e*(1.0 - u), z))
    def _vaina(s, t0, p, k0, pieza, e):
        """El cartucho vacío: salta para su derecha, rebota y rueda."""
        w = s.t - t0
        if w <= 0.0 or w > 1.5:
            return
        q = s._az(24, k0)
        y0 = s._piso(p) + 0.3*e
        h = maxf(0.1, p.y - y0)
        vy = q.randf_range(1.9, 2.6)
        T = (vy + sqrt(vy*vy + 19.6*h))/9.8
        d = V(-q.randf_range(0.9, 1.5), 0, q.randf_range(-0.5, 0.2))
        y = p.y + vy*w - 4.9*w*w if w < T else y0 + maxf(0.0, 1.5*(w - T) - 4.9*(w - T)*(w - T))
        x = p + d*(w if w < T else T + 0.45*(w - T))
        s._p(pieza, V(x.x, maxf(y0, y), x.z), ry(1.2 + 2.0*minf(w, T)) @ rx(-14.0*minf(w, T + 0.3)), e*suave((1.5 - w)/0.25))
    def _pega(s, t0, p, r, k0, n, l='F'):
        """Donde pega la bala: el destello, chispas, humo y hojas o pétalos."""
        w = s.t - t0
        if w <= 0.0 or w > 2.0:
            return
        u = w/0.24
        if u < 1.0:
            s._p('Dest' + l, p, ry(k0 + 2.0*u) @ rx(u + k0), r*nace(u, 0.12, 0.70))
            s._alumbra(p, l, 2.6*r*(1.0 - u))
        for i in range(s._n(6)):
            q = s._az(25, k0, i)
            T = q.randf_range(0.28, 0.55)
            if w < T:
                g = q.randf_range(0.0, TAU)
                s._p('Brillo' + l, p + dir_(g)*q.randf_range(1.6, 3.4)*sqrt(r)*w + Y*maxf(0.05 - p.y, q.randf_range(1.2, 3.2)*w - 4.9*w*w), ry(9.0*w + i) @ rx(5.0*w), 0.13*sqrt(r)*(1.0 - w*w/(T*T)))
        if n > 0:
            s._humito(t0, p, Y, 3, k0 + 40, 0.22*r, 0.40, 0.55)
            s._hojas(t0, p, n, k0 + 40, 0.20, 1.15*sqrt(r), 0.85, 0.95)
    def _volados(s, t0, p, n, k0, pieza, e, v0, v1, vy0, vy1, dura):
        """Cosas con peso que salen volando, rebotan una vez y se achican."""
        w = s.t - t0
        if w <= 0.0 or w > dura:
            return
        y0 = s._piso(p) + e*0.4
        for i in range(s._n(n)):
            q = s._az(15, k0, i)
            g = TAU*(i + q.randf())/n
            vy = q.randf_range(vy0, vy1)
            T = (vy + sqrt(vy*vy + 19.6*maxf(0.0, p.y - y0)))/9.8
            y = maxf(y0, p.y + vy*w - 4.9*w*w) if w < T else y0 + maxf(0.0, 0.35*vy*(w - T) - 4.9*(w - T)*(w - T))
            x = p + dir_(g)*q.randf_range(v0, v1)*(w if w < T else T + 0.4*(w - T))
            s._p(pieza, V(x.x, y, x.z), ry(g) @ rx(9.0*minf(w, T + 0.3)) @ rz(4.0*i), e*q.randf_range(0.6, 1.3)*suave((dura - w)/0.25))
    def _arco(s, r, ab, l, e, n):
        """Un arco en el suelo, de radio r y de ab radianes de ancho: hasta dónde llega el tiro."""
        for i in range(n):
            g = ab*((i + 0.5)/n - 0.5)
            p = sd(g)*r
            s._q('Teja' + l, p + Y*(s._piso(p) + 0.02), ry(g), V(r*ab/n, 1, e))
    def _brujula(s, x, M, e, l, ga, gr):
        """La brújula: el aro gira para un lado y la rosa para el otro."""
        s._p('Brujula' + l, x, M @ rz(ga), e)
        s._p('Rosa' + l, x, M @ rz(gr), e)
    def _sabueso(s, p, M, e, f, corre, boca, alza, oreja, pre):
        """Un sabueso que corre: f es en qué parte del galope va, y las orejas largas se le vuelan."""
        h = 0.10*abs(sin(TAU*f))*corre
        C = M @ rx(-0.12*sin(TAU*f)*corre - alza)
        x = p + M @ V(0, 0.76 + h, 0)*e
        s._p(pre + 'T', x, C, e)
        ca = x + C @ V(0, 0.24, 0.58)*e
        N = C @ rx(alza*0.6 + 0.10*sin(TAU*f + 0.6)*corre)
        s._p(pre + 'C', ca, N, e)
        s._p(pre + 'M', ca + N @ V(0, -0.075, 0.13)*e, N @ rx(0.10 + 0.75*boca), e)
        s._p(pre + 'O', ca + N @ V(0.165, 0.13, 0.01)*e, N @ rz(0.22 + 0.62*oreja + 0.30*sin(TAU*f)*corre) @ rx(0.75*oreja), 1.05*e)
        s._p(pre + 'O', ca + N @ V(-0.165, 0.13, 0.01)*e, N @ rz(-0.22 - 0.62*oreja - 0.30*sin(TAU*f + 0.5)*corre) @ rx(0.75*oreja), 1.05*e)
        s._p(pre + 'K', x + C @ V(0, 0.08, -0.54)*e, C @ rz(0.35*sin(TAU*f*2.0)) @ rx(-0.55*corre), e)
        for i in range(4):
            de = i < 2
            g = f + (0.0 if de else 0.45) + 0.12*(i % 2)
            b = sin(TAU*g)*0.95*corre
            o = x + C @ V(0.115 if i % 2 == 0 else -0.115, -0.10 if de else -0.06, 0.34 if de else -0.38)*e
            P = C @ rx(-b)
            s._p(pre + 'A', o, P, e)
            s._p(pre + 'B', o + P @ V(0, -0.34, 0)*e, P @ rx((0.9 if de else -0.7)*maxf(0.0, cos(TAU*g))*corre + (0.0 if de else 0.15)), e)
    def _cabezota(s, p, M, e, boca, oreja, pre):
        """Solo la cabeza, para morder."""
        s._p(pre + 'C', p, M @ rx(-0.45*boca), e)
        s._p(pre + 'M', p + M @ V(0, -0.075, 0.13)*e, M @ rx(0.05 + 0.60*boca), e)
        s._p(pre + 'O', p + M @ V(0.165, 0.13, 0.01)*e, M @ rz(0.22 + 0.75*oreja) @ rx(0.7*oreja), 1.05*e)
        s._p(pre + 'O', p + M @ V(-0.165, 0.13, 0.01)*e, M @ rz(-0.22 - 0.75*oreja) @ rx(0.7*oreja), 1.05*e)
    def _rumbo(s, p):
        """De la boca del arma al pecho del que eligió; si no eligió a nadie, derecho."""
        return uno(s.b - p) if largo(plano(s.b - p)) > 0.3 else Z

    # -------------------------------------------------------------------------- el ataque básico
    def _basico(s):
        """Escopeta: cinco perdigones. Pistolas: una bala cada una. Rifle: un trazo largo que no se alcanza a seguir. t corre desde que sale."""
        d = uno(s.b - s.a)
        D = largo(s.b - s.a)
        v = D/maxf(0.02, s.vuela)
        if s.forma == 0:
            s._son('tiro', 'bea_escopeta', s.a, -3.0)
            s._fogon(0.0, s.a, d, 0.80, s.k0)
            s._anillo(0.02, s.a, d, 0.08, 0.34, 0.15, 0.8, 0.5, 9)
            for i in range(5):
                q = s._az(1, i)
                r = V(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5)*0.55
                s._bala(0.0, s.a + r*0.1, s.b + r, v, 0.060, 0.55, 'Trazo')
            s._vaina(0.16, s.a - d*0.75, s.k0, 'Casquillo%d' % (s.k0 % 2), 0.15)
            s._pega(s.vuela, s.b, 0.62, s.k0, 4)
        elif s.forma == 1:
            s._son('tiro', 'bea_pistola', s.a, -4.0)
            s._fogon(0.0, s.a, d, 0.55, s.k0)
            s._bala(0.0, s.a, s.b, v, 0.065, 0.8, 'Trazo')
            s._vaina(0.02, s.a - d*0.35, s.k0, 'Vaina', 0.10)
            s._pega(s.vuela, s.b, 0.50, s.k0, 3)
        else:
            s._son('tiro', 'bea_rifle', s.a, -3.0)
            s._fogon(0.0, s.a, d, 0.70, s.k0)
            s._bala(0.0, s.a, s.b, v, 0.060, 2.2, 'TrazoB')
            s._hilo(0.02, s.a, s.a + d*minf(D, v*s.t), 0.030, 0.30, 'B')
            u = s.t/0.34
            if u < 1.0:
                s._p('AroB', s.a + d*0.5, lleva(Z, d), 0.06 + 0.34*rapido(u)*(1.0 - 0.3*u))
            s._vaina(0.20, s.a - d*1.0, s.k0, 'Vaina', 0.13)
            s._pega(s.vuela, s.b, 0.62, s.k0, 3, 'B')

    # -------------------------------------------------------------------------- la escopeta
    def _virote_certero(s):
        """Escopetazo: el cono se llena de perdigones y adelante va una ola de humo y hojas, con un anillo que rueda."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        A = float(s.mec.get('alcance', 4.5))
        ab = float(s.mec.get('angulo', 70.0))*PI/180.0
        s._son('tiro', 'bea_escopetazo', p, 1.0)
        s._fogon(t0, p, Z, 1.60, 1)
        s._anillo(t0 + 0.01, p, Z, 0.12, 0.72, 0.26, 2.2, 0.70, 12)
        for i in range(s._n(16)):
            q = s._az(2, i)
            g = ab*((i + 0.5)/16.0 - 0.5)*0.96
            fi = sd(g)*(A*q.randf_range(0.82, 1.0)) + Y*q.randf_range(0.35, 1.35)
            s._bala(t0 + 0.012*(i % 3), p, fi, 26.0, 0.075, 0.9, 'Trazo')
            u = (w - largo(fi - p)/26.0)/0.30
            if u > 0.0 and u < 1.0:
                s._p('BrilloF', fi, ry(4.0*w + i), 0.22*nace(u, 0.15, 0.7))
        u = w/0.30
        if u < 1.5:
            k = minf(1.0, rapido(u))
            s._arco(0.9 + (A - 0.9)*k, ab, 'F', 0.9*(1.0 - suave((u - 0.7)/0.8)), 9)
        if w < 0.9:
            for i in range(s._n(18)):
                q = s._az(3, i)
                g = ab*(q.randf() - 0.5)
                f = w/q.randf_range(0.45, 0.85)
                if f < 1.0:
                    x = sd(g)*(0.8 + (A - 1.0)*rapido(1.3*f)*q.randf_range(0.45, 1.0))
                    s._p('Humo%d' % (i % 3), x + Y*(s._piso(x) + 0.12 + (0.25 + 0.70*q.randf())*f), ry(i + 2.0*w) @ rx(-3.0*w), (0.14 + 0.34*q.randf())*suave(f/0.12)*suave((1.0 - f)/0.6))
        for i in range(3):
            s._hojas(t0 + 0.04 + 0.05*i, sd((i - 1)*ab*0.30)*(1.3 + 0.9*i) + Y*0.7, 7, i, 0.25, 1.3, 1.0, 1.15)
        s._vaina(t0 + 0.42, p - Z*0.8, 1, 'Casquillo0', 0.19)
        i = 0
        for go in s.golpes:
            s._pega(go[0] + 0.07, go[1] + Y*go[2]*0.55, 1.0, 3 + i, 5)
            i += 1
    def _rafaga(s):
        """Cuatro tiros seguidos al mismo lugar. El último pega más fuerte y le deja la huella."""
        n = int(s.mec.get('golpes', 4))
        for i in range(n):
            t0 = s.sale + float(s.mec.get('retraso', 0.15)) + i*float(s.mec.get('cada', 0.15))
            if s.t >= t0:
                p = s._boca(i, t0, False)
                x = s._el() + Y*s.alto*(0.42 + 0.09*i)
                d = uno(x - p)
                f = 1.0 + 0.45*(1.0 if i == n - 1 else 0.0)
                s._son('tiro%d' % i, 'bea_escopeta', p, -1.0 + 1.5*(f - 1.0), 1.0 + 0.05*i)
                s._fogon(t0, p, d, 0.85*f, i)
                s._anillo(t0 + 0.02, p, d, 0.08, 0.36, 0.14, 1.0, 0.42, 9)
                for j in range(4):
                    q = s._az(2, i, j)
                    r = V(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5)*0.45
                    s._bala(t0, p, x + r, 60.0, 0.060*f, 1.1, 'Trazo')
                s._hilo(t0, p, x, 0.030*f, 0.16, 'F')
                s._pega(t0 + largo(x - p)/60.0, x + dir_(2.4*i)*0.12, 0.75*f, 3 + i, 4 + int(4.0*(f - 1.0)))
                s._vaina(t0 + 0.05, p - d*0.75, i, 'Casquillo%d' % (i % 2), 0.15)
                u = (s.t - t0 - 0.05)/0.45
                if i == n - 1 and u > 0.0 and u < 1.0:
                    M = lleva(Z, -d)
                    s._p('AroF', x - d*0.3, M, 1.15*rapido(u)*(1.0 - 0.4*u))
    def _disparo_doble(s):
        """Doble cañón: los dos caños juntos. Dos anillos de humo que ruedan, y el golpe de aire que los tumba."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        A = float(s.mec.get('alcance', 4.0))
        ab = float(s.mec.get('angulo', 50.0))*PI/180.0
        s._son('tiro', 'bea_doble', p, 3.0)
        for i in range(2):
            l = 0.17*(1.0 if i == 0 else -1.0)
            d = sd(l*0.7)
            s._fogon(t0 + 0.02*i, p + X*l, d, 2.0, i)
            s._anillo(t0 + 0.01 + 0.04*i, p + X*l, d, 0.16, 0.85, 0.27, 3.1, 0.85, 14)
        u = w/0.42
        if u < 1.0:
            s._q('DomoF', V(0, s._piso(Z) + 0.02, 0.7) + Z*(A*0.55)*rapido(u), rx(1.15), V(1.5, 1.1, 1.5)*(0.35 + 0.95*rapido(u))*suave((1.0 - u)/0.5))
        u = w/0.26
        for i in range(2):
            k = rapido(u - 0.35*i)
            if u - 0.35*i > 0.0 and u < 2.0:
                s._arco(0.8 + (A - 0.8)*k, ab, 'F', (1.25 - 0.45*i)*(1.0 - suave((u - 0.8)/0.9)), 7)
        for i in range(s._n(18)):
            q = s._az(2, i)
            g = ab*((i + 0.5)/18.0 - 0.5)
            fi = sd(g)*(A*q.randf_range(0.85, 1.05)) + Y*q.randf_range(0.3, 1.5)
            s._bala(t0 + 0.02*(i % 2), p, fi, 28.0, 0.085, 1.0, 'Trazo')
        if w < 1.0:
            for i in range(s._n(26)):
                q = s._az(3, i)
                g = (ab + 0.3)*(q.randf() - 0.5)
                f = w/q.randf_range(0.45, 0.95)
                if f < 1.0:
                    x = sd(g)*(0.8 + (A - 0.9)*rapido(1.4*f)*sqrt(q.randf_range(0.2, 1.0)))
                    s._p('Humo%d' % (i % 3), x + Y*(s._piso(x) + 0.2 + 0.7*f*q.randf()), ry(i + 2.0*w) @ rx(-3.0*w), (0.15 + 0.36*q.randf())*suave(f/0.10)*suave((1.0 - f)/0.6))
        for i in range(4):
            s._hojas(t0 + 0.03 + 0.03*i, sd((i % 2 - 0.5)*ab*0.6)*(1.0 + 0.9*i) + Y*0.6, 8, i, 0.27, 1.6, 1.5, 1.35)
        s._vaina(t0 + 0.50, p - Z*0.8 - Y*0.2, 1, 'Casquillo0', 0.20)
        s._vaina(t0 + 0.54, p - Z*0.8 - Y*0.2, 2, 'Casquillo1', 0.20)
        i = 0
        for go in s.golpes:
            s._pega(go[0] + 0.06, go[1] + Y*go[2]*0.55, 1.35, 3 + i, 7)
            i += 1
    def _virote_perforante(s):
        """Bala perforante: una bala maciza de bronce que gira, atraviesa todo y va dejando brújulas en el aire."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        A = float(s.mec.get('alcance', 7.0))
        fin = V(0, minf(p.y, 1.05), A + 0.6)
        d = uno(fin - p)
        M = lleva(Z, d)
        D = largo(fin - p)
        v = 26.0
        z = minf(D, v*w)
        s._son('tiro', 'bea_perforante', p, 1.5)
        s._fogon(t0, p, d, 1.35, 1)
        s._anillo(t0 + 0.02, p, d, 0.10, 0.55, 0.20, 1.5, 0.55, 10)
        if w < D/v:
            s._p('Tapon', p + d*z, M @ rz(30.0*s.t), 0.42)
            s._q('Trazo', p + d*(z - 0.10), M, V(0.19, 0.19, minf(2.6, z + 0.2)))
            s._q('EspiralF', p + d*(z - 0.15), lleva(Y, -d) @ ry(26.0*s.t), V(0.24, minf(2.2, z + 0.1), 0.24))
            s._alumbra(p + d*z, 'F', 3.0)
        s._hilo(t0 + 0.03, p, p + d*z, 0.055, 0.55, 'F')
        n = int(D/1.05)
        for i in range(n):
            xi = 0.8 + 1.05*i
            u = (w - xi/v)/0.55
            if u > 0.0 and u < 1.0:
                e = (0.16 + 0.46*rapido(u))*(1.0 + 0.10*(i % 2))*suave((1.0 - u)/0.35)
                s._p('BrujulaB' if i % 2 == 0 else 'AroF', p + d*xi, M @ rz(2.0*u + i), e)
        for i in range(3):
            s._hojas(t0 + (1.5 + 1.9*i)/v, p + d*(1.5 + 1.9*i), 5, i, 0.22, 0.8, 0.5, 1.0)
        s._pega(t0 + D/v, fin, 1.0, 1, 6)
        i = 0
        for go in s.golpes:
            x = V(p.x + d.x*go[1].z, go[1].y + minf(1.05, go[2]*0.6), go[1].z)
            h = t0 + maxf(0.0, go[1].z - p.z)/v
            s._pega(h, x, 1.05, 3 + i, 5)
            u = (s.t - h)/0.32
            if u > 0.0 and u < 1.0:
                s._q('Fogon', x + d*0.25, M, V(0.8, 0.8, 1.3)*nace(u, 0.12, 0.7))
            i += 1
    def _disparo_de_caceria(s):
        """Aliento de dragón: del caño sale un sabueso de fuego que corre hasta el fondo, y detrás de él arde todo el cono."""
        t0 = s.sale + float(s.mec.get('retraso', 0.3))
        w = s.t - t0
        p = s._boca(0, t0 if s.t >= t0 else s.t, False)
        A = float(s.mec.get('alcance', 6.0))
        ab = float(s.mec.get('angulo', 80.0))*PI/180.0
        if w < 0.0:
            u = 1.0 + w/0.3
            p = s._boca(9, s.t, False)
            s._son('junta', 'bea_aliento_carga', p, -2.0)
            for i in range(s._n(9)):
                q = s._az(4, i)
                f = frac(2.4*s.t + q.randf())
                ra = uno(V(q.randf() - 0.5, q.randf() - 0.5, q.randf()*0.8))
                s._p('BrilloF', p + ra*0.8*(1.0 - f), ry(6.0*s.t + i), 0.10*nace(f, 0.3, 0.3)*u)
            s._p('DestF', p, rz(5.0*s.t), 0.34*u)
            s._alumbra(p, 'F', 2.0*u)
            return
        s._son('tiro', 'bea_aliento', p, 3.0)
        s._fogon(t0, p, Z, 2.3, 1)
        T = 0.62
        u = w/T
        z = 0.7 + (A - 1.1)*minf(1.0, u*(1.25 - 0.25*u))
        e = suave(w/0.10)*(1.0 - suave((w - T)/0.22))
        if e > 0.01:
            x = V(p.x*(1.0 - minf(1.0, 2.0*u)), s._piso(Z*z) + maxf(0.0, 0.50*(1.0 - 2.2*u)) + 0.34*sin(PI*clampf((u - 0.72)/0.28, 0.0, 1.0)), z)
            s._sabueso(x, ry(0.0), 1.28*e, 2.6*w, 1.0, 0.55 + 0.45*sin(20.0*w), 0.10*sin(TAU*2.6*w) + 0.30*suave((u - 0.72)/0.15), 1.0, 'Can')
            s._alumbra(x + Y*0.9, 'F', 5.0*e)
            for i in range(s._n(10)):
                q = s._az(5, i)
                f = frac(3.0*w + q.randf())
                s._p('Llama%d' % (i % 2), x + V((q.randf() - 0.5)*0.7, 0.35 + 0.8*q.randf(), -0.3 - 1.7*f), rx(-0.9) @ ry(i), 0.55*(1.0 - f)*suave(f/0.1)*e)
        n = 0
        for j in range(7):
            r = A*(0.16 + 0.135*j)
            m = 2 + j
            for i in range(m):
                q = s._az(6, j, i)
                g = ab*((i + 0.5)/m - 0.5)*0.95 + 0.12*(q.randf() - 0.5)
                h = w - T*(r/A)*0.92 - 0.05*q.randf()
                fi = 1.35 + 0.70*q.randf()
                if h > 0.0 and h < fi and (s.calidad > 0 or n % 2 == 0):
                    k = crece(h, 0.14)*suave((fi - h)/0.55)*q.randf_range(0.75, 1.35)*(0.80 + 0.35*r/A)
                    y = sd(g)*r
                    y = y + Y*s._piso(y)
                    s._q('Llama%d' % (n % 2), y, ry(TAU*q.randf() + 0.5*sin(6.0*s.t + n)) @ rz(0.16*sin(8.0*s.t + 2.0*n)), V(0.80, 1.10 + 0.18*sin(15.0*s.t + 1.7*n), 0.80)*k)
                n += 1
        for i in range(5):
            r = A*(0.30 if i < 2 else 0.74)
            g = (i - 0.5)*ab*0.42 if i < 2 else (i - 3)*ab*0.31
            h = w - T*r/A
            if h > 0.0 and h < 2.3:
                y = sd(g)*r
                s._p('Quemado', y + Y*(s._piso(y) + 0.004*i), ry(1.7*i), (1.05 if i < 2 else 1.55)*suave(h/0.25)*suave((2.3 - h)/0.5))
        if w > T and w < 1.9:
            s._alumbra(V(0, 0.8, A*0.6), 'F', 2.2*(1.0 - (w - T)/1.3))
        if u < 1.5:
            s._arco(minf(A, z + 0.3), ab, 'F', 1.0*(1.0 - suave((u - 1.0)/0.4)), 11)
        for i in range(s._n(18)):
            q = s._az(7, i)
            T2 = q.randf_range(0.8, 1.6)
            f = frac(w/T2 + q.randf())
            y = sd(ab*(q.randf() - 0.5))*A*sqrt(q.randf())
            if w > T*y.z/A and w < 1.9:
                s._p('BrilloF', y + Y*(0.3 + 1.7*f), ry(5.0*s.t + i), 0.09*nace(f, 0.2, 0.5)*suave((1.9 - w)/0.4))
        s._humito(t0 + 1.1, V(0, 0.9, A*0.5), Z, 9, 9, 0.34, 2.2, 1.3)
        s._vaina(t0 + 0.85, p - Z*0.8, 1, 'Casquillo0', 0.19)
        i = 0
        for go in s.golpes:
            s._pega(go[0] + T*0.92*minf(1.0, largo(plano(go[1]))/A), go[1] + Y*go[2]*0.5, 1.2, 3 + i, 3)
            i += 1

    # -------------------------------------------------------------------------- las pistolas
    def _agarra(s, t0, p, r, h, dura):
        """Lo que le crece alrededor de los pies y lo sujeta: raíces de roble en él, zarzas con rosas en ella."""
        w = s.t - t0
        if w <= 0.0 or w > dura + 0.35:
            return
        for i in range(5):
            g = TAU*i/5.0 + 0.35
            u = w - 0.035*i
            k = crece(u, 0.20)*suave((dura + 0.30 - u)/0.30)
            x = p + dir_(g)*r
            if k > 0.01:
                s._q('Raiz%d' % (i % 3), V(x.x, s._piso(x) - 0.25*(1.0 - minf(1.0, k)), x.z), ry(-PI/2.0 - g + 0.10*sin(3.0*s.t + i)) @ rx(0.35*(1.0 - minf(1.0, k))), V(r*1.45, h*q_(i), r*1.45)*k)
        u = w/0.5
        if u < 1.0:
            s._q('OndaB', p + Y*(s._piso(p) + 0.02), ry(0.3), V(1, 0.9, 1)*(r + 0.9*rapido(u))*suave((1.0 - u)/0.4))
    def _cepo(s):
        """Tiro a la rodilla: la bala va bajita, y donde pega brota lo que lo agarra de los pies."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        x = s._el() + Y*minf(0.38, s.alto*0.28)
        d = uno(x - p)
        v = largo(x - p)/maxf(0.05, s.vuela)
        s._son('tiro', 'bea_pistola', p, 0.0, 0.92)
        s._fogon(t0, p, d, 0.75, 1)
        s._anillo(t0 + 0.02, p, d, 0.06, 0.28, 0.11, 0.7, 0.4, 8)
        s._bala(t0, p, x, v, 0.085, 1.0, 'TrazoB')
        z = minf(s.vuela, w)*v
        s._hilo(t0 + 0.05, p, p + d*z, 0.030, 0.45, 'B')
        for i in range(s._n(6)):
            h = largo(x - p)*(i + 0.7)/6.0
            u = (w - h/v)/0.6
            if u > 0.0 and u < 1.0:
                y = p + d*h
                s._p('Huella', V(y.x + 0.12*(1.0 if i % 2 == 0 else -1.0), s._piso(y) + 0.02, y.z), ry(atan2(d.x, d.z)), 0.15*nace(u, 0.15, 0.5))
        s._vaina(t0 + 0.02, p - d*0.35, 1, 'Vaina', 0.11)
        i = 0
        for go in s.golpes:
            s._son('brota', 'bea_raices', go[1], 1.0)
            s._pega(go[0], go[1] + Y*0.38, 0.85, 3 + i, 7, 'B')
            s._agarra(go[0], go[1], 0.62, 0.85, 1.5)
            i += 1
    def _red(s):
        """Lluvia de plomo: tira para arriba, una y otra pistola, y cae plomo en todo el lugar, salva por salva."""
        n = int(s.mec.get('golpes', 5))
        ca = float(s.mec.get('cada', 0.2))
        re = s.sale + float(s.mec.get('retraso', 0.2))
        pi = V(s.c.x, s._piso(s.c), s.c.z)
        fin = re + n*ca + 0.15
        e = entre(s.t, s.sale, fin, 0.15, 0.35)
        if e > 0.01:
            s._q('OndaF', pi + Y*0.02, ry(0.8*s.t), V(1, 0.9, 1)*s.R*(0.90 + 0.10*e))
            for i in range(8):
                g = TAU*i/8.0 + 0.5*s.t
                x = pi + dir_(g)*s.R
                s._q('TejaF', V(x.x, s._piso(x) + 0.02, x.z), ry(PI/2.0 - g + PI), V(0.55, 1, 0.42)*e)
        for i in range(n):
            t0 = re + i*ca
            if s.t >= t0:
                p = s._boca(i, t0, i % 2 == 1)
                d = uno(V(0.06*(1.0 if i % 2 == 0 else -1.0), 0.80, 0.62))
                s._son('tiro%d' % i, 'bea_pistola', p, -1.0, 1.0 + 0.04*(i % 2))
                s._fogon(t0, p, d, 0.80, i)
                s._bala(t0, p, p + d*6.0, 42.0, 0.075, 1.6, 'Trazo')
                s._vaina(t0 + 0.02, p - d*0.35, i, 'Vaina', 0.11)
            for j in range(s._n(11)):
                q = s._az(2, i, j)
                x = pi + dir_(TAU*(j + q.randf())/11.0 + 1.3*i)*s.R*0.94*sqrt(q.randf_range(0.05, 1.0))
                x = V(x.x, s._piso(x) + 0.05, x.z)
                h = t0 + 0.10*(q.randf() - 0.4)
                a = x + V(-0.9, 7.0, -1.9)
                s._bala(h - 0.17, a, x, 44.0, 0.065, 1.5, 'Trazo')
                u = (s.t - h)/0.38
                if u > 0.0 and u < 1.0:
                    s._p('BrilloF', x + Y*0.15*rapido(u), ry(j), 0.24*nace(u, 0.12, 0.8))
                    if j % 2 == 0:
                        s._p('Humo%d' % (1 + j % 2), x + Y*(0.10 + 0.45*u), ry(3.0*u + j), 0.24*nace(u, 0.2, 0.7))
                if j % 4 == 0:
                    s._hojas(h, x + Y*0.1, 2, 10*i + j, 0.20, 0.55, 0.75, 0.9)
            if s.t >= t0:
                s._son('cae%d' % i, 'bea_lluvia', pi, 0.0, 1.0 + 0.05*(i % 3))
        i = 0
        for go in s.golpes:
            s._pega(go[0], go[1] + Y*go[2]*0.6, 0.60, 3 + i, 2)
            i += 1
    def _boleadora(s):
        """Doble Eagle: seis tiros, una mano y la otra. Cada uno le prende una punta a la brújula del blanco; con el sexto se cierra."""
        n = int(s.mec.get('golpes', 6))
        ca = float(s.mec.get('cada', 0.12))
        x = s._el() + Y*s.alto*0.58
        M = lleva(Z, uno(plano(-x)*1.0 + Y*0.25))
        r = 0.55 + 0.28*s.alto
        for i in range(n):
            t0 = s.sale + i*ca
            if s.t >= t0:
                p = s._boca(i, t0, i % 2 == 1)
                g = TAU*i/n + PI/2.0
                y = x + M @ V(cos(g), sin(g), 0)*r*0.36
                d = uno(y - p)
                h = t0 + largo(y - p)/55.0
                s._son('tiro%d' % i, 'bea_eagle', p, 0.0, 1.0 + 0.03*i)
                s._fogon(t0, p, d, 1.0, i)
                s._bala(t0, p, y, 55.0, 0.085, 1.3, 'Trazo')
                s._hilo(t0, p, y, 0.030, 0.18, 'F')
                s._vaina(t0 + 0.02, p - d*0.35, i, 'Vaina', 0.11)
                s._pega(h, y, 0.66, 3 + i, 2)
                u = (s.t - h)/0.12
                k = suave(u)*(1.0 - suave((s.t - s.sale - n*ca - 0.32)/0.22))
                if k > 0.01:
                    s._p('Estrellita', x + M @ V(cos(g), sin(g), 0)*r + M @ Z*0.25, M @ rz(g), 0.26*k*(1.0 + 0.8*maxf(0.0, 1.0 - 0.5*u)))
        w = s.t - s.sale
        k = crece(w, 0.20)*(1.0 - suave((w - n*ca - 0.32)/0.22))
        f = w - n*ca - 0.05
        if k > 0.01:
            s._brujula(x + M @ Z*0.25, M, r*k*(1.0 - 0.35*suave(f/0.12) + 0.5*suave((f - 0.12)/0.15)), 'B', 1.5*w, -2.2*w)
        if f > 0.10:
            s._son('cierra', 'bea_brujula', x, 0.0)
            s._pega(s.sale + n*ca + 0.15, x, 1.25, 20, 8, 'B')
    def _trampa_de_humo(s):
        """Bala cegadora: la rosa de los vientos hecha luz. Todo se pone blanco un instante y quedan estrellas dando vueltas en los ojos."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        x = s._el() + Y*s.alto*0.78
        d = uno(x - p)
        s._son('tiro', 'bea_pistola', p, 0.0, 1.10)
        s._fogon(t0, p, d, 0.75, 1)
        s._vaina(t0 + 0.02, p - d*0.35, 1, 'Vaina', 0.11)
        if w < s.vuela:
            y = lv(p, x, w/s.vuela) + Y*0.25*sin(PI*w/s.vuela)
            s._p('Estrella', y, ry(s._cam(y)) @ rz(14.0*s.t), 0.34 + 0.06*sin(40.0*s.t))
            s._q('TrazoE', y, lleva(Z, d), V(0.10, 0.10, minf(1.6, 0.2 + 12.0*w)))
            s._alumbra(y, 'E', 3.0)
        for i in range(s._n(12)):
            q = s._az(2, i)
            h = s.vuela*(i + 0.5)/12.0
            u = (w - h)/0.45
            if u > 0.0 and u < 1.0:
                s._p('BrilloE', lv(p, x, h/s.vuela) + Y*(0.25*sin(PI*h/s.vuela) - 0.35*u) + dir_(TAU*q.randf())*0.15*u, ry(6.0*u + i), 0.11*nace(u, 0.15, 0.6))
        i = 0
        for go in s.golpes:
            y = go[1] + Y*go[2]*0.80
            f = s.t - go[0]
            s._son('ciega', 'bea_destello', y, 3.0)
            u = f/0.55
            if u < 1.0:
                c = s._cam(y)
                k = rapido(2.2*u)*suave((1.0 - u)/0.45)
                s._p('Estrella', y, ry(c) @ rz(0.9*u), 2.3*k)
                s._p('Estrella', y, ry(c) @ rz(PI/8.0 - 0.7*u), 1.4*k)
                s._p('BordeE', y, I, 0.4 + 1.9*rapido(u)*suave((1.0 - u)/0.25))
                s._alumbra(y, 'E', 7.0*(1.0 - u))
                for j in range(2):
                    s._p('AroE', y, ry(c) @ rx(0.5*j), (0.4 + (1.5 + 0.6*j)*rapido(u))*suave((1.0 - u)/0.3))
            s._pega(go[0], y, 1.3, 3 + i, 4, 'E')
            k = suave((f - 0.25)/0.2)*suave((2.1 - f)/0.3)
            if k > 0.01:
                for j in range(5):
                    a = TAU*j/5.0 + 3.6*f
                    s._p('Estrellita', go[1] + Y*(go[2] + 0.16 + 0.05*sin(6.0*f + j)) + dir_(a)*0.42, ry(s._cam(y)) @ rz(2.0*f + j), 0.13*k)
            i += 1
    def _campo_minado(s):
        """Danza de plomo: gira con los brazos abiertos y las hojas giran con él. Ocho vueltas de balas hacia todos lados."""
        n = int(s.mec.get('golpes', 8))
        ca = float(s.mec.get('cada', 0.25))
        R = float(s.mec.get('radio', 5.0))
        w = s.t - s.sale
        T = n*ca
        o = s._yo()
        pi = V(o.x, s._piso(o), o.z)
        e = entre(w, 0.0, T, 0.25, 0.45)
        if e > 0.01:
            s._son('viento', 'bea_danza', pi, 0.0)
            s._q('OndaF', pi + Y*0.02, ry(-1.2*s.t), V(1, 0.9, 1)*R*(0.35 + 0.65*rapido(w/0.5)))
            s._q('EspiralB', pi, ry(9.0*s.t), V(1.15, 2.3, 1.15)*e)
            s._q('EspiralF', pi + Y*0.15, ry(7.0*s.t + 2.0), V(1.7, 1.7, 1.7)*e)
        for i in range(n):
            t0 = s.sale + i*ca
            if s.t >= t0:
                for j in range(2):
                    p = s._boca(2*i + j, t0, j == 1)
                    d = uno(plano(p - o))
                    s._son('tiro%d' % i, 'bea_eagle', p, -2.0, 1.0 + 0.03*(i % 3))
                    s._fogon(t0, p, d, 0.95, 2*i + j)
                    s._vaina(t0 + 0.02, p - d*0.35, 2*i + j, 'Vaina', 0.11)
                    for m in range(3):
                        g = atan2(d.x, d.z) + 0.34*(m - 1)
                        qi = pi + sd(g)*R
                        fi = V(qi.x, s._piso(qi) + 0.55, qi.z)
                        s._bala(t0 + 0.015*abs(m - 1.0), p, fi, 30.0, 0.080, 1.3, 'Trazo')
                        u = (s.t - t0 - R/30.0)/0.35
                        if u > 0.0 and u < 1.0:
                            s._p('BrilloF', fi, ry(m + 4.0*u), 0.28*nace(u, 0.12, 0.8))
                            s._p('Humo%d' % (1 + m % 2), fi + Y*0.3*u, ry(3.0*u), 0.26*nace(u, 0.2, 0.7))
        k = suave(w/0.35)*suave((T + 0.9 - w)/0.5)
        if k > 0.01:
            for i in range(s._n(64)):
                q = s._az(2, i)
                f = q.randf()
                h = frac(f + 0.30*w*q.randf_range(0.6, 1.2))
                r = lerpf(0.7, R*0.80, q.randf())*(0.75 + 0.35*h) + 1.2*suave((w - T)/0.9)
                g = TAU*q.randf() + 7.5*w/(0.55 + 0.45*r)
                x = pi + dir_(g)*r
                s._p('Hoja%d' % (i % 6), V(x.x, pi.y + 0.08 + 2.4*h*(1.0 - 0.10*r), x.z), ry(-g) @ rx(5.0*w + i) @ rz(3.0*w), 0.36*q.randf_range(0.75, 1.3)*k*nace(h, 0.10, 0.25))
        i = 0
        for go in s.golpes:
            s._pega(go[0] + 0.08, go[1] + Y*go[2]*0.6, 0.62, 3 + i, 2)
            i += 1

    # -------------------------------------------------------------------------- el rifle
    def _marca(s, x, e, w, l):
        """La brújula roja sobre el blanco: da la vuelta y se para con un clic."""
        M = ry(s._cam(x))
        f = suave(w/0.45)
        s._brujula(x, M, e, l, (1.0 - f)*5.0, 2.0*(1.0 - f) + 0.16*sin(2.2*w)*f)
    def _marcar_presa(s):
        """Mira telescópica: el láser lo encuentra, y la brújula se le cierra encima."""
        t0 = s.sale
        w = s.t - t0
        x = s._el() + Y*s.alto*0.62
        e = entre(w, 0.0, 0.46, 0.06, 0.14)
        s._son('mira', 'bea_mira', s._mira(), 0.0)
        if e > 0.01:
            p = s._mira()
            f = suave(w/0.22)
            y = x + X*0.9*(1.0 - f)*cos(9.0*w) + Y*0.5*(1.0 - f)*sin(12.0*w)
            d = y - p
            M = lleva(Z, d)
            l = largo(d)
            k = 0.85 + 0.15*sin(60.0*s.t)
            s._q('BarraR', p, M, V(0.016*e, 0.016*e, l))
            s._q('FulgorR', p, M, V(0.060*e*k, 0.060*e*k, l))
            s._p('BrilloR', p, rz(4.0*s.t), 0.16*e*k)
            s._p('DestR', y, rz(3.0*s.t), 0.22*e*k)
            s._alumbra(y, 'R', 1.6*e)
        f = w - 0.18
        if f > 0.0 and f < 1.15:
            k = suave(f/0.12)*(1.0 - suave((f - 0.95)/0.20))
            r = (0.42 + 0.26*s.alto)*lerpf(2.6, 1.0, rapido(f/0.42))*(1.0 + 0.14*nace((f - 0.42)/0.25, 0.3, 0.6))
            M = ry(s._cam(x))
            s._marca(x + M @ Z*0.45, r*k, f, 'R')
            if f > 0.42:
                s._son('clic', 'bea_clic', x, 0.0)
                u = (f - 0.42)/0.35
                if u < 1.0:
                    s._p('AroR', x + M @ Z*0.45, M, r*(1.0 + 0.9*rapido(u))*suave((1.0 - u)/0.4))
                    s._q('OndaR', s._el() + Y*(s._piso(s._el()) + 0.02), I, V(1, 0.9, 1)*(0.4 + 0.8*rapido(u))*suave((1.0 - u)/0.4))
    def _aullido_de_caceria(s):
        """Tiro de supresión: casi no suena ni brilla. Un trazo blanco derechito, y el que lo recibe queda viendo estrellas."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        x = s._el() + Y*s.alto*0.85
        d = uno(x - p)
        D = largo(x - p)
        M = lleva(Z, d)
        s._son('tiro', 'bea_supresion', p, 0.0)
        s._humito(t0, p, d, 4, 1, 0.15, 0.7, 0.5)
        u = w/0.10
        if u < 1.0:
            s._p('BrilloE', p, M, 0.42*(1.0 - u))
        s._bala(t0, p, x, 70.0, 0.075, 3.0, 'TrazoE')
        z = minf(D, 70.0*w)
        s._hilo(t0 + 0.02, p, p + d*z, 0.036, 0.50, 'E')
        n = int(D/1.4)
        for i in range(n):
            h = 0.7 + 1.4*i
            u = (w - h/70.0 - 0.02)/0.42
            if u > 0.0 and u < 1.0:
                s._p('AroE', p + d*h, M, (0.07 + 0.20*rapido(u))*suave((1.0 - u)/0.5))
        i = 0
        for go in s.golpes:
            y = go[1] + Y*go[2]*0.88
            f = s.t - go[0] - D/70.0
            if f > 0.0:
                s._son('campana', 'bea_campana', y, 1.0)
            s._pega(go[0] + D/70.0, y, 1.0, 3 + i, 4, 'E')
            for j in range(3):
                u = (f - 0.10*j)/0.45
                if u > 0.0 and u < 1.0:
                    s._p('AroE', y, rx(PI/2.0), (0.25 + 1.0*rapido(u))*suave((1.0 - u)/0.4))
            k = suave(f/0.15)*suave((1.10 - f)/0.2)
            if k > 0.01:
                for j in range(6):
                    a = TAU*j/6.0 + 5.0*f
                    s._p('Estrellita', go[1] + Y*(go[2] + 0.18 + 0.06*sin(7.0*f + 2.0*j)) + dir_(a)*0.46, ry(s._cam(y)) @ rz(2.5*f + j), 0.16*k)
            i += 1
    def _mordisco(s):
        """Culatazo: la madera pasa de lado a lado como una media luna, y saltan astillas."""
        t0 = s.sale - 0.07
        w = s.t - t0
        s._son('zumba', 'bea_culatazo', V(0, 1.0, 0.8), 1.0)
        u = w/0.34
        y = minf(1.25, 0.25 + s.alto*0.6)
        if u > 0.0 and u < 1.0:
            g = lerpf(-1.9, 0.9, rapido(1.6*u))
            k = suave(u/0.12)*suave((1.0 - u)/0.45)
            s._q('Tajo', V(0, y, 0.15), ry(g) @ rz(0.22), V(1.45, 1.5*k, 1.45)*(0.75 + 0.25*rapido(3.0*u)))
            for i in range(s._n(8)):
                f = u - 0.05*i
                if f > 0.0:
                    a = lerpf(-1.9, 0.9, rapido(1.6*f)) + 0.9
                    s._p('BrilloF', V(0, y + 0.05*i*sin(3.0*i), 0.15) + sd(a)*1.42, ry(5.0*w + i), 0.14*k)
        i = 0
        for go in s.golpes:
            x = go[1] + Y*minf(y, go[2]*0.75) - uno(plano(go[1]))*0.25
            s._son('pega', 'bea_madera', x, 2.0)
            s._pega(go[0], x, 1.25, 3 + i, 7)
            s._volados(go[0], x, 9, 5 + i, 'Astilla', 0.20, 1.0, 2.8, 1.2, 3.4, 0.8)
            u = (s.t - go[0])/0.40
            if u > 0.0 and u < 1.0:
                s._p('AroF', x, lleva(Z, uno(plano(x))), (0.3 + 1.0*rapido(u))*suave((1.0 - u)/0.4))
            i += 1
    def _persecucion_salvaje(s):
        """Bala de alto calibre: un tiro que se lleva el aire por delante. Anillos de choque a todo lo largo, el suelo que se levanta a los dos lados y las hojas detrás."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        A = float(s.mec.get('alcance', 15.0))
        fin = V(0, minf(1.10, p.y), A)
        d = uno(fin - p)
        M = lleva(Z, d)
        D = largo(fin - p)
        v = 62.0
        z = minf(D, v*w)
        s._son('tiro', 'bea_calibre', p, 4.0)
        s._fogon(t0, p, d, 2.6, 1)
        for i in range(2):
            s._anillo(t0 + 0.01 + 0.05*i, p, d, 0.16, 1.05 - 0.3*i, 0.34, 1.0 + 1.4*i, 0.9, 13)
        u = w/0.40
        if u < 1.0:
            s._p('BordeF', p + d*0.3, I, (0.3 + 1.9*rapido(u))*suave((1.0 - u)/0.4))
            s._q('OndaF', V(0, s._piso(O) + 0.02, 0), I, V(1, 1, 1)*(0.5 + 2.1*rapido(u))*suave((1.0 - u)/0.35))
        if w < D/v + 0.03:
            s._p('Tapon', p + d*z, M @ rz(40.0*s.t), 0.60)
            s._q('Trazo', p + d*(z - 0.15), M, V(0.30, 0.30, minf(5.0, z + 0.3)))
            s._alumbra(p + d*z, 'F', 5.0)
        s._hilo(t0 + 0.02, p, p + d*z, 0.11, 0.60, 'F')
        n = int(D/1.5)
        for i in range(n):
            h = 1.0 + 1.5*i
            f = w - h/v
            u = f/0.60
            if u > 0.0 and u < 1.0:
                s._p('AroF' if i % 2 == 0 else 'AroB', p + d*h, M @ rz(1.5*u + i), (0.18 + (0.95 - 0.25*(i % 2))*rapido(u))*suave((1.0 - u)/0.45))
            for j in range(2):
                l = 1.0 if j == 0 else -1.0
                x = V(p.x*(1.0 - h/D) + l*(0.35 + 0.85*rapido(f/0.7)), 0, p.z + h)
                u = f/(0.75 + 0.15*(i % 3))
                if u > 0.0 and u < 1.0:
                    s._p('Humo%d' % ((i + j) % 3), x + Y*(s._piso(x) + 0.15 + 0.5*u), ry(i + 2.0*u) @ rz(-3.0*l*u), (0.34 + 0.08*(i % 3))*suave(u/0.10)*suave((1.0 - u)/0.65))
            if i % 2 == 0:
                s._hojas(t0 + h/v + 0.02, p + d*h - Y*0.5, 4, i, 0.25, 1.0, 1.3, 1.3)
        s._pega(t0 + D/v, fin, 1.3, 1, 5)
        s._vaina(t0 + 0.62, p - d*1.0, 1, 'Vaina', 0.20)
        i = 0
        for go in s.golpes:
            x = V(go[1].x*0.5, go[1].y + minf(1.1, go[2]*0.6), go[1].z)
            h = t0 + maxf(0.0, go[1].z - p.z)/v
            s._pega(h, x, 1.5, 3 + i, 7)
            i += 1
    def _carga_jauria(s):
        """Lo que se junta mientras apunta: el láser fijo en la cabeza, las brújulas que se van cerrando y las estrellas que bajan al caño."""
        u = clampf(s.t/(s.sale - 0.2), 0.0, 1.0)
        p = s._mira()
        x = s._el() + Y*s.alto*0.88
        d = uno(x - p)
        M = lleva(Z, d)
        s._son('apunta', 'bea_apunta', p, -1.0)
        l = largo(x - p)
        k = suave(s.t/0.12)*(0.80 + 0.20*sin(50.0*s.t))
        s._q('BarraR', p, M, V(0.014*k, 0.014*k, l))
        s._q('FulgorR', p, M, V(0.055*k, 0.055*k, l))
        for i in range(3):
            f = suave((u - 0.10 - 0.16*i)/0.50)
            e = suave((u - 0.05 - 0.16*i)/0.20)
            if e > 0.01:
                s._p('AroE' if i % 2 == 0 else 'BrujulaE', p + d*(0.35 + 0.55*i), M @ rz((2.0 - i)*3.0*s.t), lerpf(1.1, 0.26 + 0.07*i, f)*e)
        N = ry(s._cam(x))
        r = lerpf(1.5, 0.34 + 0.10*s.alto, rapido(u))*suave(u/0.15)
        s._brujula(x + N @ Z*0.4, N, r, 'R', 3.0*(1.0 - u)*(1.0 - u)*4.0, -2.0*(1.0 - u))
        for i in range(s._n(16)):
            q = s._az(2, i)
            f = frac(1.5*s.t + q.randf())
            g = TAU*q.randf() + 2.0*f
            y = p + M @ V(cos(g), sin(g), 0.4)*1.4*(1.0 - f)
            s._p('Estrellita' if i % 4 == 0 else 'BrilloE', y, M @ rz(4.0*s.t + i), (0.10 if i % 4 == 0 else 0.08)*nace(f, 0.25, 0.25)*u)
        s._p('DestE', p + d*0.1, rz(4.0*s.t), 0.40*u)
        s._alumbra(p, 'E', 2.5*u)
    def _jauria(s):
        """Tiro a la cabeza: por donde va la bala corre el sabueso de estrellas, y el que muerde es él."""
        t0 = s.sale
        w = s.t - t0
        p = s._boca(0, t0, False)
        x = s._el() + Y*s.alto*0.88
        d = uno(x - p)
        D = largo(x - p)
        M = lleva(Z, d)
        s._son('tiro', 'bea_cabeza', p, 4.0)
        s._fogon(t0, p, d, 1.5, 1)
        u = w/0.45
        if u < 1.0:
            s._p('Estrella', p + d*0.25, M @ rz(1.2*u), 1.5*nace(u, 0.10, 0.75))
            s._p('BordeE', p + d*0.2, I, (0.3 + 1.3*rapido(u))*suave((1.0 - u)/0.4))
        s._bala(t0, p, x, 80.0, 0.11, 4.5, 'TrazoE')
        s._hilo(t0 + 0.01, p, p + d*minf(D, 80.0*w), 0.060, 0.75, 'E')
        T = 0.18 + D/26.0
        f = clampf((w - 0.04)/T, 0.0, 1.0)
        z = D*f - 0.9*suave(f/0.2)
        e = suave(w/0.10)*(1.0 - suave((w - T - 0.02)/0.10))
        C = lleva(Z, uno(plano(d) + Y*d.y))
        if e > 0.01:
            y = p + d*maxf(0.0, z) - Y*0.95*(1.0 - 0.35*suave((f - 0.8)/0.2))
            s._sabueso(y, C, 1.18*e, D*f/2.1, 1.0, suave((f - 0.55)/0.3), -0.10 + 0.25*suave((f - 0.8)/0.2), 1.0, 'Est')
            s._alumbra(y + Y*0.8, 'E', 4.0*e)
        n = int(D/0.8)
        for i in range(n):
            q = s._az(3, i)
            h = 0.5 + 0.8*i
            u = (w - 0.04 - T*h/D)/0.9
            if u > 0.0 and u < 1.0:
                g = TAU*q.randf()
                s._p('Estrellita' if i % 2 == 0 else 'BrilloE', p + d*h + V(cos(g)*d.z, sin(g), -cos(g)*d.x)*(0.15 + 0.35*u) - Y*0.25*u, M @ rz(3.0*u + i), (0.15 if i % 2 == 0 else 0.12)*nace(u, 0.12, 0.6))
        m = t0 + 0.04 + T
        h = s.t - m + 0.12
        if h > 0.0 and h < 0.62:
            k = suave(h/0.10)*suave((0.62 - h)/0.22)
            bo = 1.0 - suave((h - 0.10)/0.05)
            s._cabezota(x - d*(0.95 - 0.55*suave((h - 0.06)/0.08)) - Y*0.10 + Y*0.05*sin(60.0*h)*(1.0 - bo), C, 2.5*k, bo, 0.9, 'Est')
        if w > 0.10:
            s._son('ladra', 'bea_ladrido', p, 1.0)
        if s.t > m:
            s._son('muerde', 'bea_mordida', x, 3.0)
        s._pega(m, x, 1.7, 2, 8, 'E')
        u = (s.t - m)/0.60
        if u > 0.0 and u < 1.0:
            s._p('Estrella', x, ry(s._cam(x)) @ rz(0.8*u), 2.1*nace(u, 0.10, 0.75))
            s._p('AroE', x, ry(s._cam(x)), (0.3 + 1.9*rapido(u))*suave((1.0 - u)/0.35))
            s._q('OndaE', s._el() + Y*(s._piso(s._el()) + 0.02), I, V(1, 1, 1)*(0.4 + 1.9*rapido(u))*suave((1.0 - u)/0.35))
            s._alumbra(x, 'E', 7.0*(1.0 - u))
        s._volados(m, x, 9, 7, 'Estrellita', 0.17, 0.8, 2.6, 1.8, 4.2, 1.1)
        s._vaina(t0 + 0.55, p - d*1.0, 1, 'Vaina', 0.16)
def q_(i):
    return 1.0 - 0.16*float(i % 3)
