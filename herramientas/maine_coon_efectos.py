"""Las piezas sueltas de las habilidades del Maine Coon: arte3d/vivos/gato_maine_coon/efectos.glb (las usa juego3d/habilidades/recetas_leon.gd).

    python3 herramientas/maine_coon_efectos.py

El león que ruge es el de su hombrera, que cobra vida: Leon (cráneo), LeonQuijada (gira en las orejas) y LeonMelena0..3 (de adentro hacia afuera). Además la corona
del Corte del rey, el escudo del Muro de acero, piedras, cuñas de tierra, una hoja del bosque, una estrella y el signo del Grito de guerra.
Medidas en bloques; miran hacia +Z. Cada pieza es una malla de caras planas con su color en el vértice (alfa: 1 = mate, .8 = metal, menos de .55 = brilla).
"""
import json, math, os, random, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, aro, estrella
from maine_coon import guedeja, G0, G1, G2, G3, O1, O2, O3, O4, A0, A1, A2, A3, R0, R1, R2, R3, C0, C1, BOCA, LENGUA, B0, B1, B2, X, Y, Z, materiales
from maine_coon_juego import color_final

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'gato_maine_coon', 'efectos.glb')
alto = lambda a, b, n, k=.5: mz(a, b, min(1, max(0, .5 + k*n)))

