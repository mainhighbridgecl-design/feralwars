"""Compara multiplicadores Beagle del cliente y del servidor; ejecutar desde la raíz."""
from pathlib import Path
import re

cliente = Path("juego3d/combate/ataque_basico.gd").read_text()
servidor = Path("servidor/modulos/gatos_vs_perros.lua").read_text()
def numero(s, patron):
    m = re.search(patron, s)
    assert m, patron
    return float(m.group(1))

assert numero(cliente, r'MULT_DANIO.*?"ballesta":\s*([\d.]+)') == numero(servidor, r'MULT_BEAGLE.*?\[""\]\s*=\s*([\d.]+)') == 1.35
assert numero(cliente, r'MULT_DANIO.*?"rifle":\s*([\d.]+)') == numero(servidor, r'MULT_BEAGLE.*?rifle\s*=\s*([\d.]+)') == 2.3
assert numero(cliente, r'CADENCIA.*?"rifle":\s*([\d.]+)') == numero(servidor, r'CADENCIA_BEAGLE.*?rifle\s*=\s*([\d.]+)') == 2.0
print("Cliente y servidor: 3/3 multiplicadores coinciden")
