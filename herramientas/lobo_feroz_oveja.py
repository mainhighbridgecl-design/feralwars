"""Merienda: la ovejita que el Lobo Feroz guardó para después, hace años, y que nunca se comió. Vive en la casa de ladrillos de su hombro y se cree loba: lleva
una gorrita gris con orejas y colmillos de papel, y una cola de lobo amarrada con un cordel. Él es el lobo con piel de oveja; ella, la oveja con piel de lobo.

Va colgada de CasaI: en reposo está asomada a la ventana. Para que salga a caminar, el esqueleto la suelta donde haga falta (ovL).
"""
import math, random
import numpy as np
from lobo_feroz import *
from lobo_feroz_ropa import tira, HILO
from lobo_feroz_trofeos import CASA, LANA0, LANA1, LANA2, NEGRO

OV = {}; ALTO_OV = .300
OC, OD = rgb('#fff1dc'), rgb('#ecd3b4')
def oveja(m):
    az = random.Random(21); L, U, V_, W = CASA['L'], CASA['U'], CASA['V'], CASA['W']; s = np.cross(V_, W); o = L(-.012, .122 - .222, .200 + .058 - .145); T = lambda x, y, z: o + s*x + V_*y + W*z; D = lambda x, y, z: s*x + V_*y + W*z; OV.update(o=o, M=np.array([s, V_, W]).T)
    m.pieza('Ov', o, 'CasaI'); m.pieza('OvCuerpo', T(0, .135, .0), 'Ov')
    bo = lambda x, y, z, r, k=(1, 1, 1), col=None, mat='Pelo', n=8: m.loft([ovalo(T(x, y + r*k[1]*f, z), s, W, r*k[0]*math.sqrt(1 - f*f), r*k[2]*math.sqrt(1 - f*f), n=n, p=2.1, fase=.5*(i % 2)*0) for i, f in enumerate((-.94, -.60, -.08, .46, .92))], col if col is not None else (lambda u, q, c, nn: mz(LANA2, LANA0, min(1, max(0, .6 + .45*np.dot(nn, V_))))), mat, jit=.04)
    bo(0, .140, -.004, .066, (1, .95, 1.22)); R_ = [(math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b)) for b, K, f in ((-.55, 7, 0), (0, 9, .4), (.55, 8, 0), (1.05, 5, .3)) for a in (2*math.pi*(i + f)/K for i in range(K))]
    for x, y, z in R_: bo(x*.054, .140 + y*.050, -.004 + z*.070, .0265*az.uniform(.88, 1.15))
    for i, (x, z) in enumerate(((.034, .046), (-.034, .046), (.034, -.050), (-.034, -.050))):
        m.pieza(f'OvPata{i}', T(x, .098, z), 'OvCuerpo'); m.loft([ovalo(T(x, y, z), s, W, r, r, n=7, fase=.5) for y, r in ((.100, .0150), (.060, .0130), (.026, .0125))], rgb('#4a3f49')); m.loft([ovalo(T(x, y, z + .002), s, W, r, r*1.1, n=7, fase=.5) for y, r in ((.028, .0135), (.010, .0165), (.0, .0155))], U2, 'Piel')
    # cola de lobo postiza
    m.pieza('OvCola', T(0, .160, -.080), 'OvCuerpo'); m.tubo([T(0, .160, -.076), T(0, .172, -.108), T(0, .160, -.142), T(0, .130, -.166), T(0, .098, -.176)], [.0105, .0180, .0215, .0165, .003], lambda u, k, c, n: F5 if u > .72 else mz(F3, F4, .5*(k % 2)), n=7, arriba=V_); aro(m, T(0, .162, -.084), W, .0150, .0042, R1, 'Pelo', n=9)
    # cabeza
    hc = V(0, .222, .145); H = lambda x, y, z: T(x, hc[1] + y, hc[2] + z); m.pieza('OvCabeza', T(0, .188, .085), 'Ov'); m.loft([ovalo(T(0, y, z), s, V_, r, r, n=8, fase=.5) for y, z, r in ((.168, .050, .034), (.196, .096, .031), (.214, .128, .030))], LANA1, jit=.05)
    m.loft([ovalo(H(0, y, z), s, V_, a, b, n=12, p=2.2, fase=.5) for z, y, a, b in ((-.052, .004, .022, .024), (-.038, .004, .044, .046), (-.006, .004, .055, .054), (.022, -.002, .051, .049), (.042, -.010, .041, .038), (.060, -.017, .031, .026), (.070, -.019, .016, .014))], lambda u, k, c, n: mz(OC, OD, .15 + .45*max(0, -np.dot(n, V_))), jit=.03)
    m.gema(H(0, -.0085, .0715), W, .0085, .0045, rgb('#ef8f97'), 'Piel', n=6, aplana=.7)
    for sg in (1, -1): m.gema(H(sg*.034, -.014, .040), uni(D(sg*.7, 0, 1)), .0100, .0022, rgb('#f7a8a0'), 'Pelo', n=8)
    for sg, l in ((1, 'D'), (-1, 'I')):
        c, n = H(sg*.0275, .0105, .0365), uni(D(sg*.52, .10, 1)); e1 = uni(np.cross(V_, n)); e2 = np.cross(n, e1); q = lambda r, h, x=0, y=0, k=1.18, N=11: np.array([c + e1*(math.cos(a)*r + x) + e2*(math.sin(a)*r*k + y) + n*h for a in (2*math.pi*(i + .5)/N for i in range(N))]); m.pieza('OvOjo' + l, c, 'OvCabeza')
        m.loft([q(.0180, .000), q(.0170, .0055), q(.0100, .0085)], U2, 'Pelo', (False, True), jit=.02); m.loft([q(.0145, .0066), q(.0095, .0094)], V(1, 1, 1), 'Iris', (False, True), jit=0, jit_p=0); m.loft([q(.0092, .0090, 0, -.001), q(.0055, .0106, 0, -.001)], U2, 'Pelo', (False, True), jit=0); m.gema(c + e1*.0055 + e2*.0085 + n*.0104, n, .0050, .0016, H0, 'Brillo', n=6); m.gema(c - e1*.0050 - e2*.0070 + n*.0100, n, .0024, .0010, H0, 'Brillo', n=5)
        m.pieza('OvParpado' + l, c, 'OvCabeza', .002); m.loft([q(.0196, -.002), q(.0190, .0085), q(.0120, .0130)], OC, 'Pelo', (False, True), jit=.02); m.tubo([c + e1*x + e2*(.0045 - .0085*(x/.0150)**2) + n*.0140 for x in np.linspace(-.0150, .0150, 6)], [.0014, .0022, .0026, .0026, .0022, .0014], U2, 'Pelo', n=4)      # ojo cerrado y contento
        # orejas de oveja, a los lados y por debajo de la gorra
        b = H(sg*.050, .004, -.006); m.pieza('OvOreja' + l, b, 'OvCabeza'); d = uni(D(sg, -.32, .10)); m.mechon(b - d*.008, d, .064, .0190, .0062, OD, OC, arriba=D(0, 1, .3), dobla=D(0, -.35, 0), quilla=.6, perfil=((0, .55), (.35, 1), (.75, .85), (1, .1))); m.mechon(b + D(0, .002, .005), d, .052, .0110, .0040, K0, rgb('#f6b7ad'), arriba=D(0, .5, 1), dobla=D(0, -.35, 0), quilla=.4, perfil=((0, .55), (.35, 1), (.75, .85), (1, .1)))
        k = b + d*.034 + D(0, -.012, .006);
        if sg > 0: m.pieza('OvArete', k, 'OvOrejaD'); aro(m, k - V_*.007, s, .0075, .0017, O1, n=8, n2=4); m.gema(k - V_*.018, W, .0055, .0055, O1, 'Metal', n=6)
    m.pieza('OvBoca', H(0, -.0265, .0660), 'OvCabeza', .002); m.gema(H(0, -.0265, .0660), uni(D(0, -.25, 1)), .0100, .0052, BOCA, 'Piel', n=9); m.en('OvCabeza'); m.tubo([H(-.0090, -.0225, .0655), H(-.0045, -.0262, .0672), H(0, -.0225, .0690), H(.0045, -.0262, .0672), H(.0090, -.0225, .0655)], [.0010, .0016, .0016, .0016, .0010], rgb('#8a4a4a'), 'Pelo', n=4)
    # flequillo de lana y la gorra de lobo: orejas, costura y dos colmillos de papel
    for x, y, z, r in ((0, .046, .030, .019), (-.022, .043, .026, .016), (.022, .043, .026, .016)): m.loft([ovalo(H(x, y + r*f, z), s, W, r*math.sqrt(1 - f*f), r*math.sqrt(1 - f*f), n=7, p=2.1) for f in (-.92, -.4, .3, .92)], LANA0, jit=.04)
    G_ = lambda a, t: H(math.sin(a)*.0635*math.sin(t), .006 + math.cos(a)*.0660*math.sin(t), .014 - (1 - math.cos(t))*.078 + 0*t); A = np.linspace(-2.25, 2.25, 17); co = H(0, 0, -.01)
    tela(m, [[(G_(a, t), uni(G_(a, t) - co)) for a in A] for t in (1.62, 1.45, 1.20, .90, .55, .20, .01)][::-1] if False else [[(H(math.sin(a)*r, .006 + math.cos(a)*r*1.04, z), uni(D(math.sin(a), math.cos(a), nz))) for a in A] for z, r, nz in ((.016, .0620, .2), (.006, .0650, 0), (-.014, .0660, -.1), (-.034, .0580, -.5), (-.050, .0400, -1), (-.060, .0120, -2))], .0050, lambda u, v, c, n: mz(F2, F3, .5 + .5*math.sin(v*31 + u*9)), jit=.05)
    m.tubo([H(math.sin(a)*.0655, .006 + math.cos(a)*.0655*1.04, .0180) for a in A], [.0050]*17, F1, n=5)
    for sg in (1, -1):
        b = H(sg*.036, .058, -.006); u_ = uni(D(sg*.30, 1, -.05)); m.mechon(b - u_*.006, u_, .054, .0205, .0110, F3, F5, arriba=W, quilla=1.0, perfil=((0, .95), (.3, 1), (.7, .52), (1, 0))); m.mechon(b + W*.0070, u_, .040, .0120, .0040, K1, K0, arriba=W, quilla=.3, perfil=((0, .95), (.3, 1), (.7, .52), (1, 0)))
        m.mechon(H(sg*.018, .064, .0200), uni(D(sg*.06, -1, .22)), .0230, .0062, .0022, H0, H0, arriba=W, quilla=.8, perfil=((0, 1), (.4, .75), (1, 0)))
    # lacito rojo, como el de él
    c = H(0, -.056, .020); bola(m, c, .0085, R1, n=6); [m.mechon(c, uni(D(x, y, .25)), .034, .0125, .0040, R1, R0, arriba=W, quilla=.7, perfil=((0, .25), (.55, 1), (.85, .95), (1, .55))) for x, y in ((1, .25), (-1, .25), (.45, -1), (-.45, -1))]