def leon(m):
    """Cabeza grande, ceño que baja hacia la nariz, hocico ancho y las fauces abiertas. La melena son llamas de oro, más largas arriba."""
    p = m.pieza; ov = lambda x, y, z, a, b, c=None, n=16, pp=2.3: ovalo(V(x, y, z), X, Y, a, b, c, n=n, p=pp, fase=.5)
    p('Leon', (0, 0, 0)); pel = lambda u, k, c, n: alto(G2, G1, n[1]*.9 + n[2]*.25)
    m.loft([ov(0, .06, -.36, .30, .33), ov(0, .06, -.14, .44, .46), ov(0, .06, .10, .43, .42, .36), ov(0, .05, .26, .35, .34, .26), ov(0, .02, .38, .26, .25, .18)], pel, 'Pelo', jit=.03)
    m.loft([ov(0, -.05, .24, .31, .20, .19), ov(0, -.075, .46, .275, .175, .165), ov(0, -.085, .64, .245, .150, .145), ov(0, -.080, .76, .195, .110, .115), ov(0, -.070, .81, .12, .070, .08)], pel, 'Pelo', jit=.03)          # el hocico
    m.loft([ovalo(V(0, y, z), X, uni(V(0, .75, .65)), a, b, n=8, p=2.6, fase=.5) for y, z, a, b in ((.36, .18, .12, .05), (.24, .36, .115, .06), (.13, .55, .125, .055), (.075, .73, .145, .050))], lambda u, k, c, n: alto(G1, G0, n[1]), 'Pelo', jit=.02)
    m.loft([np.array([V(x*k, .012 + y*k, z) for x, y in ((.155, .060), (.165, .005), (.055, -.095), (-.055, -.095), (-.165, .005), (-.155, .060), (0, .085))]) for z, k in ((.770, 1.0), (.850, .98), (.885, .66))], lambda u, k, c, n: alto(R3, R2, n[1] + n[2]*.3), 'Pelo', jit=.02)      # la nariz
    m.loft([ov(0, -.225, .30, .235, .035, n=10), ov(0, -.215, .55, .20, .035, n=10), ov(0, -.200, .73, .13, .030, n=10)], BOCA, 'Piel', jit=.02)                                           # el paladar
    for sg in (1, -1):
        bola(m, V(sg*.118, -.150, .690), (.140, .092, .130), lambda u, k, c, n: alto(G1, G0, n[1]), 'Pelo', n=10, jit=.03); bola(m, V(sg*.330, -.055, .180), (.150, .165, .160), pel, 'Pelo', n=9, jit=.03)
        m.loft([ovalo(V(sg*x, y, z), uni(V(1, 0, -sg*.5)), uni(V(0, 1, .3)), a, b, n=8, p=2.3, fase=.5) for x, y, z, a, b in ((.055, .130, .455, .050, .045), (.140, .175, .430, .085, .064), (.260, .250, .345, .085, .060), (.370, .310, .215, .045, .035))], lambda u, k, c, n: alto(G3, G2, n[1]), 'Pelo', jit=.03)              # el ceño
        e = V(sg*.190, .098, .395); d = uni(V(sg*.42, -.05, 1)); m.gema(e, d, .098, .045, G3*.45, 'Pelo', n=9, aplana=.60, arriba=uni(V(-sg*.42, 1, 0))); m.gema(e + d*.024, d, .076, .046, V(1, 1, 1), 'Luz', n=8, aplana=.55, arriba=uni(V(-sg*.42, 1, 0)))
        bola(m, V(sg*.370, .400, -.04), (.150, .165, .085), lambda u, k, c, n: alto(G2, G1, n[2]), 'Pelo', n=10, jit=.03); m.gema(V(sg*.366, .392, .036), Z, .095, .03, O4, 'Pelo', n=8)      # las orejas, redondas
        for x, y, z, L, w in ((.128, -.215, .700, .235, .048), (.050, -.215, .765, .085, .026), (.180, -.215, .575, .110, .036), (.205, -.215, .460, .080, .036)): m.mechon(V(sg*x, y, z), uni(V(-sg*.05, -1, .10)), L, w, w, C1, V(1, 1, 1), arriba=Z, dobla=V(0, 0, -.30), quilla=1.0, mat='Diente', perfil=((0, .9), (.3, 1), (.7, .6), (1, 0)), jit_p=.02)
        for i, (y, z) in enumerate(((-.135, .62), (-.175, .66), (-.150, .72))): m.gema(V(sg*(.215 + .01*i), y, z), X*sg, .015, .012, G3*.5, 'Pelo', n=5)
    az = random.Random(21)                                                                                             # la nuca: de atrás también es un león, no un plato
    for fila, (n, el0, L, w) in enumerate(((13, 8, .62, .125), (11, 30, .56, .120), (9, 52, .48, .110), (6, 74, .36, .095))):
        for i in range(n):
            a_ = math.radians(-100 + 200*(i + .5*(fila % 2))/(n - 1 + .5*(fila % 2))); e_ = math.radians(el0); d = V(math.sin(a_)*math.cos(e_), math.sin(e_), -math.cos(a_)*math.cos(e_)); base = V(d[0]*.42, .06 + d[1]*.44, -.10 + d[2]*.27)
            guedeja(m, base, uni(d*.8 + V(0, .25, 0)), uni(d*.35 + V(d[0]*.35, -.95, -.25)), d, L*az.uniform(.88, 1.14), w, .042, (G2, O2)[i % 2], (O2, O3)[(i + fila) % 2], mat='Pelo', ese=.14)
    p('LeonQuijada', (0, -.150, .020)); q = lambda u, k, c, n: alto(G2, G1, -n[1]*.2 + n[2]*.5)
    m.loft([ov(0, -.285, .10, .275, .075, n=12), ov(0, -.315, .32, .235, .075, n=12), ov(0, -.320, .52, .190, .068, n=12), ov(0, -.305, .66, .135, .055, n=12), ov(0, -.295, .71, .07, .035, n=12)], q, 'Pelo', jit=.03)
    m.loft([ov(0, -.235, .10, .195, .020, n=10), ov(0, -.262, .40, .165, .020, n=10), ov(0, -.262, .62, .10, .016, n=10)], BOCA*1.3, 'Piel', jit=.02)
    m.loft([ov(0, y, z, a, b, n=9) for y, z, a, b in ((-.222, .14, .10, .030), (-.232, .34, .105, .034), (-.215, .54, .085, .028), (-.170, .68, .045, .014))], lambda u, k, c, n: alto(R1, LENGUA, n[1]), 'Piel', jit=.02)
    for sg in (1, -1):
        for x, y, z, L, w in ((.112, -.270, .620, .175, .040), (.038, -.265, .675, .060, .022), (.160, -.265, .470, .085, .034)): m.mechon(V(sg*x, y, z), uni(V(sg*.05, 1, .12)), L, w, w, C1, V(1, 1, 1), arriba=Z, dobla=V(0, 0, -.25), quilla=1.0, mat='Diente', perfil=((0, .9), (.3, 1), (.7, .6), (1, 0)), jit_p=.02)
    az = random.Random(9)
    for i, (x, z, L) in enumerate(((0, .52, .46), (.09, .46, .42), (-.09, .46, .42), (.17, .34, .40), (-.17, .34, .40), (.05, .36, .50), (-.05, .36, .50), (.23, .20, .36), (-.23, .20, .36))): guedeja(m, V(x, -.355, z), V(x*1.2, -.9, .28), V(x*.8, -1, -.35), Z, L*az.uniform(.9, 1.1), .062, .030, G2, O2, mat='Pelo', ese=.18)      # la barba
    for r, (n, r0, L, w, z, a, b, fa, tira) in enumerate(((19, .400, .44, .096, .06, G0, G1, 0, .22), (21, .440, .66, .112, -.08, G1, O1, .5, .10), (23, .450, .90, .118, -.22, O1, O2, 0, -.06), (19, .440, 1.16, .092, -.34, O2, O3, .5, -.20))):
        p(f'LeonMelena{r}', (0, .02, z))
        for i in range(n):
            t = 2*math.pi*(i + fa)/n + math.pi/2; c, s_ = math.cos(t), math.sin(t)
            if s_ < -.86: continue
            d = V(c, s_, tira); sube = V(-s_*c*.35, .30 + .45*abs(c), 0)
            guedeja(m, V(c*r0, .04 + s_*r0*1.02, z), uni(d), uni(d*.75 + sube), Z, L*(1 + .30*max(0, s_))*az.uniform(.86, 1.14), w, .040, a, b, mat='Pelo', ese=.16*(1 if i % 2 else -1))

