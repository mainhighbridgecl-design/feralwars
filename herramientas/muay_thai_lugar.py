"""Lleva una postura entera a otro lugar, ya resuelta: así un golpe pensado de frente sirve también girado, detrás del rival o en el aire. Y la hace desaparecer, para el paso del rayo.

    con(P, final=planta(x, z, giro, y))          final= de pantera_actor / tigre_actor
"""
import math
import numpy as np
def planta(x=0.0, z=0.0, giro=0.0, y=0.0, cabeceo=0.0, s=1.0, eje=(0, .95, 0), antes=None):
    """giro y cabeceo en grados; s: tamaño (.002 = no está); eje: el punto que queda quieto al girar de cabeza y al achicarse."""
    a, b = math.radians(giro), math.radians(cabeceo); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); c = np.asarray(eje, float); T = np.array([x, y, z], float)
    def f(e, o):
        if antes: antes(e, o)
        for n, q in o.items():
            if n[:2] == 'Fx': continue
            p = np.asarray(e.P[n], float); w = R @ ((p + np.asarray(q['t'], float) - c)*s) + c + T; q['t'] = w - p; q['r'] = R @ np.asarray(q['r'], float)
            if s != 1: q['s'] = np.maximum(.002, np.asarray(q['s'], float)*s)
    return f
