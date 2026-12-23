"""tira.py salida.jpg Clip t0:t1:n giro:alt[:dist:x:y:z] : tira de n fotos seguidas de un clip (o lista de segundos separados por coma)"""
import sys, os, subprocess
sal, cl, ts, cam = sys.argv[1:5]
if ':' in ts: a, b, n = ts.split(':'); n = int(n); T = [float(a) + (float(b) - float(a))*i/(n - 1) for i in range(n)]
else: T = [float(x) for x in ts.split(',')]
e = dict(os.environ); e.setdefault('COLS', '6'); e.setdefault('TAM', '330'); print(subprocess.run([sys.executable, '/tmp/lobo/poses.py', sal, *[f'{cl}:{t:.4f}:{cam}' for t in T]], env=e, capture_output=True, text=True).stdout[-300:])