def corona(m):
    m.pieza('Corona', (0, 0, 0)); n = 21; R = .25
    m.loft([np.array([V(math.cos(t)*R*k, y, math.sin(t)*R*k) for t in np.linspace(0, 2*math.pi, n + 1)[:-1]] ) for y, k in ((-.070, .92), (-.060, 1.04), (-.010, 1.02), (.030, 1.06), (.038, .98), (.030, .90), (-.070, .86))], lambda u, k, c, nn: G0 if .30 < u < .60 else G1 if u < .3 else G2, 'Metal', tapas=(False, False), jit=.02)
    for i in range(7):
        t = 2*math.pi*i/7 + math.pi/2; e = V(math.cos(t), 0, math.sin(t)); L = .235 if i % 7 == 0 else .185
        m.mechon(e*R*1.0 + V(0, .02, 0), uni(Y + e*.24), L, .072, .020, G1, G0, arriba=e, dobla=e*.10, quilla=1, mat='Metal', perfil=((0, 1), (.35, .72), (.8, .22), (1, .10)), jit_p=.02); bola(m, e*R*1.0 + V(0, .02, 0) + uni(Y + e*.29)*(L + .02), .026, G0, 'Metal', n=7, jit=.02)
        m.gema(e*R*1.05 + V(0, -.018, 0), e, .030, .020, V(1, 1, 1), ('Rubi', 'Zafiro')[i % 2], n=7)

