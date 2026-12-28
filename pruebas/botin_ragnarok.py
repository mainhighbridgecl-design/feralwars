"""Corre pruebas/botin_ragnarok.lua (refinado, sacar cartas pagando y barras de carta en el servidor) con los catálogos
de juego/datos. Desde la raíz: python3 pruebas/botin_ragnarok.py"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from reparto_botin import literal  # noqa: E402

if __name__ == '__main__':
    raiz = Path('juego/datos')
    nombres = 'aventura battleground bendiciones campamentos equipo forja habilidades historia mascotas mercado monstruos santuarios mundo/indice'.split()
    nombres += [k for k in ['santuarios'] if (raiz / (k + '.json')).exists()]   # el servidor lo lee si existe en main
    datos = {(raiz / (k + '.json')).relative_to('juego').as_posix(): json.loads((raiz / (k + '.json')).read_text('utf8'))
             for k in nombres}
    with tempfile.TemporaryDirectory() as tmp:
        destino = Path(tmp) / 'datos.lua'
        destino.write_text('return ' + literal(datos), encoding='utf8')
        lua = shutil.which('lua') or shutil.which('lua5.3') or shutil.which('lua5.4') or 'texlua'
        sys.exit(subprocess.call([lua, 'pruebas/botin_ragnarok.lua', str(destino)]))
