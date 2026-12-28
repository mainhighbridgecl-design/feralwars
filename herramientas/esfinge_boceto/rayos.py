"""Los rayos del cielo del póster: la tercera magia."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import foto as F, esfinge as G, esfinge_magia as H
from prismas import *
m = Modelo('Rayos', 1); G.sexo('el'); G.materiales(m); H.materiales(m); m.pieza('R', (0, 0, 0))
for a, b, w, s in ((V(-7.6, 21, -22), V(-4.6, 1.6, -17), .070, 3), (V(8.6, 21, -22), V(5.6, 2.0, -17), .062, 8), (V(-3.6, 19, -24), V(-6.4, 9, -21), .035, 5), (V(4.0, 20, -24), V(7.2, 11, -21), .032, 6)): H.rayo(m, a, b, w, s, 9, .13)
F.guarda(m, F.TMP + '/M/rayos.npz')