def escudo(m):
    """Escudo de torre tallado como una gema: marco de oro, gajos de acero y la pata del león al medio."""
    m.pieza('Escudo', (0, 0, 0)); P = [(0, .78), (.30, .70), (.52, .74), (.60, .55), (.585, .15), (.50, -.28), (.30, -.62), (0, -.90)]; C = [V(x, y, 0) for x, y in P] + [V(-x, y, 0) for x, y in P[1:-1][::-1]]; k_ = len(C); o = V(0, .02, 0)
    an = lambda f, z, dz=0.0: np.array([o + (c - o)*f + Z*(z + dz*(1 - abs(c[0])/.6)) for c in C])
    m.loft([an(.96, -.055), an(1.0, -.02), an(1.0, .03), an(.965, .062, .02), an(.905, .055, .02)], lambda u, k, c, n: alto(G2, G0, n[1]*.6 + n[2]*.3), 'Metal', tapas=(False, False), jit=.02)
    m.loft([an(.905, .055, .02), an(.86, .030, .02), an(.52, .105, .05), an(.46, .100, .05), an(.10, .150, .06)], lambda u, k, c, n: (A0, A1)[k % 2] if u > .24 else A2, 'Metal', tapas=(False, True), jit=.05)
    m.loft([an(.96, -.055), an(.50, -.02, .02), an(.05, .0, .03)], lambda u, k, c, n: (A0, A1)[k % 2], 'Metal', tapas=(False, True), jit=.03, hueco=True)
    for z_ in (.175, -.020):                                                                                           # la pata, de los dos lados: el que lo lleva la ve de atrás
        Q = V(0, -.075, z_); bola(m, Q, (.165, .125, .050), lambda u, k, c, n: alto(G1, G0, n[1]), 'Metal', n=11, jit=.02)
        for x, y, g in ((-.205, .075, 18), (-.078, .175, 6), (.078, .175, -6), (.205, .075, -18)): d = V(-math.sin(math.radians(g)), math.cos(math.radians(g)), 0); c = Q + V(x, y, 0); bola(m, c, (.062, .085, .042), G1, 'Metal', n=9, eje=d, jit=.02); m.mechon(c + d*.070, d, .105, .022, .020, C1, V(1, 1, 1), arriba=Z, dobla=V(0, 0, .2), quilla=1, mat='Diente')
    for c in C[::2]: m.gema(o + (c - o)*.955 + Z*.070, Z, .030, .022, G0, 'Metal', n=6)

def tierra(m):
    az = random.Random(3); E = ('#6d5440', '#8a6d50', '#4d3a2e', '#a68a66')
    for i in range(3):
        m.pieza(f'Piedra{i}', (0, 0, 0)); a, b = rgb(E[i]), rgb(E[(i + 1) % 4]); S, N = marco(uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), Z); d = uni(np.cross(S, N))
        def an(z, r, n=6): return np.array([d*z + (S*math.cos(t) + N*math.sin(t))*r*az.uniform(.78, 1.15) for t in (2*math.pi*(q + .5)/n for q in range(n))])
        m.loft([an(-.42, .18), an(-.26, .40), an(.05, .47), an(.30, .34), an(.43, .13)], lambda u, k, c, n: alto(a, b, n[1]), 'Pelo', jit=.10)
    for i in range(2):                                                                                                 # la cuña de suelo que levanta el golpe: tierra abajo y pasto arriba
        m.pieza(f'Cuna{i}', (0, 0, 0)); n = 6
        def an(y, r, dz, k=1.0): return np.array([V(math.cos(t)*r*az.uniform(.85, 1.1), y + math.sin(t)*r*.25*k, dz + math.sin(t)*r*.62*az.uniform(.85, 1.1)) for t in (2*math.pi*(q + .5)/n for q in range(n))])
        m.loft([an(-.35, .44, -.02), an(.10, .36, .06), an(.55, .24, .20), an(.86, .11, .34), an(1.0, .02, .42)], lambda u, k, c, nn: alto(rgb('#5a4433'), rgb('#94754f'), nn[1]) if u < .62 else alto(rgb('#7c6244'), rgb('#c0a070'), nn[1]), 'Pelo', jit=.10)

def chicas(m):
    m.pieza('Hoja', (0, 0, 0)); v1, v2, v3 = rgb('#3f9a2b'), rgb('#8fdc3f'), rgb('#2a6f22')
    B = [(0, .5, 0), (.17, .22, .045), (.23, -.05, .05), (.13, -.32, .03), (0, -.46, 0)]; I = [(-x, y, z) for x, y, z in B]; e = [(0, .5, 0), (0, .22, -.02), (0, -.05, -.03), (0, -.32, -.02), (0, -.46, 0)]
    for lado, col in ((B, (v2, v1)), (I, (v1, v3))):
        for i in range(4):
            q = np.array([e[i], e[i + 1], lado[i + 1], lado[i]], float); q = q[[k for k in range(4) if k == 0 or np.linalg.norm(q[k] - q[k - 1]) > 1e-6]]; n = m._normal(q); n = uni(n)
            for s in (1, -1): m.cara(q[::s] + n*s*.002, n*s, col[0] if s > 0 else col[1], 'Pelo')
    m.tubo([V(0, -.44, 0), V(.02, -.56, .01), V(.05, -.66, .0)], [.016, .013, .008], rgb('#6b4a26'), 'Pelo', n=4)
    m.pieza('Estrella', (0, 0, 0)); estrella(m, (0, 0, 0), .5, .16, V(1, 1, 1), 'Sol', puntas=5, hondo=.46)
    m.pieza('Admira', (0, 0, 0)); m.loft([ovalo(V(0, y, 0), X, Z, r, r*.72, n=8, p=2.4, fase=.5) for y, r in ((-.10, .055), (.06, .095), (.42, .150), (.52, .100))], V(1, 1, 1), 'Grito', jit=0, jit_p=0); bola(m, V(0, -.30, 0), (.095, .095, .070), V(1, 1, 1), 'Grito', n=9, jit=0)

def construir():
    m = Modelo('Efectos_Leon', 3); materiales(m)
    m.material('Luz', (.1, .1, .1), emis=(1.0, .86, .50), fuerza=1.3); m.material('Diente', (.70, .70, .66), rug=.4); m.material('Rubi', (.1, .0, .0), emis=(1.0, .05, .04), fuerza=1.0); m.material('Zafiro', (.0, .05, .1), emis=(.08, .40, 1.0), fuerza=1.0); m.material('Grito', (.1, .02, .01), emis=(1.0, .10, .03), fuerza=1.2)
    leon(m); corona(m); escudo(m); tierra(m); chicas(m); return m

def escribir(m, ruta):
    buf = bytearray(); bv, ac, ma, no = [], [], [], []
    def dato(a, tipo, comp, obj, mm=False, norm=False):
        while len(buf) % 4: buf.append(0)
        a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=obj)); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        ac.append(d); return len(ac) - 1
    cu = {}
    for n in m.orden:
        P, N, C, I = [], [], [], []; pv = m.piezas[n]['pivote']
        for p, nor, c, mt in m.piezas[n]['caras']:
            col, al = color_final(m, c, mt); b = len(P)
            for x in p: P.append(x - pv); N.append(nor); C.append((*col, al))
            for a in range(1, len(p) - 1): I += [b, b + a, b + a + 1]
        at = dict(POSITION=dato(np.array(P, np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(np.array(N, np.float32), 'VEC3', 5126, 34962), COLOR_0=dato(np.round(np.array(C)*255).astype(np.uint8), 'VEC4', 5121, 34962, norm=True))
        no.append(dict(name=n, mesh=len(ma), translation=[float(x) for x in pv])); ma.append(dict(name=n, primitives=[dict(attributes=at, indices=dato(np.array(I, np.uint32), 'SCALAR', 5125, 34963), material=0)])); cu[n] = len(I)//3
    while len(buf) % 4: buf.append(0)
    g = dict(asset=dict(version='2.0', generator='prismas.py'), scene=0, scenes=[dict(nodes=list(range(len(no))))], nodes=no, meshes=ma, materials=[dict(name='Facetado', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.8))], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))])
    js = json.dumps(g, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
    with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
    print(cu, (28 + len(js) + len(buf))//1024, 'KB')

if __name__ == '__main__': escribir(construir(), os.path.abspath(SAL))
